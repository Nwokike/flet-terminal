"""Value types: the theme, the text style and every enum xterm.dart takes."""

import pytest

from flet_terminal import (
    DEFAULT_THEME,
    WHITE_ON_BLACK,
    CellOffset,
    PointerInput,
    Selection,
    SelectionMode,
    TerminalCursorType,
    TerminalMouseButton,
    TerminalMouseButtonState,
    TerminalStyle,
    TerminalTargetPlatform,
    TerminalTheme,
    TerminalThemes,
)

THEME_COLORS = (
    "cursor",
    "selection",
    "foreground",
    "background",
    "black",
    "red",
    "green",
    "yellow",
    "blue",
    "magenta",
    "cyan",
    "white",
    "bright_black",
    "bright_red",
    "bright_green",
    "bright_yellow",
    "bright_blue",
    "bright_magenta",
    "bright_cyan",
    "bright_white",
    "search_hit_background",
    "search_hit_background_current",
    "search_hit_foreground",
)


def test_theme_needs_every_color():
    with pytest.raises(TypeError):
        TerminalTheme()


def test_theme_has_exactly_xterm_darts_colors():
    assert set(TerminalTheme.__dataclass_fields__) == set(THEME_COLORS)


def test_default_theme_matches_xterm_dart():
    t = TerminalThemes.DEFAULT_THEME
    assert t.cursor == "#AAAEAFAD"
    assert t.selection == "#AAAEAFAD"
    assert t.foreground == "#FFCCCCCC"
    assert t.background == "#FF1E1E1E"
    assert t.red == "#FFCD3131"
    assert t.green == "#FF0DBC79"
    assert t.blue == "#FF2472C8"
    assert t.bright_white == "#FFFFFFFF"
    assert t.search_hit_background == "#FFFFFF2B"


def test_white_on_black_differs_from_default_only_where_upstream_does():
    a, b = TerminalThemes.DEFAULT_THEME, TerminalThemes.WHITE_ON_BLACK
    differing = {name for name in THEME_COLORS if getattr(a, name) != getattr(b, name)}
    assert differing == {"cursor", "selection", "foreground", "background"}
    assert b.cursor == "#FFAEAFAD"
    assert b.foreground == "#FFFFFFFF"
    assert b.background == "#FF000000"


def test_module_level_presets_are_the_class_ones():
    assert DEFAULT_THEME is TerminalThemes.DEFAULT_THEME
    assert WHITE_ON_BLACK is TerminalThemes.WHITE_ON_BLACK


def test_style_defaults_match_xterm_dart():
    s = TerminalStyle()
    assert s.font_size == 13.0
    assert s.height == 1.2
    assert s.font_family == "monospace"
    assert s.font_family_fallback[:4] == [
        "Menlo",
        "Monaco",
        "Consolas",
        "Liberation Mono",
    ]
    assert len(s.font_family_fallback) == 14
    assert s.font_family_fallback[-2:] == ["monospace", "sans-serif"]


def test_style_fallback_is_per_instance():
    assert (
        TerminalStyle().font_family_fallback is not TerminalStyle().font_family_fallback
    )


def test_enum_values_are_the_dart_member_names():
    assert [m.value for m in TerminalCursorType] == [
        "block",
        "underline",
        "verticalBar",
    ]
    assert [m.value for m in SelectionMode] == ["line", "block"]
    assert [m.value for m in PointerInput] == ["tap", "scroll", "drag", "move"]
    assert [m.value for m in TerminalMouseButton] == [
        "left",
        "middle",
        "right",
        "wheelUp",
        "wheelDown",
        "wheelLeft",
        "wheelRight",
    ]
    assert [m.value for m in TerminalMouseButtonState] == ["up", "down"]
    assert [m.value for m in TerminalTargetPlatform] == [
        "unknown",
        "android",
        "ios",
        "fuchsia",
        "linux",
        "macos",
        "windows",
        "web",
    ]


def test_cell_offset_and_selection():
    assert (CellOffset(3, 7).x, CellOffset(3, 7).y) == (3, 7)
    selection = Selection(
        begin=CellOffset(0, 0), end=CellOffset(2, 2), mode=SelectionMode.LINE
    )
    assert selection.end.x == 2
