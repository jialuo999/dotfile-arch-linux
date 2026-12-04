import configparser
import fcntl
import os
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib


def write_if_changed(path, content):
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as temporary:
        temporary_path = Path(temporary.name)
        try:
            temporary.write(content)
            temporary.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)


def recolor(source, colors):
    pattern = re.compile(r"#(?:%s)(?![0-9a-f])" % "|".join(colors), re.IGNORECASE)
    return pattern.sub(lambda match: colors[match[0][1:].lower()], source)


def render_variant(kvantum, suffix, palette):
    accent, on_accent = palette["accent"], palette["on_accent"]
    if any(not re.fullmatch(r"#[0-9a-fA-F]{6}", value) for value in (accent, on_accent)):
        raise ValueError("Noctalia did not render valid Kvantum palette colors")

    original = kvantum / "KvLibadwaita" / f"KvLibadwaita{suffix}"
    themed = kvantum / "KvLibadwaitaNoctalia" / f"KvLibadwaitaNoctalia{suffix}"

    # Tint hovered controls slightly toward their foreground while retaining contrast.
    hover = "#" + "".join(
        f"{round(int(accent[i:i+2], 16) * 0.9 + int(on_accent[i:i+2], 16) * 0.1):02x}"
        for i in (1, 3, 5)
    )
    svg = recolor(
        original.with_suffix(".svg").read_text(encoding="utf-8"),
        {
            "3584e4": accent,
            "3c84f7": accent,
            "4285f4": accent,
            "81abdf": accent,
            "587392": accent,
            "4990e7": hover,
            "f2ffff": on_accent,
        },
    )
    config = recolor(
        original.with_suffix(".kvconfig").read_text(encoding="utf-8"),
        {"3584e4": accent, "3c84f7": accent, "0057ae": accent},
    )
    config = re.sub(
        r"(?m)^highlight\.text\.color=.*$", f"highlight.text.color={on_accent}", config
    )
    return {themed.with_suffix(".svg"): svg, themed.with_suffix(".kvconfig"): config}


def main():
    config_home = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    kvantum = config_home / "Kvantum"
    variants = {"light": "", "dark": "Dark"}

    with (kvantum / ".noctalia.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        palette = tomllib.loads((kvantum / "noctalia-palette.toml").read_text())
        theme = "KvLibadwaitaNoctalia" + variants[palette["mode"]]
        generated = {}
        for mode, suffix in variants.items():
            generated.update(render_variant(kvantum, suffix, palette[mode]))
        (kvantum / "KvLibadwaitaNoctalia").mkdir(exist_ok=True)
        for path, content in generated.items():
            write_if_changed(path, content)

        selection = configparser.ConfigParser(interpolation=None, strict=False)
        selection.read(kvantum / "kvantum.kvconfig", encoding="utf-8")
        if selection.get("General", "theme", fallback="") != theme:
            subprocess.run(
                ["kvantummanager", "--set", theme],
                env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "QT_STYLE_OVERRIDE": "Fusion"},
                check=True,
                timeout=5,
            )


if __name__ == "__main__":
    main()
