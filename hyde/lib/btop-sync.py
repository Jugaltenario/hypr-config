#!/usr/bin/env python3
"""Translate the active HyDE theme into a btop theme.

Writes a btop++ ".theme" file so btop follows the active HyDE theme (including
an explicit accent like Graphite Mono's #F50537).
"""
from __future__ import annotations

import argparse
import os
import re
from typing import Dict, Tuple

Color = Tuple[float, float, float, float]

HEX_RE = re.compile(r"^#([0-9a-fA-F]{3,8})$")
RGB_RE = re.compile(r"^rgba?\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*,\s*([0-9.]+)\s*(?:,\s*([0-9.]+)\s*)?\)$")
DEFINE_RE = re.compile(r"@define-color\s+([A-Za-z0-9_-]+)\s+([^;]+);")
KITTY_RE = re.compile(r"^\s*color([0-9]{1,2})\s+(#[0-9a-fA-F]{3,8})\s*$")

BLACK: Color = (0.0, 0.0, 0.0, 1.0)


def parse_color(value: str) -> Color | None:
    value = value.strip()
    m = HEX_RE.match(value)
    if m:
        digits = m.group(1)
        if len(digits) == 3:
            digits = "".join(ch * 2 for ch in digits)
        if len(digits) == 6:
            digits += "ff"
        if len(digits) != 8:
            return None
        return tuple(int(digits[i:i + 2], 16) / 255.0 for i in range(0, 8, 2))  # type: ignore[return-value]
    m = RGB_RE.match(value)
    if m:
        r, g, b = (float(m.group(i)) / 255.0 for i in range(1, 4))
        a = float(m.group(4)) if m.group(4) is not None else 1.0
        return (r, g, b, a)
    return None


def read_theme_css(path: str) -> Dict[str, Color]:
    colors: Dict[str, Color] = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = DEFINE_RE.search(line)
                if not m:
                    continue
                parsed = parse_color(m.group(2))
                if parsed:
                    colors[m.group(1)] = parsed
    except OSError:
        pass
    return colors


def read_kitty_palette(path: str) -> Dict[int, Color]:
    palette: Dict[int, Color] = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = KITTY_RE.match(line)
                if not m:
                    continue
                parsed = parse_color(m.group(2))
                if parsed:
                    palette[int(m.group(1))] = parsed
    except OSError:
        pass
    return palette


def mix(a: Color, b: Color, t: float) -> Color:
    return tuple(a[i] * (1.0 - t) + b[i] * t for i in range(4))  # type: ignore[return-value]


def shade(color: Color, amount: float) -> Color:
    return mix(color, BLACK, amount)


def luminance(color: Color) -> float:
    return 0.2126 * color[0] + 0.7152 * color[1] + 0.0722 * color[2]


def css(color: Color) -> str:
    return "#{:02x}{:02x}{:02x}".format(round(color[0] * 255), round(color[1] * 255), round(color[2] * 255))


def ensure_btop_conf(conf_path: str, theme_name: str) -> None:
    os.makedirs(os.path.dirname(conf_path), exist_ok=True)
    lines = []
    if os.path.exists(conf_path):
        with open(conf_path, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().splitlines()
    found = False
    for i, line in enumerate(lines):
        if line.startswith('color_theme ='):
            lines[i] = f'color_theme = "{theme_name}"'
            found = True
            break
    if not found:
        lines.append(f'color_theme = "{theme_name}"')
    with open(conf_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def build(theme_css: str, kitty_theme: str, theme_name: str, explicit_accent: Color | None = None) -> str:
    colors = read_theme_css(theme_css)
    palette = read_kitty_palette(kitty_theme)

    base = colors.get("main-bg") or (0.11, 0.11, 0.11, 1.0)
    fg = colors.get("main-fg") or (0.85, 0.85, 0.85, 1.0)
    accent = explicit_accent or colors.get("wb-act-bg") or colors.get("accent") or fg
    light = luminance(base) > 0.6

    def pick(index: int, fallback: Color) -> Color:
        return palette.get(index) or fallback

    red = explicit_accent or pick(1, accent)
    green = pick(2, mix(fg, accent, 0.3))
    yellow = pick(3, mix(fg, accent, 0.2))
    blue = pick(4, accent)
    magenta = pick(5, accent)
    cyan = pick(6, mix(accent, fg, 0.3))

    if explicit_accent:
        red = explicit_accent

    if light:
        bg = base
        bg_alt = shade(base, 0.08)
        inactive = mix(base, fg, 0.45)
    else:
        bg = base
        bg_alt = mix(base, fg, 0.10)
        inactive = mix(base, fg, 0.35)

    title = fg
    graph_text = mix(fg, base, 0.15)
    meter_bg = mix(base, fg, 0.18)
    selected_bg = mix(base, accent, 0.35)
    selected_fg = fg
    hi_fg = accent
    proc_misc = accent
    div_line = mix(base, fg, 0.20)

    # gradients
    temp_start = mix(base, blue, 0.55)
    temp_mid = accent
    temp_end = red

    cpu_start = mix(base, green, 0.55)
    cpu_mid = yellow
    cpu_end = red

    free_start = mix(base, green, 0.45)
    free_mid = green
    free_end = mix(green, fg, 0.25)

    cached_start = mix(base, blue, 0.45)
    cached_mid = blue
    cached_end = mix(blue, fg, 0.25)

    available_start = mix(base, yellow, 0.45)
    available_mid = yellow
    available_end = mix(yellow, fg, 0.25)

    used_start = mix(base, accent, 0.45)
    used_mid = accent
    used_end = red

    download_start = mix(base, cyan, 0.45)
    download_mid = cyan
    download_end = mix(cyan, fg, 0.25)

    upload_start = mix(base, magenta, 0.45)
    upload_mid = magenta
    upload_end = mix(magenta, fg, 0.25)

    process_start = mix(base, accent, 0.45)
    process_mid = mix(accent, cyan, 0.35)
    process_end = cyan

    # When btop's theme_background is false, empty main_bg makes terminal transparent.
    # We always emit the theme bg; user can toggle theme_background in btop.conf.
    entries = {
        "main_bg": css(bg),
        "main_fg": css(fg),
        "title": css(title),
        "hi_fg": css(hi_fg),
        "selected_bg": css(selected_bg),
        "selected_fg": css(selected_fg),
        "inactive_fg": css(inactive),
        "graph_text": css(graph_text),
        "meter_bg": css(meter_bg),
        "proc_misc": css(proc_misc),
        "cpu_box": css(accent),
        "mem_box": css(green),
        "net_box": css(cyan),
        "proc_box": css(magenta),
        "div_line": css(div_line),
        "temp_start": css(temp_start),
        "temp_mid": css(temp_mid),
        "temp_end": css(temp_end),
        "cpu_start": css(cpu_start),
        "cpu_mid": css(cpu_mid),
        "cpu_end": css(cpu_end),
        "free_start": css(free_start),
        "free_mid": css(free_mid),
        "free_end": css(free_end),
        "cached_start": css(cached_start),
        "cached_mid": css(cached_mid),
        "cached_end": css(cached_end),
        "available_start": css(available_start),
        "available_mid": css(available_mid),
        "available_end": css(available_end),
        "used_start": css(used_start),
        "used_mid": css(used_mid),
        "used_end": css(used_end),
        "download_start": css(download_start),
        "download_mid": css(download_mid),
        "download_end": css(download_end),
        "upload_start": css(upload_start),
        "upload_mid": css(upload_mid),
        "upload_end": css(upload_end),
        "process_start": css(process_start),
        "process_mid": css(process_mid),
        "process_end": css(process_end),
    }

    lines = [
        f"# Generated from HyDE theme: {theme_name}",
        "# Source: hyde/lib/btop-sync.py",
    ]
    for k, v in entries.items():
        lines.append(f'theme[{k}]="{v}"')
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--theme-css", required=True, help="HyDE-generated waybar theme.css")
    parser.add_argument("--theme-dir", required=True, help="Active HyDE theme directory")
    parser.add_argument("--theme-name", default="HyDE", help="Active HyDE theme name")
    parser.add_argument("--out", required=True, help="Output btop theme path")
    parser.add_argument("--conf", default=os.path.expanduser("~/.config/btop/btop.conf"), help="btop config to point at the generated theme")
    args = parser.parse_args()

    kitty_theme = os.path.join(args.theme_dir, "kitty.theme")
    explicit_accent = None
    colors = read_theme_css(args.theme_css)
    if "accent" in colors:
        explicit_accent = colors["accent"]

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    rendered = build(args.theme_css, kitty_theme, args.theme_name, explicit_accent)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(rendered)

    ensure_btop_conf(args.conf, "hyde")
    print(f"btop-sync: wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
