#!/usr/bin/env python3
"""Generate all four Poimandres Zed themes (Poimandres & Storm — unbordered & bordered) in themes/poimandres.json.

Usage: python3 scripts/build.py

Faithful to drcmda/poimandres-theme with toned-down non-glaring whites (#cbd7e4),
muted file-explorer text (#959cbe / #a2a9ca), max-readability Storm (#202430 editor / #1b1e28 shell),
harmonized Poimandres git colors + crisp gutter bars, clean file selector highlight,
and a pure white (#ffffff) primary cursor.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "themes"
SCHEMA = "https://zed.dev/schema/themes/v0.2.0.json"
AUTHOR = "Dallas Gere"
TRANSPARENT = "#00000000"
GIT_DIM = 0.92


def blend(fg, alpha, bg):
    """Straight sRGB mix: alpha of fg over bg."""
    a = [int(fg[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * alpha + y * (1 - alpha)):02x}" for x, y in zip(a, b))


def tok(color, style="normal", weight=400):
    return {"color": color, "font_style": style, "font_weight": weight}


# Poimandres palettes tuned for readability (matching poimandres-custom-theme for VS Code).
PALETTES = {
    "default": {
        "mint": "#5de4c7",
        "mint_flow_alpha": 0xc0 / 255,
        "teal": "#5fb3a1",
        "light_blue": "#add7ff",
        "cyan": "#89ddff",
        "steel": "#91b4d5",
        "blue_gray": "#a6accd",
        "type_col": None,           # alpha-composited #a6accd at 0xc0 over editor bg
        "pink": "#d0679d",
        "yellow": "#e6dfa4",        # #fffac2 eased slightly
        "white": "#cbd7e4",         # #e4f0fb toned down so white doesn't glare
        "call_alpha": 0xd0 / 255,
        "comment": "#767c9d",
        "comment_syntax": None,     # alpha-composited #767c9d at 0xb0 over editor bg
        "ui_text": "#959cbe",       # muted file explorer / UI text
        "ui_muted": "#767c9d",
        "ui_disabled": "#505670",
        "line_number": "#565d78",
    },
    "storm": {
        "mint": "#5de4c7",
        "mint_flow_alpha": 0xe0 / 255,
        "teal": "#68c4b0",
        "light_blue": "#add7ff",
        "cyan": "#89ddff",
        "steel": "#9bc0e3",
        "blue_gray": "#b0b7d8",
        "type_col": "#9ca4c7",
        "pink": "#e075ac",
        "yellow": "#e6dfa4",
        "white": "#d4e0ec",         # lifted slightly on #202430 for crisp readability
        "call_alpha": 0xe6 / 255,
        "comment": "#858cae",
        "comment_syntax": "#7f86a8",
        "ui_text": "#a2a9ca",       # brightened slightly for Storm file explorer
        "ui_muted": "#878eb0",
        "ui_disabled": "#565d78",
        "line_number": "#636b88",
    },
}

GIT = {
    "added": "#5de4c7",
    "modified": "#e6dfa4",
    "deleted": "#d0679d",
    "conflict": "#e08e79",
    "ignored": "#767c9d",
    "gutter_added": "#5de4c7",
    "gutter_modified": "#89ddff",
    "gutter_deleted": "#d0679d",
}

BASES = {
    "default": {
        "label": "Poimandres",
        "palette": "default",
        "editor": "#1b1e28",
        "shell_bordered": "#161922",
        "elevated": "#222634",
        "line": "#232737",
        "selection": "#30364d",
        "border": "#252938",
        "border_variant": "#222634",
        "wrap": "#252938",
        "wrap_active": "#343a4f",
        "indent": "#262a39",
        "indent_active": "#3c425a",
    },
    "storm": {
        "label": "Poimandres Storm",
        "palette": "storm",
        "editor": "#202430",
        "shell_bordered": "#1b1e28",
        "elevated": "#272c3b",
        "line": "#282d3c",
        "selection": "#343d56",
        "border": "#2d3346",
        "border_variant": "#272c3d",
        "wrap": "#2b3042",
        "wrap_active": "#3d455e",
        "indent": "#2b3042",
        "indent_active": "#454d69",
    },
}


def build_syntax(editor_bg, pal):
    # Official Poimandres alpha-composited token colors over the variant's editor bg.
    comment = pal["comment_syntax"] or blend(pal["comment"], 0xb0 / 255, editor_bg)
    mint_flow = blend(pal["mint"], pal["mint_flow_alpha"], editor_bg)
    type_col = pal["type_col"] or blend(pal["blue_gray"], 0xc0 / 255, editor_bg)
    call_col = blend(pal["white"], pal["call_alpha"], editor_bg)

    groups = [
        (tok(comment, "italic", 400), ("comment", "comment.doc")),
        (tok(comment, "normal", 400), ("hint", "predictive")),
        # Mint: strings, numbers, booleans, `this`, diff plus
        (tok(pal["mint"]), (
            "string", "string.doc", "string.special", "text.literal", "link_text",
            "number", "boolean", "variable.special", "diff.plus",
        )),
        # Alpha-composited mint: control-flow keywords (return, await, import, export, async)
        (tok(mint_flow), (
            "keyword.return", "keyword.coroutine", "keyword.import",
            "keyword.export", "keyword.modifier", "keyword.control",
        )),
        # Teal-mint: attributes, regex, escapes
        (tok(pal["teal"]), (
            "attribute", "string.regex", "string.escape", "selector", "selector.pseudo",
        )),
        # Light sky blue: function definitions, constants, tags, JSON keys
        (tok(pal["light_blue"]), (
            "function", "function.definition", "function.method", "function.builtin",
            "constant", "property.json_key", "tag", "tag.doctype", "title", "link_uri",
        )),
        # Softened white: function & method calls
        (tok(call_col), ("function.call", "function.method.call")),
        # Steel blue: storage/type keywords, operators, constructors, namespaces
        (tok(pal["steel"]), (
            "keyword.storage", "keyword.type", "keyword.function", "keyword.operator",
            "keyword.directive", "preproc", "operator", "constructor", "namespace",
            "enum", "string.special.symbol",
        )),
        # Muted blue-gray: types
        (tok(type_col), ("type", "type.builtin", "type.interface", "type.parameter")),
        # Blue-gray: general keywords & punctuation
        (tok(pal["blue_gray"]), (
            "keyword", "keyword.conditional", "keyword.repeat",
            "punctuation", "punctuation.bracket", "punctuation.delimiter",
            "punctuation.list_marker", "punctuation.markup", "punctuation.special",
        )),
        # Berry pink: exceptions (try/catch/throw), null/undefined, diff minus
        (tok(pal["pink"]), (
            "keyword.exception", "constant.builtin", "function.special",
            "diff.minus", "variant",
        )),
        # Dimmed ice white: variables, parameters, properties
        (tok(pal["white"]), (
            "variable", "variable.parameter", "variable.member", "property",
            "label", "embedded", "emphasis", "emphasis.strong", "primary",
        )),
    ]
    syntax = {}
    for entry, keys in groups:
        for key in keys:
            syntax[key] = dict(entry)
    return dict(sorted(syntax.items()))




def subheader_bg(editor_bg, fg):
    """Clearly distinct multibuffer / git diff file header background."""
    def _mix(a, t, b):
        ca = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
        cb = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
        return "#" + "".join(f"{round(x * t + y * (1 - t)):02x}" for x, y in zip(ca, cb))
    is_light = int(editor_bg[1:3], 16) > 128
    # Lift cleanly on dark themes (14% toward fg), darken slightly on light themes (10% toward fg).
    return _mix(fg[:7], 0.10 if is_light else 0.14, editor_bg[:7])


def visible_invisible(fg, selection, editor_bg):
    """Compute editor.invisible so whitespace dots stay clearly legible over selected text."""
    def _mix(a, t, b):
        ca = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
        cb = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
        return "#" + "".join(f"{round(x * t + y * (1 - t)):02x}" for x, y in zip(ca, cb))
    sel = selection or editor_bg
    if len(sel) == 9:
        sel = _mix(sel[:7], int(sel[7:9], 16) / 255, editor_bg[:7])
    return _mix(fg[:7], 0.34, sel[:7])


def build_style(base, bordered):
    pal = PALETTES[base["palette"]]
    editor_bg = base["editor"]
    shell_bg = base["shell_bordered"] if bordered else editor_bg
    elevated = base["elevated"]
    border = base["border"] if bordered else TRANSPARENT
    border_variant = base["border_variant"] if bordered else TRANSPARENT

    hover = blend(pal["white"], 0.06, shell_bg)
    selected = blend(pal["white"], 0.11, shell_bg)

    g_add = blend(GIT["gutter_added"], GIT_DIM, editor_bg)
    g_mod = blend(GIT["gutter_modified"], GIT_DIM, editor_bg)
    g_del = blend(GIT["gutter_deleted"], GIT_DIM, editor_bg)
    g_con = blend(GIT["conflict"], GIT_DIM, editor_bg)

    return {
        "background.appearance": "opaque",
        "background": shell_bg,
        "border": border,
        "border.variant": border_variant,
        "border.focused": TRANSPARENT,
        "border.selected": TRANSPARENT,
        "border.transparent": TRANSPARENT,
        "border.disabled": border,
        "elevated_surface.background": elevated,
        "surface.background": shell_bg,
        "element.background": elevated,
        "element.hover": hover,
        "element.active": selected,
        "element.selected": selected,
        "element.disabled": elevated,
        "drop_target.background": pal["mint"] + "2b",
        "ghost_element.background": TRANSPARENT,
        "ghost_element.hover": hover,
        "ghost_element.active": selected,
        "ghost_element.selected": selected,
        "ghost_element.disabled": TRANSPARENT,
        "text": pal["ui_text"],
        "text.muted": pal["ui_muted"],
        "text.placeholder": pal["ui_muted"],
        "text.disabled": pal["ui_disabled"],
        "text.accent": pal["mint"],
        "icon": pal["ui_text"],
        "icon.muted": pal["ui_muted"],
        "icon.disabled": pal["ui_disabled"],
        "icon.placeholder": pal["ui_muted"],
        "icon.accent": pal["mint"],
        "status_bar.background": shell_bg,
        "title_bar.background": shell_bg,
        "title_bar.inactive_background": shell_bg,
        "toolbar.background": editor_bg,
        "tab_bar.background": shell_bg,
        "tab.inactive_background": shell_bg,
        "tab.active_background": editor_bg if bordered else elevated,
        "search.match_background": "#5de4c726",
        "search.active_match_background": "#5de4c74d",
        "panel.background": shell_bg,
        "panel.focused_border": TRANSPARENT,
        "panel.indent_guide": base["indent"],
        "panel.indent_guide_active": base["indent_active"],
        "panel.indent_guide_hover": base["indent_active"],
        "pane.focused_border": TRANSPARENT,
        "pane_group.border": border,
        "scrollbar.thumb.background": "#767c9d38",
        "scrollbar.thumb.hover_background": "#767c9d5c",
        "scrollbar.thumb.active_background": "#767c9d80",
        "scrollbar.thumb.border": TRANSPARENT,
        "scrollbar.track.background": TRANSPARENT,
        "scrollbar.track.border": TRANSPARENT,
        "minimap.thumb.background": "#767c9d30",
        "minimap.thumb.hover_background": "#767c9d50",
        "minimap.thumb.active_background": "#767c9d75",
        "minimap.thumb.border": TRANSPARENT,
        "editor.foreground": pal["blue_gray"],
        "editor.background": editor_bg,
        "editor.gutter.background": editor_bg,
        "editor.subheader.background": subheader_bg(editor_bg, pal["white"]),
        "editor.active_line.background": base["line"],
        "editor.highlighted_line.background": base["line"],
        "editor.line_number": pal["line_number"],
        "editor.active_line_number": pal["white"],
        "editor.hover_line_number": pal["white"],
        "editor.invisible": visible_invisible(pal["white"], base["selection"], editor_bg),
        "editor.wrap_guide": base["wrap"],
        "editor.active_wrap_guide": base["wrap_active"],
        "editor.indent_guide": base["indent"],
        "editor.indent_guide_active": base["indent_active"],
        "editor.document_highlight.read_background": "#717cb428",
        "editor.document_highlight.write_background": "#717cb43d",
        "editor.document_highlight.bracket_background": "#5de4c722",
        "link_text.hover": pal["cyan"],
        "terminal.background": editor_bg,
        "terminal.foreground": pal["white"],
        "terminal.ansi.background": editor_bg,
        "terminal.bright_foreground": "#e4f0fb",
        "terminal.dim_foreground": pal["comment"],
        "terminal.ansi.black": "#1b1e28",
        "terminal.ansi.bright_black": "#767c9d",
        "terminal.ansi.red": pal["pink"],
        "terminal.ansi.bright_red": "#e37cb0",
        "terminal.ansi.green": pal["mint"],
        "terminal.ansi.bright_green": "#7ef0d8",
        "terminal.ansi.yellow": pal["yellow"],
        "terminal.ansi.bright_yellow": "#fffac2",
        "terminal.ansi.blue": pal["cyan"],
        "terminal.ansi.bright_blue": pal["light_blue"],
        "terminal.ansi.magenta": "#fcc5e9",
        "terminal.ansi.bright_magenta": "#ffd9f2",
        "terminal.ansi.cyan": pal["cyan"],
        "terminal.ansi.bright_cyan": pal["light_blue"],
        "terminal.ansi.white": pal["white"],
        "terminal.ansi.bright_white": "#e4f0fb",
        **{
            f"{name}{suffix}": c + (a or "")
            for name, c in {
                "error": pal["pink"],
                "warning": pal["yellow"],
                "info": pal["cyan"],
                "hint": pal["comment"],
                "success": GIT["added"],
                "created": GIT["added"],
                "modified": GIT["modified"],
                "deleted": GIT["deleted"],
                "renamed": GIT["added"],
                "conflict": GIT["conflict"],
                "ignored": GIT["ignored"],
                "hidden": pal["ui_disabled"],
                "unreachable": pal["comment"],
                "predictive": pal["comment"],
            }.items()
            for suffix, a in (("", None), (".background", "2e"), (".border", "66"))
        },
        "hint.background": elevated,
        "version_control.added": g_add,
        "version_control.modified": g_mod,
        "version_control.deleted": g_del,
        "version_control.renamed": g_mod,
        "version_control.conflict": g_con,
        "version_control.ignored": GIT["ignored"],
        "version_control.word_added": g_add + "5c",
        "version_control.word_deleted": g_del + "5c",
        "players": [
            {"cursor": "#ffffff", "background": pal["mint"], "selection": base["selection"]},
            {"cursor": pal["cyan"], "background": pal["cyan"], "selection": pal["cyan"] + "3d"},
            {"cursor": pal["light_blue"], "background": pal["light_blue"], "selection": pal["light_blue"] + "3d"},
            {"cursor": pal["yellow"], "background": pal["yellow"], "selection": pal["yellow"] + "3d"},
            {"cursor": pal["pink"], "background": pal["pink"], "selection": pal["pink"] + "3d"},
        ],
        "accents": [pal["mint"], pal["cyan"], pal["light_blue"], pal["yellow"], pal["pink"], pal["steel"]],
        "syntax": build_syntax(editor_bg, pal),
    }


def main():
    OUT.mkdir(exist_ok=True)
    themes = []
    for key in ("default", "storm"):
        base = BASES[key]
        for bordered in (False, True):
            name = f"{base['label']} Bordered" if bordered else base["label"]
            themes.append({
                "name": name,
                "appearance": "dark",
                "style": build_style(base, bordered),
            })

    family = {
        "$schema": SCHEMA,
        "name": "Poimandres",
        "author": AUTHOR,
        "themes": themes,
    }
    target = OUT / "poimandres.json"
    target.write_text(json.dumps(family, indent=2, ensure_ascii=False) + "\n")
    for t in themes:
        print(f"themes/poimandres.json: {t['name']}")


if __name__ == "__main__":
    main()
