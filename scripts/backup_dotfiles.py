#!/usr/bin/env python3
"""Apply the categorized allowlist in run_backup.sh without copying app state."""

import argparse
import fnmatch
import glob
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import tomllib


EXCLUDED_DIRS = {
    ".git", ".hg", ".svn", ".cache", "cache", "cache2", "code cache",
    "gpucache", "shadercache", "node_modules", "__pycache__", "logs",
    "log", "state", "session", "sessions", "secrets", "storage",
    "workspacestorage", "globalstorage", "history", "undo", "swap",
    "backup", "backups", "build", "sync", "spell", "chat", "chats",
    "chatlogs", "chat_history", "transcripts", "crashpad", "crashreports",
}
EXCLUDED_FILES = (
    "*.bak", "*.bak-*", "*.bak.*", "*.backup", "*~", "*.sw?", "*.tmp",
    "*.lock", "*.log", "*.db*", "*.sqlite*", "*.zwc", "*.pyc", "*.pid",
    "*.pem", "*.key", "*.p12", "*.pfx", "*.userdb*", "*token*",
    "*secret*", "*credential*", "*password*", "cookie*", "bookmarks",
    "cached_layouts", "search-metadata", "installation.yaml", "user.yaml",
    "preview.png", "known_hosts", "authorized_keys", "id_rsa*", "id_ed25519*",
    ".env", ".env.*", "example.zsh", "example.zsh-theme", "*chat*history*",
    "*transcript*", "*.jsonl", "*.journal", "*.kdbx", "*.session",
)
NOCTALIA_SETTINGS = Path(".local/state/noctalia/settings.toml")
# Qt6ct and Fcitx5 use these palettes before Noctalia updates them.
RETAINED_PALETTES = {
    Path(".config/qt6ct/colors/noctalia.colors"),
    Path(".local/share/fcitx5/themes/Matugen/theme.conf"),
}
GENERATED_FILES = {
    Path(name) for name in (
        ".config/niri/noctalia.kdl", ".config/noctalia/colors.json",
        ".config/fuzzel/themes/noctalia", ".config/kitty/themes/noctalia.conf",
        ".config/cava/themes/noctalia", ".config/btop/themes/noctalia.theme",
        ".config/yazi/flavors/noctalia.yazi/flavor.toml", ".config/starship/niri.toml",
        ".config/qt6ct/colors/noctalia.conf", ".config/qt5ct/colors/noctalia.conf",
        ".local/share/color-schemes/noctalia.colors",
        *(f".config/{gtk}/{name}" for gtk in ("gtk-3.0", "gtk-4.0")
          for name in ("colors.css", "noctalia.css", "noctalia-extensions.css")),
    )
}
SECRET_KEY = re.compile(
    r"(?i)^(?:[\w.-]*(?:api[_-]?key|access[_-]?key(?:[_-]?id)?|private[_-]?key|"
    r"secret[_-]?key|access[_-]?token|refresh[_-]?token|auth[_-]?token|client[_-]?secret)|"
    r"_?auth(?:token)?|authorization|credentials?|_?password|[\w.-]+[_.-]password|"
    r"passwd|secret|token|bearer|cookie)$"
)
ASSIGNMENT = re.compile(
    r"(?m)(?=(?:^|[\s:{,])(?:export[ \t]+)?[\"']?([\w.-]+)[\"']?[ \t]*"
    r"[:=]\s*([^\n]*))"
)
QUOTED_SETTING = re.compile(
    r'''(?m)(?:^\s*|\b(?:env|setenv)[ \t]+)["']?([\w.-]+)["']?[ \t]+["']([^"'\n]*)["']'''
)
TOKEN_VALUE = re.compile(
    r"\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
    r"(?:AKIA|ASIA)[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]{15,}|AIza[A-Za-z0-9_-]{35}|"
    r"eyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]{8,}|"
    r"(?:glpat-|npm_)[A-Za-z0-9_-]{20,})\b"
)
CREDENTIAL_HEADER = re.compile(r"(?i)\b(?:authorization\s*:\s*(?:basic|bearer)|--(?:api[-_]key|password|token)(?:=|\s))\s*([^\s\"']+)")
PRIVATE_SECTION = re.compile(
    r"(?i)recent|history|file:/{2}|^\[Session|^\[LegacySession|^\[Tiling\]"
)
PRIVATE_KEY = re.compile(
    r"(?i)^(?:recent.*|history.*|last(?:opened|visited|usedurl|directory|file|url).*|"
    r"(?:file|url)\d+|presethistory|lastcolorhistory|ssh.*|remoteurl)$"
)


def excluded(relative):
    if relative == NOCTALIA_SETTINGS:
        return False
    if relative in GENERATED_FILES:
        return True
    parts = relative.parts
    if any(p.lower() in EXCLUDED_DIRS or p.lower().endswith(".userdb") for p in parts):
        return True
    return any(fnmatch.fnmatch(parts[-1].lower(), pattern) for pattern in EXCLUDED_FILES)


def contains_credentials(text):
    if re.search(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|PuTTY-User-Key-File-\d", text):
        return True
    if TOKEN_VALUE.search(text) or re.search(r"(?i)://[^/\s:]+:[^/\s@]+@", text):
        return True
    return (
        any(SECRET_KEY.fullmatch(key) and credential_value(value)
            for pattern in (ASSIGNMENT, QUOTED_SETTING) for key, value in pattern.findall(text))
        or any(credential_value(value) for value in CREDENTIAL_HEADER.findall(text))
    )


def credential_value(value):
    value = value.strip().rstrip(",;").strip()
    if value.startswith(('"""', "'''")):
        return True
    if value.lower() in {"", "null", "none", "false", "true", "{}", "[]"}:
        return False
    if value[0] in "\"'":
        match = re.match(r'''(["'])(.*?)(?<!\\)\1''', value)
        if match:
            value = match[2]
    if not value:
        return False
    return not re.fullmatch(r"\$(?:\{[A-Za-z_]\w*\}|[A-Za-z_]\w*)", value)


def clean_json(value, ancestors=()):
    changed = False
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            personal_location = (
                key.lower() in {"latitude", "longitude", "coordinates"}
                or (key.lower() == "location" and any("weather" in a.lower() for a in ancestors))
                or (key.lower() == "name" and ancestors == ("location",))
            )
            if (SECRET_KEY.fullmatch(key) or personal_location) and item:
                # Preserve the type expected by the application's settings schema.
                result[key] = {str: "", dict: {}, list: [], int: 0, float: 0.0}.get(type(item), None)
                changed = True
            else:
                result[key], child_changed = clean_json(item, (*ancestors, key))
                changed |= child_changed
        return result, changed
    if isinstance(value, list):
        result = []
        for item in value:
            cleaned, child_changed = clean_json(item, ancestors)
            result.append(cleaned)
            changed |= child_changed
        return result, changed
    return value, False


def sanitize(data, relative):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("非 UTF-8 文件，需人工确认") from None
    if "\x00" in text:
        raise ValueError("二进制数据")
    changed = False
    if (
        relative not in RETAINED_PALETTES
        and relative.parts[:3] != (".config", "noctalia", "templates")
        and re.search(r"(?im)^(?:#|/\*)\s*generated by noctalia\b", text)
    ):
        raise ValueError("Noctalia 生成的文件")
    if relative == NOCTALIA_SETTINGS:
        cleaned = []
        runtime_section = False
        for line in text.splitlines(keepends=True):
            if line.lstrip().startswith("["):
                runtime_section = bool(re.match(r"^\s*\[wallpaper\.last(?:[.\]]|\s)", line))
            if not runtime_section:
                cleaned.append(line)
        cleaned = "".join(cleaned)
        changed = cleaned != text
        text = cleaned
        parsed = tomllib.loads(text)
        if "last" in parsed.get("wallpaper", {}):
            raise ValueError("Noctalia 上次壁纸状态无法过滤")
    if relative == Path(".config/niri/config.kdl"):
        text, replacements = re.subn(
            r'(?m)^(\s*include)(\s+"noctalia\.kdl")', r"\1 optional=true\2", text,
        )
        changed |= bool(replacements)
    # JSONC is deliberately not rewritten as JSON. Credential assignments in
    # JSONC or shell/INI files cause the whole file to be skipped instead.
    if relative.suffix == ".json":
        try:
            value = json.loads(text)
        except json.JSONDecodeError:
            pass
        else:
            value, json_changed = clean_json(value)
            changed |= json_changed
            if relative == Path(".config/noctalia/plugins/video-wallpaper/settings.json") and isinstance(value, dict):
                for settings in (value, *(v for v in value.values() if isinstance(v, dict))):
                    for key in ("currentWallpaper", "noctaliaWallpaper", "isPlaying", "mpvSocket", "thumbCacheReady"):
                        if key in settings:
                            del settings[key]
                            changed = True
            if changed:
                text = json.dumps(value, ensure_ascii=False, indent=2) + "\n"

    if relative.parts[0] == ".config" and len(relative.parts) == 2:
        lines = []
        private_section = False
        for line in text.splitlines(keepends=True):
            stripped = line.strip()
            if stripped.startswith("["):
                private_section = bool(PRIVATE_SECTION.search(stripped))
            key = stripped.split("=", 1)[0].split("[$", 1)[0]
            if private_section or ("=" in stripped and PRIVATE_KEY.fullmatch(key)):
                changed = True
                continue
            lines.append(line)
        text = "".join(lines)

    if contains_credentials(text):
        raise ValueError("疑似凭据，整文件跳过（不打印内容）")
    return text.encode("utf-8"), changed


def overlaps(first, second):
    return first == second or first in second.parents or second in first.parents


def target_relative(relative):
    if relative == Path("Code/kde_niri.md"):
        return Path("docs", relative.name)
    if relative.parts[0] == ".config":
        return Path("config", *relative.parts[1:])
    if relative.parts[0] == ".local":
        return Path("local", *relative.parts[1:])
    if relative.parts[0] == "bin":
        return relative
    return Path("home", relative)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-home", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--item", nargs=2, action="append", default=[])
    args = parser.parse_args()
    source_home = args.source_home.resolve(strict=True)
    destination = args.destination.resolve()
    if not source_home.is_dir():
        parser.error("源 HOME 必须是目录")
    # Validate before any mkdir or traversal, including targets with symlinks.
    if overlaps(source_home, destination) and destination in (source_home, *source_home.parents):
        parser.error("目标不能是 HOME 或 HOME 的父目录")
    for source, target in ((".config", "config"), ("bin", "bin"), (".local", "local")):
        if overlaps((source_home / source).resolve(), destination):
            parser.error(f"目标不能位于源目录中：{source}")
        if overlaps((source_home / source).resolve(), (destination / target).resolve()):
            parser.error(f"备份源与目标重叠：{source}")

    selected = {}
    skipped = 0
    for category, pattern in args.item:
        relative_pattern = Path(pattern)
        if relative_pattern.is_absolute() or ".." in relative_pattern.parts:
            parser.error(f"清单必须是 HOME 内的相对路径：{pattern}")
        matches = sorted(glob.glob(str(source_home / pattern)))
        if not matches:
            continue
        pending = [Path(p) for p in reversed(matches)]
        while pending:
            path = pending.pop()
            relative = path.relative_to(source_home)
            if excluded(relative):
                skipped += 1
                continue
            # No symlink traversal: it can escape the allowlist, import private
            # data, or leave a backup pointing back to the original machine.
            if any((source_home / Path(*relative.parts[:i])).is_symlink()
                   for i in range(1, len(relative.parts) + 1)):
                print(f"跳过符号链接：{relative}")
                skipped += 1
                continue
            if path.is_dir():
                if (path / ".git").exists():
                    print(f"跳过嵌套仓库：{relative}")
                    skipped += 1
                    continue
                pending.extend(reversed(sorted(path.iterdir())))
            elif path.is_file():
                selected.setdefault(relative, (category, path))

    # Preflight every selected file before writing anything.
    plan = []
    for relative, (category, path) in selected.items():
        info = path.stat()
        if info.st_size > 4 * 1024 * 1024:
            print(f"跳过大文件：{relative}")
            skipped += 1
            continue
        try:
            data, filtered = sanitize(path.read_bytes(), relative)
        except tomllib.TOMLDecodeError:
            print(f"跳过：{relative}（TOML 无法解析）")
            skipped += 1
            continue
        except ValueError as error:
            print(f"跳过：{relative}（{error}）")
            skipped += 1
            continue
        target = destination / target_relative(relative)
        # Refuse destination symlinks as well, including intermediate dirs.
        if any(p.is_symlink() for p in (target, *target.parents)):
            raise ValueError(f"目标包含符号链接：{target}")
        if not target.resolve().is_relative_to(destination):
            raise ValueError(f"目标逃逸：{target}")
        plan.append((category, relative, target, data, stat.S_IMODE(info.st_mode) & 0o777, filtered))

    print(f"备份目录：{destination}")
    previous_category = None
    written = unchanged = 0
    for category, relative, target, data, mode, filtered in plan:
        if category != previous_category:
            print(f"\n[{category}]")
            previous_category = category
        status = "已过滤隐私字段" if filtered else ""
        print(f"{relative} -> {target.relative_to(destination)}" + (f"（{status}）" if status else ""))
        if args.dry_run:
            continue
        if target.is_file() and target.read_bytes() == data and stat.S_IMODE(target.stat().st_mode) == mode:
            unchanged += 1
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=target.parent, prefix=".backup-", delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(data)
                os.fchmod(stream.fileno(), mode)
            os.replace(temporary, target)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        written += 1
    if args.dry_run:
        print(f"\n试运行：选中 {len(plan)} 个文件，跳过 {skipped} 项；未写入文件。")
    else:
        print(f"\n完成：更新 {written} 个文件，{unchanged} 个无变化，跳过 {skipped} 项。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"备份失败：{error}", file=sys.stderr)
        sys.exit(1)
