#!/usr/bin/env python3
"""Translate the active HyDE theme into a VS Code colour theme.

Writes a small local extension (``local.hyde-theme``) whose theme file is
regenerated on every HyDE theme switch, and makes it the active colour theme in
the VS Code user settings.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme_palette import build_palette, resolve_theme_inputs  # noqa: E402

THEME_LABEL = "HyDE Active"
EXTENSION_ID = "local.hyde-theme"
EXTENSION_NAME = "local.hyde-theme-1.0.0"
EXTENSION_UUID = "6f1d0c4a-3f2e-4a8c-9b77-687964652d6b"
THEME_FILE = "themes/hyde-color-theme.json"


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def luminance(value: str) -> float:
    r, g, b = (channel / 255.0 for channel in hex_to_rgb(value))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def with_alpha(value: str, alpha: float) -> str:
    r, g, b = hex_to_rgb(value)
    return f"#{r:02x}{g:02x}{b:02x}{round(alpha * 255):02x}"


def rgba(value: str, alpha: float) -> str:
    r, g, b = hex_to_rgb(value)
    return f"rgba({r}, {g}, {b}, {alpha:.2f})"


def build_theme(palette: dict) -> dict:
    colors = palette["scalars"]
    diff = palette["diff"]
    git = palette["git"]
    terminal = palette["terminal"]

    bg = colors["bg"]
    fg = colors["fg"]
    dark = colors["bg_dark"]
    dark1 = colors["bg_dark1"]
    highlight = colors["bg_highlight"]
    accent = colors["accent"]
    border = colors["border"]
    comment = colors["comment"]
    fg_dark = colors["fg_dark"]
    fg_gutter = colors["fg_gutter"]
    visual = colors["bg_visual"]
    search = colors["bg_search"]

    dark_text = colors["terminal_black"]
    if luminance(dark_text) > 0.45:
        dark_text = colors["black"]
    on_accent = dark_text if luminance(accent) > 0.5 else "#ffffff"

    workbench = {
        # Base surfaces
        "foreground": fg,
        "descriptionForeground": comment,
        "errorForeground": colors["error"],
        "focusBorder": accent,
        "contrastBorder": border,
        "selection.background": with_alpha(accent, 0.40),
        "widget.shadow": with_alpha("#000000", 0.35),
        "widget.border": border,
        "sash.hoverBorder": accent,
        # Editor
        "editor.background": bg,
        "editor.foreground": fg,
        "editorCursor.foreground": accent,
        "editor.lineHighlightBackground": highlight,
        "editor.lineHighlightBorder": with_alpha(highlight, 0.0),
        "editor.selectionBackground": visual,
        "editor.inactiveSelectionBackground": with_alpha(visual, 0.55),
        "editor.selectionHighlightBackground": with_alpha(visual, 0.55),
        "editor.wordHighlightBackground": with_alpha(visual, 0.55),
        "editor.wordHighlightStrongBackground": with_alpha(search, 0.65),
        "editor.findMatchBackground": with_alpha(accent, 0.45),
        "editor.findMatchHighlightBackground": with_alpha(accent, 0.25),
        "editor.findMatchBorder": accent,
        "editor.hoverHighlightBackground": with_alpha(visual, 0.45),
        "editorLink.activeForeground": colors["blue"],
        "editorWhitespace.foreground": colors["dark3"],
        "editorIndentGuide.background1": colors["dark3"],
        "editorIndentGuide.activeBackground1": colors["dark5"],
        "editorRuler.foreground": colors["dark3"],
        "editorBracketMatch.background": with_alpha(accent, 0.20),
        "editorBracketMatch.border": accent,
        "editorGutter.background": bg,
        "editorGutter.addedBackground": colors["green"],
        "editorGutter.modifiedBackground": colors["blue"],
        "editorGutter.deletedBackground": colors["red"],
        "editorLineNumber.foreground": fg_gutter,
        "editorLineNumber.activeForeground": accent,
        "editorCodeLens.foreground": comment,
        "editorInlayHint.foreground": comment,
        "editorInlayHint.background": highlight,
        "editorError.foreground": colors["error"],
        "editorWarning.foreground": colors["warning"],
        "editorInfo.foreground": colors["info"],
        "editorHint.foreground": colors["hint"],
        "editorWidget.background": dark,
        "editorWidget.foreground": fg,
        "editorWidget.border": border,
        "editorSuggestWidget.background": dark,
        "editorSuggestWidget.border": border,
        "editorSuggestWidget.foreground": fg,
        "editorSuggestWidget.highlightForeground": accent,
        "editorSuggestWidget.selectedBackground": visual,
        "editorHoverWidget.background": dark,
        "editorHoverWidget.foreground": fg,
        "editorHoverWidget.border": border,
        "editorGroup.border": border,
        "editorGroupHeader.tabsBackground": dark,
        "editorGroupHeader.noTabsBackground": dark,
        "editorGroupHeader.tabsBorder": border,
        "editorOverviewRuler.border": border,
        # Tabs and breadcrumbs
        "tab.activeBackground": bg,
        "tab.activeForeground": fg,
        "tab.activeBorderTop": accent,
        "tab.inactiveBackground": dark,
        "tab.inactiveForeground": comment,
        "tab.border": border,
        "tab.hoverBackground": highlight,
        "tab.unfocusedActiveBackground": bg,
        "breadcrumb.background": bg,
        "breadcrumb.foreground": comment,
        "breadcrumb.focusForeground": fg,
        "breadcrumb.activeSelectionForeground": accent,
        "breadcrumbPicker.background": dark,
        # Activity bar, sidebar, status bar
        "activityBar.background": dark,
        "activityBar.foreground": fg,
        "activityBar.inactiveForeground": comment,
        "activityBar.activeBorder": accent,
        "activityBar.activeBackground": with_alpha(visual, 0.55),
        "activityBar.border": border,
        "activityBarBadge.background": accent,
        "activityBarBadge.foreground": on_accent,
        "sideBar.background": dark,
        "sideBar.foreground": fg,
        "sideBar.border": border,
        "sideBarTitle.foreground": fg,
        "sideBarSectionHeader.background": dark1,
        "sideBarSectionHeader.foreground": fg,
        "sideBarSectionHeader.border": border,
        "sideBarActivityBarTop.border": border,
        "list.activeSelectionBackground": visual,
        "list.activeSelectionForeground": fg,
        "list.inactiveSelectionBackground": with_alpha(visual, 0.60),
        "list.inactiveSelectionForeground": fg,
        "list.hoverBackground": highlight,
        "list.hoverForeground": fg,
        "list.focusBackground": visual,
        "list.focusForeground": fg,
        "list.highlightForeground": accent,
        "list.errorForeground": colors["error"],
        "list.warningForeground": colors["warning"],
        "listFilterWidget.background": dark,
        "listFilterWidget.outline": accent,
        "listFilterWidget.noMatchesOutline": colors["error"],
        "statusBar.background": dark,
        "statusBar.foreground": fg,
        "statusBar.border": border,
        "statusBar.noFolderBackground": dark1,
        "statusBar.debuggingBackground": colors["orange"],
        "statusBar.debuggingForeground": on_accent,
        "statusBarItem.hoverBackground": highlight,
        "statusBarItem.activeBackground": visual,
        "statusBarItem.remoteBackground": accent,
        "statusBarItem.remoteForeground": on_accent,
        "statusBarItem.prominentBackground": dark1,
        "statusBarItem.warningBackground": colors["warning"],
        "statusBarItem.warningForeground": dark_text,
        "titleBar.activeBackground": dark,
        "titleBar.activeForeground": fg,
        "titleBar.inactiveBackground": dark1,
        "titleBar.inactiveForeground": comment,
        "titleBar.border": border,
        "menu.background": dark,
        "menu.foreground": fg,
        "menu.border": border,
        "menu.selectionBackground": visual,
        "menu.selectionForeground": fg,
        "menu.separatorBackground": border,
        "menubar.selectionBackground": highlight,
        "menubar.selectionForeground": fg,
        # Inputs and buttons
        "input.background": dark,
        "input.foreground": fg,
        "input.border": border,
        "input.placeholderForeground": comment,
        "inputOption.activeBorder": accent,
        "inputOption.activeBackground": with_alpha(accent, 0.20),
        "inputOption.activeForeground": fg,
        "inputValidation.errorBorder": colors["error"],
        "inputValidation.warningBorder": colors["warning"],
        "inputValidation.infoBorder": colors["info"],
        "button.background": accent,
        "button.foreground": on_accent,
        "button.hoverBackground": colors["border_highlight"],
        "button.secondaryBackground": dark1,
        "button.secondaryForeground": fg,
        "button.secondaryHoverBackground": highlight,
        "badge.background": accent,
        "badge.foreground": on_accent,
        "checkbox.background": dark,
        "checkbox.border": border,
        "dropdown.background": dark,
        "dropdown.foreground": fg,
        "dropdown.border": border,
        "dropdown.listBackground": dark,
        "scrollbar.shadow": with_alpha("#000000", 0.35),
        "scrollbarSlider.background": with_alpha(border, 0.35),
        "scrollbarSlider.hoverBackground": with_alpha(accent, 0.50),
        "scrollbarSlider.activeBackground": with_alpha(accent, 0.65),
        "progressBar.background": accent,
        # Panels, terminal, notifications
        "panel.background": dark,
        "panel.border": border,
        "panelTitle.activeForeground": fg,
        "panelTitle.activeBorder": accent,
        "panelTitle.inactiveForeground": comment,
        "panelInput.border": border,
        "terminal.background": bg,
        "terminal.foreground": fg,
        "terminal.border": border,
        "terminal.selectionBackground": visual,
        "terminalCursor.foreground": accent,
        "notifications.background": dark,
        "notifications.foreground": fg,
        "notifications.border": border,
        "notificationCenter.border": border,
        "notificationCenterHeader.background": dark1,
        "notificationCenterHeader.foreground": fg,
        "notificationsErrorIcon.foreground": colors["error"],
        "notificationsWarningIcon.foreground": colors["warning"],
        "notificationsInfoIcon.foreground": colors["info"],
        # Git decorations
        "gitDecoration.addedResourceForeground": git["add"],
        "gitDecoration.modifiedResourceForeground": git["change"],
        "gitDecoration.deletedResourceForeground": git["delete"],
        "gitDecoration.renamedResourceForeground": colors["cyan"],
        "gitDecoration.untrackedResourceForeground": colors["green"],
        "gitDecoration.ignoredResourceForeground": git["ignore"],
        "gitDecoration.conflictingResourceForeground": colors["orange"],
        "gitDecoration.stageModifiedResourceForeground": git["change"],
        "gitDecoration.stageDeletedResourceForeground": git["delete"],
        "gitDecoration.submoduleResourceForeground": colors["magenta"],
        # Diff
        "diffEditor.insertedTextBackground": with_alpha(diff["add"], 0.45),
        "diffEditor.removedTextBackground": with_alpha(diff["delete"], 0.45),
        "diffEditor.insertedLineBackground": with_alpha(diff["add"], 0.20),
        "diffEditor.removedLineBackground": with_alpha(diff["delete"], 0.20),
        "diffEditor.diagonalFill": with_alpha(border, 0.35),
        "diffEditor.border": border,
        # Peek views and misc
        "peekView.border": accent,
        "peekViewEditor.background": dark,
        "peekViewEditorGutter.background": dark1,
        "peekViewEditor.matchHighlightBackground": with_alpha(accent, 0.35),
        "peekViewResult.background": dark1,
        "peekViewResult.fileForeground": fg,
        "peekViewResult.lineForeground": fg_dark,
        "peekViewResult.matchHighlightBackground": with_alpha(accent, 0.35),
        "peekViewResult.selectionBackground": visual,
        "peekViewTitle.background": dark1,
        "peekViewTitleDescription.foreground": comment,
        "peekViewTitleLabel.foreground": fg,
        "textLink.foreground": colors["blue"],
        "textLink.activeForeground": colors["cyan"],
        "textPreformat.foreground": colors["yellow"],
        "textBlockQuote.background": dark,
        "textBlockQuote.border": border,
        "textCodeBlock.background": dark,
        "textSeparator.foreground": border,
        "problemsErrorIcon.foreground": colors["error"],
        "problemsWarningIcon.foreground": colors["warning"],
        "problemsInfoIcon.foreground": colors["info"],
        "quickInput.background": dark,
        "quickInput.foreground": fg,
        "quickInputList.focusBackground": visual,
        "quickInputList.focusForeground": fg,
        "quickInputTitle.background": dark1,
        "keybindingLabel.background": dark1,
        "keybindingLabel.foreground": fg,
        "keybindingLabel.border": border,
        "keybindingLabel.bottomBorder": border,
    }

    ansi_map = {
        "black": "terminal.ansiBlack",
        "black_bright": "terminal.ansiBrightBlack",
        "red": "terminal.ansiRed",
        "red_bright": "terminal.ansiBrightRed",
        "green": "terminal.ansiGreen",
        "green_bright": "terminal.ansiBrightGreen",
        "yellow": "terminal.ansiYellow",
        "yellow_bright": "terminal.ansiBrightYellow",
        "blue": "terminal.ansiBlue",
        "blue_bright": "terminal.ansiBrightBlue",
        "magenta": "terminal.ansiMagenta",
        "magenta_bright": "terminal.ansiBrightMagenta",
        "cyan": "terminal.ansiCyan",
        "cyan_bright": "terminal.ansiBrightCyan",
        "white": "terminal.ansiWhite",
        "white_bright": "terminal.ansiBrightWhite",
    }
    for key, theme_key in ansi_map.items():
        if key in terminal:
            workbench[theme_key] = terminal[key]

    token_colors = [
        {
            "name": "Comment",
            "scope": ["comment", "punctuation.definition.comment"],
            "settings": {"foreground": comment, "fontStyle": "italic"},
        },
        {
            "name": "String",
            "scope": ["string", "string.quoted", "string.template", "punctuation.definition.string"],
            "settings": {"foreground": colors["green"]},
        },
        {
            "name": "Number and constant",
            "scope": ["constant.numeric", "constant.language", "constant.character", "constant.other", "support.constant"],
            "settings": {"foreground": colors["yellow"]},
        },
        {
            "name": "Keyword and storage",
            "scope": ["keyword", "storage", "storage.type", "storage.modifier", "keyword.control", "keyword.operator.new"],
            "settings": {"foreground": colors["magenta"]},
        },
        {
            "name": "Operator",
            "scope": ["keyword.operator", "keyword.operator.assignment", "keyword.operator.logical"],
            "settings": {"foreground": fg_dark},
        },
        {
            "name": "Function",
            "scope": ["entity.name.function", "support.function", "meta.function-call", "variable.function"],
            "settings": {"foreground": colors["blue"]},
        },
        {
            "name": "Type and class",
            "scope": ["entity.name.type", "entity.name.class", "support.type", "support.class", "entity.other.inherited-class"],
            "settings": {"foreground": colors["cyan"]},
        },
        {
            "name": "Variable",
            "scope": ["variable", "variable.other.readwrite", "variable.other.constant", "meta.definition.variable"],
            "settings": {"foreground": fg},
        },
        {
            "name": "Parameter",
            "scope": ["variable.parameter", "meta.function.parameters"],
            "settings": {"foreground": colors["red"]},
        },
        {
            "name": "Tag and component",
            "scope": ["entity.name.tag", "support.class.component", "punctuation.definition.tag"],
            "settings": {"foreground": colors["red"]},
        },
        {
            "name": "Attribute",
            "scope": ["entity.other.attribute-name", "support.type.property-name"],
            "settings": {"foreground": colors["yellow"]},
        },
        {
            "name": "Punctuation",
            "scope": ["punctuation", "meta.brace", "punctuation.separator", "punctuation.terminator"],
            "settings": {"foreground": fg_dark},
        },
        {
            "name": "Invalid",
            "scope": ["invalid", "invalid.illegal"],
            "settings": {"foreground": colors["red"], "fontStyle": "bold"},
        },
        {
            "name": "Markup heading",
            "scope": ["markup.heading", "entity.name.section"],
            "settings": {"foreground": accent, "fontStyle": "bold"},
        },
        {
            "name": "Markup bold",
            "scope": ["markup.bold"],
            "settings": {"foreground": colors["yellow"], "fontStyle": "bold"},
        },
        {
            "name": "Markup italic",
            "scope": ["markup.italic"],
            "settings": {"foreground": fg, "fontStyle": "italic"},
        },
        {
            "name": "Markup link",
            "scope": ["markup.underline.link"],
            "settings": {"foreground": colors["blue"], "fontStyle": "underline"},
        },
        {
            "name": "Markup code",
            "scope": ["markup.inline.raw", "markup.fenced_code"],
            "settings": {"foreground": colors["green"]},
        },
        {
            "name": "Preprocessor",
            "scope": ["meta.preprocessor", "entity.name.function.preprocessor"],
            "settings": {"foreground": colors["orange"]},
        },
        {
            "name": "Diff inserted",
            "scope": ["markup.inserted", "meta.diff.header.to-file"],
            "settings": {"foreground": colors["green"]},
        },
        {
            "name": "Diff deleted",
            "scope": ["markup.deleted", "meta.diff.header.from-file"],
            "settings": {"foreground": colors["red"]},
        },
        {
            "name": "Diff changed",
            "scope": ["markup.changed"],
            "settings": {"foreground": colors["yellow"]},
        },
    ]

    return {
        "$schema": "vscode://schemas/color-theme",
        "name": THEME_LABEL,
        "type": palette["background"],
        "colors": workbench,
        "tokenColors": token_colors,
    }


def package_json(palette: dict) -> dict:
    ui_theme = "vs" if palette["background"] == "light" else "vs-dark"
    return {
        "name": "hyde-theme",
        "displayName": "HyDE Active Theme",
        "description": "Colour theme regenerated from the active HyDE theme.",
        "version": "1.0.0",
        "publisher": "local",
        "engines": {"vscode": "^1.60.0"},
        "categories": ["Themes"],
        "contributes": {
            "themes": [
                {
                    "label": THEME_LABEL,
                    "uiTheme": ui_theme,
                    "path": f"./{THEME_FILE}",
                }
            ]
        },
    }


def default_extension_dirs() -> list[str]:
    home = os.path.expanduser("~")
    roots = []
    for appdir in (".vscode-oss", ".vscode"):
        root = os.path.join(home, appdir)
        if os.path.isdir(root):
            roots.append(appdir)
    if not roots:
        roots = [".vscode-oss"]
    return [os.path.join(home, appdir, "extensions") for appdir in roots]


def default_settings_paths() -> list[str]:
    home = os.path.expanduser("~")
    config = os.path.join(home, ".config")
    names = []
    for name in ("Code - OSS", "Code", "VSCodium"):
        if os.path.isdir(os.path.join(config, name)):
            names.append(name)
    if not names:
        names = ["Code - OSS"]
    return [os.path.join(config, name, "User", "settings.json") for name in names]


def register_extension(base: str, ext_dir: str) -> None:
    """Add the theme extension to VS Code's extension cache when one exists.

    VS Code trusts ``extensions/extensions.json`` once it has been written and
    does not rescan the directory, so manually deployed extensions must be
    registered there to be picked up by a running/restarted editor.
    """
    cache = os.path.join(base, "extensions.json")
    if not os.path.isfile(cache):
        return
    try:
        with open(cache, encoding="utf-8") as handle:
            entries = json.load(handle)
    except (OSError, ValueError):
        return
    if not isinstance(entries, list):
        return

    entry = {
        "identifier": {"id": EXTENSION_ID, "uuid": EXTENSION_UUID},
        "version": "1.0.0",
        "location": {"$mid": 1, "path": ext_dir, "scheme": "file"},
        "relativeLocation": EXTENSION_NAME,
        "metadata": {
            "installedTimestamp": int(time.time() * 1000),
            "pinned": False,
            "source": "vsix",
            "id": EXTENSION_UUID,
            "publisherDisplayName": "local",
            "targetPlatform": "universal",
            "updated": False,
            "private": False,
            "isPreReleaseVersion": False,
            "hasPreReleaseVersion": False,
        },
    }
    kept = [
        item
        for item in entries
        if not (
            isinstance(item, dict)
            and isinstance(item.get("identifier"), dict)
            and item["identifier"].get("id") == EXTENSION_ID
        )
    ]
    kept.append(entry)
    tmp = cache + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as handle:
            json.dump(kept, handle, indent=2)
            handle.write("\n")
        os.replace(tmp, cache)
    except OSError:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def update_settings(path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = ""
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
        except OSError:
            text = ""

    if not text.strip():
        content = json.dumps({"workbench.colorTheme": THEME_LABEL}, indent=4) + "\n"
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return

    pattern = re.compile(r'("workbench\.colorTheme"\s*:\s*)"(?:\\.|[^"\\])*"')
    if pattern.search(text):
        updated = pattern.sub(
            lambda match: match.group(1) + json.dumps(THEME_LABEL), text, count=1
        )
    else:
        closing = text.rfind("}")
        if closing == -1:
            updated = json.dumps({"workbench.colorTheme": THEME_LABEL}, indent=4) + "\n"
        else:
            before = text[:closing].rstrip()
            stripped = before.lstrip()
            entry = f'"workbench.colorTheme": {json.dumps(THEME_LABEL)}'
            if stripped in ("", "{"):
                insertion = entry
                prefix = before if before.endswith("{") else before + "{\n    "
            else:
                insertion = ",\n    " + entry
                prefix = before
            updated = prefix + insertion + "\n}" + text[closing + 1 :]

    with open(path, "w", encoding="utf-8") as handle:
        handle.write(updated)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--theme-css", default=os.path.expanduser("~/.config/waybar/theme.css"))
    parser.add_argument("--theme-dir", default="")
    parser.add_argument("--theme-name", default=os.environ.get("HYDE_THEME", "HyDE"))
    parser.add_argument("--extension-dir", action="append", default=[])
    parser.add_argument("--settings", action="append", default=[])
    args = parser.parse_args()

    theme_css, kitty_theme, explicit_accent = resolve_theme_inputs(
        args.theme_css, args.theme_dir
    )
    try:
        palette = build_palette(theme_css, kitty_theme, args.theme_name, explicit_accent)
        theme = build_theme(palette)
        package = package_json(palette)
    except Exception as error:  # noqa: BLE001
        print(f"vscode-sync: {error}", file=sys.stderr)
        return 1

    extension_dirs = args.extension_dir or default_extension_dirs()
    for base in extension_dirs:
        ext_dir = os.path.join(base, EXTENSION_NAME)
        theme_path = os.path.join(ext_dir, THEME_FILE)
        os.makedirs(os.path.dirname(theme_path), exist_ok=True)
        with open(os.path.join(ext_dir, "package.json"), "w", encoding="utf-8") as handle:
            json.dump(package, handle, indent=2)
            handle.write("\n")
        with open(theme_path, "w", encoding="utf-8") as handle:
            json.dump(theme, handle, indent=2)
            handle.write("\n")
        register_extension(base, ext_dir)
        print(f"vscode-sync: wrote {theme_path}")

    settings_paths = args.settings or default_settings_paths()
    for path in settings_paths:
        try:
            update_settings(path)
        except OSError as error:
            print(f"vscode-sync: could not update {path}: {error}", file=sys.stderr)
            continue
        print(f"vscode-sync: set colorTheme in {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
