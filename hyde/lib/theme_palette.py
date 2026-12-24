#!/usr/bin/env python3
"""Shared palette builder for the HyDE -> editor bridges.

Reads the active Waybar theme CSS (written by HyDE for the selected theme) and
the theme's Kitty palette, then derives a complete set of colours that the
Neovim, VS Code and Doom Emacs sync scripts all consume. Keeping the derivation
in one module guarantees the editors stay in step with each other and with the
bar/terminal.
"""
from __future__ import annotations

import os
import re
from typing import Dict, List, Tuple

Color = Tuple[float, float, float, float]

HEX_RE = re.compile(r"^#([0-9a-fA-F]{3,8})$")
RGB_RE = re.compile(r"^rgba?\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*,\s*([0-9.]+)\s*(?:,\s*([0-9.]+)\s*)?\)$")
DEFINE_RE = re.compile(r"@define-color\s+([A-Za-z0-9_-]+)\s+([^;]+);")
KITTY_RE = re.compile(r"^\s*color([0-9]{1,2})\s+(#[0-9a-fA-F]{3,8})\s*$")

BLACK: Color = (0.0, 0.0, 0.0, 1.0)


def parse_color(value: str) -> Color | None:
    value = value.strip()
    match = HEX_RE.match(value)
    if match:
        digits = match.group(1)
        if len(digits) == 3:
            digits = "".join(ch * 2 for ch in digits)
        if len(digits) == 6:
            digits += "ff"
        if len(digits) != 8:
            return None
        return tuple(int(digits[i : i + 2], 16) / 255.0 for i in range(0, 8, 2))  # type: ignore[return-value]
    match = RGB_RE.match(value)
    if match:
        r, g, b = (float(match.group(i)) / 255.0 for i in range(1, 4))
        a = float(match.group(4)) if match.group(4) is not None else 1.0
        return (r, g, b, a)
    return None


def read_theme_css(path: str) -> Dict[str, Color]:
    colors: Dict[str, Color] = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            for line in handle:
                match = DEFINE_RE.search(line)
                if not match:
                    continue
                parsed = parse_color(match.group(2))
                if parsed:
                    colors[match.group(1)] = parsed
    except OSError:
        pass
    return colors


def read_kitty_palette(path: str) -> Dict[int, Color]:
    palette: Dict[int, Color] = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            for line in handle:
                match = KITTY_RE.match(line)
                if not match:
                    continue
                parsed = parse_color(match.group(2))
                if parsed:
                    palette[int(match.group(1))] = parsed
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
    return "#{:02x}{:02x}{:02x}".format(
        round(color[0] * 255), round(color[1] * 255), round(color[2] * 255)
    )


def build_palette(
    theme_css: str,
    kitty_theme: str,
    theme_name: str,
    explicit_accent: Color | None = None,
) -> Dict[str, object]:
    """Return the editor palette as plain hex strings."""
    colors = read_theme_css(theme_css)
    palette = read_kitty_palette(kitty_theme)

    base = colors.get("main-bg") or (0.11, 0.11, 0.11, 1.0)
    fg = colors.get("main-fg") or (0.85, 0.85, 0.85, 1.0)
    accent = explicit_accent or colors.get("wb-act-bg") or colors.get("accent") or fg

    light = luminance(base) > 0.6

    def pick(index: int, fallback: Color) -> Color:
        return palette.get(index) or fallback

    blue = pick(4, accent)
    cyan = pick(6, blue)
    green = pick(2, fg)
    magenta = pick(5, accent)
    red = pick(1, accent)
    yellow = pick(3, fg)
    green1 = pick(10, green)
    green2 = pick(10, green)
    magenta2 = pick(13, magenta)
    red1 = pick(9, red)
    purple = pick(13, magenta)
    terminal_black = pick(0, shade(base, 0.30))

    if explicit_accent:
        red = explicit_accent
        red1 = explicit_accent

    bg = base
    if light:
        bg_dark = shade(base, 0.08)
        bg_dark1 = shade(base, 0.14)
        bg_highlight = shade(base, 0.06)
        black = shade(base, 0.80)
    else:
        bg_dark = shade(base, 0.25)
        bg_dark1 = shade(base, 0.45)
        bg_highlight = mix(base, fg, 0.10)
        black = shade(base, 0.55)

    fg_dark = mix(fg, base, 0.30)
    fg_gutter = mix(base, fg, 0.22)
    comment = mix(fg, base, 0.55)
    dark3 = mix(base, fg, 0.30)
    dark5 = mix(base, fg, 0.45)
    blue0 = mix(base, blue, 0.35)
    blue1 = blue
    blue2 = cyan
    blue5 = mix(blue, fg, 0.35)
    blue6 = mix(blue, fg, 0.55)
    blue7 = mix(base, blue, 0.20)
    border = mix(fg, base, 0.55)
    border_highlight = mix(base, accent, 0.65)
    bg_visual = mix(base, accent, 0.20)
    bg_search = mix(base, accent, 0.45)

    scalars: Dict[str, Color] = {
        "accent": accent,
        "bg": bg,
        "bg_dark": bg_dark,
        "bg_dark1": bg_dark1,
        "bg_highlight": bg_highlight,
        "fg": fg,
        "fg_dark": fg_dark,
        "fg_gutter": fg_gutter,
        "blue": blue,
        "blue0": blue0,
        "blue1": blue1,
        "blue2": blue2,
        "blue5": blue5,
        "blue6": blue6,
        "blue7": blue7,
        "comment": comment,
        "cyan": cyan,
        "dark3": dark3,
        "dark5": dark5,
        "green": green,
        "green1": green1,
        "green2": green2,
        "magenta": magenta,
        "magenta2": magenta2,
        "orange": accent,
        "purple": purple,
        "red": red,
        "red1": red1,
        "teal": cyan,
        "terminal_black": terminal_black,
        "yellow": yellow,
        "black": black,
        "border": border,
        "border_highlight": border_highlight,
        "bg_popup": bg_dark,
        "bg_statusline": bg_dark,
        "bg_sidebar": bg_dark,
        "bg_float": bg_dark,
        "bg_visual": bg_visual,
        "bg_search": bg_search,
        "fg_sidebar": fg_dark,
        "fg_float": fg,
        "error": red,
        "todo": blue,
        "warning": yellow,
        "info": blue,
        "hint": cyan,
    }

    diff = {
        "add": mix(base, green, 0.20),
        "delete": mix(base, red, 0.20),
        "change": mix(base, blue, 0.15),
        "text": mix(base, blue, 0.45),
    }
    git = {
        "ignore": comment,
        "add": green,
        "change": yellow,
        "delete": red,
    }
    terminal = {
        "black": black,
        "black_bright": terminal_black,
        "red": red,
        "red_bright": red1,
        "green": green,
        "green_bright": green1,
        "yellow": yellow,
        "yellow_bright": pick(11, yellow),
        "blue": blue,
        "blue_bright": pick(12, blue),
        "magenta": magenta,
        "magenta_bright": magenta2,
        "cyan": cyan,
        "cyan_bright": pick(14, cyan),
        "white": fg_dark,
        "white_bright": fg,
    }
    rainbow = [blue, yellow, green, cyan, magenta, purple, accent, red]

    return {
        "theme": theme_name,
        "background": "light" if light else "dark",
        "scalars": {name: css(color) for name, color in scalars.items()},
        "diff": {name: css(color) for name, color in diff.items()},
        "git": {name: css(color) for name, color in git.items()},
        "terminal": {name: css(color) for name, color in terminal.items()},
        "rainbow": [css(color) for color in rainbow],
    }


def resolve_theme_inputs(theme_css: str, theme_dir: str) -> Tuple[str, str, Color | None]:
    """Resolve fallback theme.css/kitty.theme paths and the explicit accent."""
    kitty_theme = os.path.join(theme_dir, "kitty.theme") if theme_dir else ""
    waybar_theme = os.path.join(theme_dir, "waybar.theme") if theme_dir else ""
    if not os.path.isfile(theme_css) and waybar_theme and os.path.isfile(waybar_theme):
        theme_css = waybar_theme

    explicit_accent = None
    if waybar_theme and os.path.isfile(waybar_theme):
        explicit_accent = read_theme_css(waybar_theme).get("accent")
    return theme_css, kitty_theme, explicit_accent
