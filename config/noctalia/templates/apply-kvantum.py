import configparser
import fcntl
import os
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib


SURFACE_KEYS = (
    "window", "base", "alternate_base", "button", "text", "muted_text",
)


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


def recolor_svg_element(source, element_id, colors):
    """Recolor only one SVG element, avoiding changes to unrelated glyphs."""
    match = re.search(
        rf'<(?P<tag>[A-Za-z_][\w:.-]*)\b(?=[^>]*\bid="{re.escape(element_id)}")[^>]*>',
        source,
    )
    if not match:
        return source
    tag = match.group("tag")
    end = match.end()
    if not source[match.start():end].rstrip().endswith("/>"):
        depth = 1
        for token in re.finditer(rf'</?{tag}\b[^>]*>', source[end:]):
            closing = token.group().startswith("</")
            if closing:
                depth -= 1
            elif not token.group().rstrip().endswith("/>"):
                depth += 1
            if depth == 0:
                end += token.end()
                break
    segment = source[match.start():end]
    return source[:match.start()] + recolor(segment, colors) + source[end:]


def blend(background, foreground, weight):
    return "#" + "".join(
        f"{round(int(background[i:i+2], 16) * (1 - weight) + int(foreground[i:i+2], 16) * weight):02x}"
        for i in (1, 3, 5)
    )


def luminance(color):
    def linear(value):
        x = int(value, 16) / 255
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    return sum(weight * linear(color[i:i+2])
               for i, weight in ((1, 0.2126), (3, 0.7152), (5, 0.0722)))


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def primary_highlight(accent, ink):
    # Tela takes the RGB from Highlight. Qt also uses its alpha for text
    # selections, which share Dolphin's dark selected filename color.
    return accent if contrast(accent, ink) >= 4.5 else accent + "60"


def set_section_colors(config, name, colors):
    def update(section):
        body = section[2]
        missing = []
        for key, value in colors.items():
            body, count = re.subn(rf"(?m)^{re.escape(key)}=.*$", f"{key}={value}", body)
            if not count:
                missing.append(f"{key}={value}")
        if missing:
            body = body.rstrip("\n") + "\n" + "\n".join(missing) + "\n\n"
        return section[1] + body

    return re.sub(
        rf"(?ms)^(\[{re.escape(name)}\]\n)(.*?)(?=^\[|\Z)",
        update,
        config,
        count=1,
    )


def recolor_surfaces(svg, config, palette, dark):
    window, base, alternate_base, button, text, muted = (palette[key] for key in SURFACE_KEYS)
    selection, selection_text = palette["selection"], palette["selection_text"]
    highlight = primary_highlight(palette["accent"], selection_text)
    disabled = blend(window, muted, 0.65)
    unfocused_selection = blend(selection, window, 0.10)
    config = set_section_colors(config, "GeneralColors", {
        "window.color": window, "base.color": base, "alt.base.color": alternate_base,
        "button.color": button, "light.color": blend(button, text, 0.06),
        "mid.light.color": blend(button, text, 0.10), "dark.color": blend(button, text, 0.27),
        "mid.color": blend(button, text, 0.16), "text.color": text,
        "window.text.color": text, "button.text.color": text,
        "disabled.text.color": disabled, "progress.indicator.text.color": text,
        "tooltip.base.color": button, "tooltip.text.color": text,
        "link.color": palette["accent"], "link.visited.color": palette["accent"],
        "highlight.color": highlight, "inactive.highlight.color": highlight,
        "highlight.text.color": selection_text,
    })
    config = re.sub(
        r"(?mi)^(text\.(?:normal|focus|press|toggle)\.color=)#(?:444444|333333|424242|dfdfdf|dedede|efefef)$",
        lambda match: match[1] + text,
        config,
    )
    config = re.sub(
        r"(?mi)^text\.disabled\.color=#44444474$", f"text.disabled.color={disabled}", config
    )
    config = set_section_colors(config, "ItemView", {
        "text.normal.color": text,
        "text.focus.color": text,
        "text.press.color": selection_text,
        "text.toggle.color": selection_text,
    })
    if dark:
        config = set_section_colors(config, "TitleBar", {"text.normal.color": muted})

    # The source theme keeps these states as fixed neutral swatches. Map them to
    # the same semantic roles as the Qt palette and leave line separators alone.
    item_fills = {
        "itemview-pressed": ("616161" if dark else "bfbfbf", selection),
        "itemview-toggled": ("4b4b4b" if dark else "ebebed", unfocused_selection),
    }
    for element_id in re.findall(r'\bid="([^"]+)"', svg):
        colors = {}
        if element_id in ("window-normal", "window-normal-inactive"):
            colors = {"fafafb": window, "ffffff": window, "1d1d20": window}
        elif element_id.startswith("titlebar-"):
            colors = {key: window for key in (
                "ffffff", "fafafb", "1d1d20", "2c2c2c", "2e2e32", base[1:]
            )}
        elif element_id.startswith("menubar-normal") and "-bottom" not in element_id:
            colors = {key: window for key in (
                "ffffff", "fafafb", "1d1d20", "222226", "2e2e32", base[1:]
            )}
        elif element_id.startswith("itemview-"):
            state = "-".join(element_id.split("-", 2)[:2])
            if state in item_fills:
                original, target = item_fills[state]
                colors = {original: target}
        if colors:
            svg = recolor_svg_element(svg, element_id, colors)
    return svg, config


def render_variant(kvantum, suffix, palette):
    # Older caches may contain only accent colors, or omit selection aliases.
    has_surfaces = any(key in palette for key in SURFACE_KEYS)
    fields = ("accent", "on_accent")
    if has_surfaces:
        palette = {"selection": palette.get("accent"), "selection_text": palette.get("on_accent"), **palette}
        fields += (*SURFACE_KEYS, "selection", "selection_text")
    if any(not isinstance(palette.get(key), str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", palette[key])
           for key in fields):
        raise ValueError("Noctalia did not render valid Kvantum palette colors")
    palette = {key: palette[key].lower() for key in fields}
    accent, on_accent = palette["accent"], palette["on_accent"]

    original = kvantum / "KvLibadwaita" / f"KvLibadwaita{suffix}"
    themed = kvantum / "KvLibadwaitaNoctalia" / f"KvLibadwaitaNoctalia{suffix}"

    # Keep the source SVG intact except for the explicitly mapped background and
    # item-view elements below; this preserves the source icon colors.
    svg = original.with_suffix(".svg").read_text(encoding="utf-8")
    config = recolor(
        original.with_suffix(".kvconfig").read_text(encoding="utf-8"),
        {"3584e4": accent, "3c84f7": accent, "0057ae": accent},
    )
    config = re.sub(
        r"(?m)^highlight\.text\.color=.*$", f"highlight.text.color={on_accent}", config
    )
    if has_surfaces:
        svg, config = recolor_surfaces(svg, config, palette, suffix == "Dark")
    return {themed.with_suffix(".svg"): svg, themed.with_suffix(".kvconfig"): config}


def main():
    desktops = os.environ.get("XDG_CURRENT_DESKTOP", "").lower().split(":")

    if "niri" not in desktops:
        return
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
