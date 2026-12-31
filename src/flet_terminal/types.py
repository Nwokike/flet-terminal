"""Value types of the terminal: theme, text style, and the enums xterm.dart takes."""

from dataclasses import dataclass, field
from enum import Enum

import flet as ft

__all__ = [
    "DEFAULT_THEME",
    "WHITE_ON_BLACK",
    "CellOffset",
    "PointerInput",
    "Selection",
    "SelectionMode",
    "TerminalCursorType",
    "TerminalMouseButton",
    "TerminalMouseButtonState",
    "TerminalStyle",
    "TerminalTargetPlatform",
    "TerminalTheme",
    "TerminalThemes",
]


class TerminalCursorType(Enum):
    """Shape of the terminal cursor."""

    BLOCK = "block"
    UNDERLINE = "underline"
    VERTICAL_BAR = "verticalBar"


class SelectionMode(Enum):
    """How a selection grows between its two ends."""

    LINE = "line"
    """Covers whole lines between the ends."""

    BLOCK = "block"
    """Covers only the columns between the ends."""


class PointerInput(Enum):
    """A pointer event type that can be sent to the program as mouse input."""

    TAP = "tap"
    """Taps and button presses and releases."""

    SCROLL = "scroll"
    """Scroll and mouse wheel events."""

    DRAG = "drag"
    """A pointer held down and moved across the terminal."""

    MOVE = "move"
    """A pointer moved across the terminal while held up."""


class TerminalTargetPlatform(Enum):
    """Platform xterm.dart applies platform-specific behavior for."""

    UNKNOWN = "unknown"
    ANDROID = "android"
    IOS = "ios"
    FUCHSIA = "fuchsia"
    LINUX = "linux"
    MACOS = "macos"
    WINDOWS = "windows"
    WEB = "web"


class TerminalMouseButton(Enum):
    """A mouse button, or wheel direction, of a mouse event."""

    LEFT = "left"
    MIDDLE = "middle"
    RIGHT = "right"
    WHEEL_UP = "wheelUp"
    WHEEL_DOWN = "wheelDown"
    WHEEL_LEFT = "wheelLeft"
    WHEEL_RIGHT = "wheelRight"


class TerminalMouseButtonState(Enum):
    """Whether a mouse button was pressed or released."""

    UP = "up"
    DOWN = "down"


@ft.value
class TerminalTheme:
    """The colors of the terminal."""

    cursor: ft.ColorValue
    """The cursor."""

    selection: ft.ColorValue
    """The selection highlight."""

    foreground: ft.ColorValue
    """The default text color."""

    background: ft.ColorValue
    """The terminal background."""

    black: ft.ColorValue
    red: ft.ColorValue
    green: ft.ColorValue
    yellow: ft.ColorValue
    blue: ft.ColorValue
    magenta: ft.ColorValue
    cyan: ft.ColorValue
    white: ft.ColorValue
    """The 8 normal ANSI colors."""

    bright_black: ft.ColorValue
    bright_red: ft.ColorValue
    bright_green: ft.ColorValue
    bright_yellow: ft.ColorValue
    bright_blue: ft.ColorValue
    bright_magenta: ft.ColorValue
    bright_cyan: ft.ColorValue
    bright_white: ft.ColorValue
    """The 8 bright ANSI colors."""

    search_hit_background: ft.ColorValue
    search_hit_background_current: ft.ColorValue
    search_hit_foreground: ft.ColorValue
    """The colors of a search hit. xterm.dart 4.0.0 defines them but paints
    nothing with them: a highlight uses the color it was given."""


class TerminalThemes:
    """The two themes xterm.dart ships."""

    DEFAULT_THEME = TerminalTheme(
        cursor="#AAAEAFAD",
        selection="#AAAEAFAD",
        foreground="#FFCCCCCC",
        background="#FF1E1E1E",
        black="#FF000000",
        red="#FFCD3131",
        green="#FF0DBC79",
        yellow="#FFE5E510",
        blue="#FF2472C8",
        magenta="#FFBC3FBC",
        cyan="#FF11A8CD",
        white="#FFE5E5E5",
        bright_black="#FF666666",
        bright_red="#FFF14C4C",
        bright_green="#FF23D18B",
        bright_yellow="#FFF5F543",
        bright_blue="#FF3B8EEA",
        bright_magenta="#FFD670D6",
        bright_cyan="#FF29B8DB",
        bright_white="#FFFFFFFF",
        search_hit_background="#FFFFFF2B",
        search_hit_background_current="#FF31FF26",
        search_hit_foreground="#FF000000",
    )
    WHITE_ON_BLACK = TerminalTheme(
        cursor="#FFAEAFAD",
        selection="#FFAEAFAD",
        foreground="#FFFFFFFF",
        background="#FF000000",
        black="#FF000000",
        red="#FFCD3131",
        green="#FF0DBC79",
        yellow="#FFE5E510",
        blue="#FF2472C8",
        magenta="#FFBC3FBC",
        cyan="#FF11A8CD",
        white="#FFE5E5E5",
        bright_black="#FF666666",
        bright_red="#FFF14C4C",
        bright_green="#FF23D18B",
        bright_yellow="#FFF5F543",
        bright_blue="#FF3B8EEA",
        bright_magenta="#FFD670D6",
        bright_cyan="#FF29B8DB",
        bright_white="#FFFFFFFF",
        search_hit_background="#FFFFFF2B",
        search_hit_background_current="#FF31FF26",
        search_hit_foreground="#FF000000",
    )


DEFAULT_THEME = TerminalThemes.DEFAULT_THEME
WHITE_ON_BLACK = TerminalThemes.WHITE_ON_BLACK


@ft.value
class TerminalStyle:
    """How the terminal's text is painted."""

    font_size: ft.Number = 13.0
    """The font size."""

    height: ft.Number = 1.2
    """The line height, as a multiple of the font size."""

    font_family: str = "monospace"
    """The font family."""

    font_family_fallback: list[str] = field(
        default_factory=lambda: [
            "Menlo",
            "Monaco",
            "Consolas",
            "Liberation Mono",
            "Courier New",
            "Noto Sans Mono CJK SC",
            "Noto Sans Mono CJK TC",
            "Noto Sans Mono CJK KR",
            "Noto Sans Mono CJK JP",
            "Noto Sans Mono CJK HK",
            "Noto Color Emoji",
            "Noto Sans Symbols",
            "monospace",
            "sans-serif",
        ]
    )
    """Families tried, in order, for a glyph the font family lacks."""


@ft.value
class CellOffset:
    """A cell of the terminal: column ``x`` and line ``y``."""

    x: int
    y: int


@dataclass
class Selection:
    """The selected range: its two ends and the mode it was made in."""

    begin: CellOffset
    end: CellOffset
    mode: SelectionMode
