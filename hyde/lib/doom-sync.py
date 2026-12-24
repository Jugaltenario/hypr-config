#!/usr/bin/env python3
"""Translate the active HyDE theme into a Doom Emacs custom theme.

Writes ``~/.config/doom/themes/hyde-theme.el`` defining the ``hyde`` theme.
The Doom config selects ``doom-theme 'hyde`` so every HyDE switch recolours
Emacs on the next start (or when the theme is reloaded).
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme_palette import build_palette, resolve_theme_inputs  # noqa: E402


def elisp_string(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def face_line(name: str, attributes: str) -> str:
    return f" '({name} ((t ({attributes}))))"


def build(theme_css: str, kitty_theme: str, theme_name: str, explicit_accent=None) -> str:
    palette = build_palette(theme_css, kitty_theme, theme_name, explicit_accent)
    c = palette["scalars"]
    d = palette["diff"]
    t = palette["terminal"]
    background = palette["background"]

    accent = c["accent"]
    bg = c["bg"]
    fg = c["fg"]
    dark = c["bg_dark"]
    dark1 = c["bg_dark1"]
    highlight = c["bg_highlight"]
    border = c["border"]
    comment = c["comment"]
    fg_dark = c["fg_dark"]
    fg_gutter = c["fg_gutter"]
    visual = c["bg_visual"]
    search = c["bg_search"]
    on_accent = c["terminal_black"] if _luminance(accent) > 0.45 else "#ffffff"
    if _luminance(on_accent) > 0.45:
        on_accent = "#000000"

    faces: list[tuple[str, str]] = [
        ("default", f":background {bg} :foreground {fg}"),
        ("cursor", f":background {accent}"),
        ("mouse", f":background {accent} :foreground {on_accent}"),
        ("region", f":background {visual} :foreground {fg}"),
        ("highlight", f":background {highlight} :foreground {fg}"),
        ("hl-line", f":background {highlight}"),
        ("fringe", f":background {bg}"),
        ("vertical-border", f":foreground {border}"),
        ("window-divider", f":foreground {border}"),
        ("window-divider-first-pixel", f":foreground {border}"),
        ("window-divider-last-pixel", f":foreground {border}"),
        ("minibuffer-prompt", f":foreground {accent} :weight bold"),
        (
            "mode-line",
            f":background {dark} :foreground {fg} :box (:line-width 1 :color {border})",
        ),
        (
            "mode-line-inactive",
            f":background {dark1} :foreground {fg_dark} :box (:line-width 1 :color {border})",
        ),
        ("mode-line-buffer-id", f":foreground {accent} :weight bold"),
        ("mode-line-emphasis", f":foreground {accent} :weight bold"),
        ("mode-line-highlight", f":background {visual} :foreground {fg}"),
        (
            "header-line",
            f":background {dark} :foreground {fg} :box (:line-width 1 :color {border})",
        ),
        ("header-line-highlight", f":background {visual} :foreground {fg}"),
        ("link", f":foreground {c['blue']} :underline t"),
        ("link-visited", f":foreground {c['magenta']} :underline t"),
        ("shadow", f":foreground {comment}"),
        ("escape-glyph", f":foreground {c['cyan']}"),
        ("homoglyph", f":foreground {c['yellow']}"),
        ("trailing-whitespace", f":background {c['red']}"),
        ("line-number", f":background {bg} :foreground {fg_gutter}"),
        ("line-number-current-line", f":background {highlight} :foreground {accent} :weight bold"),
        ("line-number-major-tick", f":background {bg} :foreground {fg_dark} :weight bold"),
        ("line-number-minor-tick", f":background {bg} :foreground {fg_gutter}"),
        ("fill-column-indicator", f":foreground {c['dark3']}"),
        ("tooltip", f":background {dark} :foreground {fg} :box (:line-width 1 :color {border})"),
        ("isearch", f":background {search} :foreground {fg} :weight bold"),
        ("isearch-fail", f":background {c['red']} :foreground {bg}"),
        ("lazy-highlight", f":background {visual} :foreground {fg}"),
        ("match", f":background {visual} :foreground {fg}"),
        ("secondary-selection", f":background {highlight} :foreground {fg}"),
        ("query-replace", f":background {search} :foreground {fg} :weight bold"),
        ("show-paren-match", f":background {visual} :foreground {accent} :weight bold"),
        ("show-paren-mismatch", f":background {c['red']} :foreground {bg} :weight bold"),
        # Font lock
        ("font-lock-builtin-face", f":foreground {c['cyan']}"),
        ("font-lock-comment-face", f":foreground {comment} :slant italic"),
        ("font-lock-comment-delimiter-face", f":foreground {comment} :slant italic"),
        ("font-lock-doc-face", f":foreground {comment} :slant italic"),
        ("font-lock-string-face", f":foreground {c['green']}"),
        ("font-lock-keyword-face", f":foreground {c['magenta']}"),
        ("font-lock-function-name-face", f":foreground {c['blue']}"),
        ("font-lock-function-call-face", f":foreground {c['blue']}"),
        ("font-lock-variable-name-face", f":foreground {fg}"),
        ("font-lock-variable-use-face", f":foreground {fg}"),
        ("font-lock-type-face", f":foreground {c['cyan']}"),
        ("font-lock-constant-face", f":foreground {c['yellow']}"),
        ("font-lock-number-face", f":foreground {c['yellow']}"),
        ("font-lock-boolean-constant-face", f":foreground {c['yellow']}"),
        ("font-lock-operator-face", f":foreground {fg_dark}"),
        ("font-lock-punctuation-face", f":foreground {fg_dark}"),
        ("font-lock-delimiter-face", f":foreground {fg_dark}"),
        ("font-lock-bracket-face", f":foreground {fg_dark}"),
        ("font-lock-preprocessor-face", f":foreground {c['orange']}"),
        ("font-lock-negation-char-face", f":foreground {c['red']}"),
        ("font-lock-warning-face", f":foreground {c['warning']} :weight bold"),
        ("font-lock-property-name-face", f":foreground {c['cyan']}"),
        ("font-lock-property-use-face", f":foreground {c['cyan']}"),
        ("font-lock-regexp-grouping-backslash", f":foreground {c['yellow']}"),
        ("font-lock-regexp-grouping-construct", f":foreground {c['magenta']}"),
        ("font-lock-escape-face", f":foreground {c['red']}"),
        ("error", f":foreground {c['error']} :weight bold"),
        ("warning", f":foreground {c['warning']} :weight bold"),
        ("success", f":foreground {c['green']} :weight bold"),
        # Org
        ("org-hide", f":foreground {bg}"),
        ("org-level-1", f":foreground {c['blue']} :weight bold :height 1.15"),
        ("org-level-2", f":foreground {c['green']} :weight bold"),
        ("org-level-3", f":foreground {c['cyan']} :weight bold"),
        ("org-level-4", f":foreground {c['yellow']} :weight bold"),
        ("org-level-5", f":foreground {c['magenta']} :weight bold"),
        ("org-level-6", f":foreground {c['purple']} :weight bold"),
        ("org-level-7", f":foreground {accent} :weight bold"),
        ("org-level-8", f":foreground {fg} :weight bold"),
        ("org-block", f":background {dark} :foreground {fg} :extend t"),
        ("org-block-begin-line", f":background {dark} :foreground {comment} :extend t"),
        ("org-block-end-line", f":background {dark} :foreground {comment} :extend t"),
        ("org-code", f":background {dark} :foreground {c['green']}"),
        ("org-verbatim", f":foreground {c['cyan']}"),
        ("org-table", f":foreground {c['cyan']}"),
        ("org-document-title", f":foreground {accent} :weight bold"),
        ("org-document-info", f":foreground {c['yellow']}"),
        ("org-document-info-keyword", f":foreground {comment}"),
        ("org-meta-line", f":foreground {comment}"),
        ("org-link", f":foreground {c['blue']} :underline t"),
        ("org-todo", f":foreground {c['red']} :weight bold"),
        ("org-done", f":foreground {c['green']} :weight bold"),
        ("org-tag", f":foreground {fg_dark}"),
        ("org-priority", f":foreground {c['yellow']} :weight bold"),
        ("org-date", f":foreground {c['cyan']} :underline t"),
        ("org-checkbox", f":foreground {fg_dark}"),
        ("org-checkbox-done-text", f":foreground {comment}"),
        ("org-quote", f":foreground {fg} :slant italic"),
        ("org-verse", f":foreground {fg}"),
        ("org-special-keyword", f":foreground {c['yellow']}"),
        ("org-property-value", f":foreground {fg}"),
        # Diff
        ("diff-added", f":background {d['add']} :foreground {fg} :extend t"),
        ("diff-removed", f":background {d['delete']} :foreground {fg} :extend t"),
        ("diff-changed", f":background {d['change']} :foreground {fg} :extend t"),
        ("diff-refine-added", f":background {c['green']} :foreground {bg}"),
        ("diff-refine-removed", f":background {c['red']} :foreground {bg}"),
        ("diff-refine-changed", f":background {c['yellow']} :foreground {bg}"),
        ("diff-header", f":background {dark} :foreground {fg_dark}"),
        ("diff-file-header", f":background {dark1} :foreground {fg} :weight bold"),
        ("diff-hunk-header", f":background {dark1} :foreground {accent}"),
        # Completion UIs (Corfu/Company/Vertico and friends)
        ("completions-common-part", f":foreground {fg_dark}"),
        ("completions-first-difference", f":foreground {c['yellow']} :weight bold"),
        ("corfu-default", f":background {dark} :foreground {fg}"),
        ("corfu-current", f":background {visual} :foreground {fg} :weight bold"),
        ("corfu-bar", f":background {accent}"),
        ("corfu-border", f":background {border}"),
        ("corfu-annotations", f":foreground {comment}"),
        ("company-tooltip", f":background {dark} :foreground {fg}"),
        ("company-tooltip-selection", f":background {visual} :foreground {fg} :weight bold"),
        ("company-tooltip-common", f":foreground {accent}"),
        ("company-tooltip-common-selection", f":foreground {accent} :weight bold"),
        ("company-scrollbar-bg", f":background {dark}"),
        ("company-scrollbar-fg", f":background {border}"),
        ("vertico-current", f":background {visual} :foreground {fg} :weight bold"),
        ("orderless-match-face-0", f":foreground {c['blue']} :weight bold"),
        ("orderless-match-face-1", f":foreground {c['green']} :weight bold"),
        ("orderless-match-face-2", f":foreground {c['yellow']} :weight bold"),
        ("orderless-match-face-3", f":foreground {c['magenta']} :weight bold"),
        # Help and buttons
        ("help-key-binding", f":background {dark} :foreground {c['cyan']} :box (:line-width -1 :color {border})"),
        ("custom-button", f":background {dark1} :foreground {fg} :box (:line-width 1 :color {border})"),
        ("custom-button-mouse", f":background {visual} :foreground {fg} :box (:line-width 1 :color {border})"),
        ("custom-button-pressed", f":background {accent} :foreground {on_accent} :box (:line-width 1 :color {border})"),
        ("button", f":foreground {accent} :underline t"),
        ("button:hover", f":foreground {c['border_highlight']} :underline t"),
    ]

    lines = [
        ";;; hyde-theme.el --- Active HyDE theme -*- lexical-binding: t; -*-",
        ";; Generated by HyDE -> Doom Emacs bridge. Do not edit by hand.",
        f";; HyDE theme: {theme_name}",
        "",
        f"(deftheme hyde \"Doom Emacs theme synced from the active HyDE theme ({_elisp_comment(theme_name)}).\")",
        "",
        "(custom-theme-set-faces",
        " 'hyde",
    ]
    for name, attributes in faces:
        lines.append(face_line(name, elisp_string_attrs(attributes)))
    lines.append(")")
    lines.append("")
    lines.append("(custom-theme-set-variables")
    lines.append(" 'hyde")
    lines.append(f" '(frame-background-mode '{background})")
    for name in (
        "black",
        "red",
        "green",
        "yellow",
        "blue",
        "magenta",
        "cyan",
        "white",
    ):
        lines.append(f" '(ansi-color-{name} {elisp_string(t[name])})")
    for name in (
        "black",
        "red",
        "green",
        "yellow",
        "blue",
        "magenta",
        "cyan",
        "white",
    ):
        bright = f"{name}_bright"
        lines.append(f" '(ansi-color-bright-{name} {elisp_string(t[bright])})")
    lines.append(")")
    lines.append("")
    lines.append("(provide-theme 'hyde)")
    lines.append("")
    lines.append(";;; hyde-theme.el ends here")
    return "\n".join(lines) + "\n"


def _elisp_comment(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _luminance(value: str) -> float:
    value = value.lstrip("#")
    r, g, b = (int(value[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def elisp_string_attrs(attributes: str) -> str:
    """Quote attribute values (colours/symbols) that need string literals."""
    import re

    # Attach quotes to hex/rgb colours, preserving keyword names and numbers.
    def quote_color(match: re.Match) -> str:
        value = match.group(0)
        if value.startswith('"'):
            return value
        return '"' + value + '"'

    attributes = re.sub(r"#[0-9a-fA-F]{3,8}", quote_color, attributes)
    attributes = re.sub(r"\b(t|nil)\b", lambda m: m.group(0), attributes)
    return attributes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--theme-css", default=os.path.expanduser("~/.config/waybar/theme.css"))
    parser.add_argument("--theme-dir", default="")
    parser.add_argument("--theme-name", default=os.environ.get("HYDE_THEME", "HyDE"))
    parser.add_argument(
        "--out", default=os.path.expanduser("~/.config/doom/themes/hyde-theme.el")
    )
    args = parser.parse_args()

    theme_css, kitty_theme, explicit_accent = resolve_theme_inputs(
        args.theme_css, args.theme_dir
    )
    try:
        content = build(theme_css, kitty_theme, args.theme_name, explicit_accent)
    except Exception as error:  # noqa: BLE001
        print(f"doom-sync: {error}", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(content)
    print(f"doom-sync: wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
