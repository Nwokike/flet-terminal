"""flet-terminal: xterm.dart as a Flet control."""

from flet_terminal.keys import TerminalKey
from flet_terminal.terminal import PrivateOscEvent, ResizeEvent, TapEvent, Terminal
from flet_terminal.types import (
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

__version__ = "0.5.0"

__all__ = [
    "DEFAULT_THEME",
    "WHITE_ON_BLACK",
    "CellOffset",
    "PointerInput",
    "PrivateOscEvent",
    "ResizeEvent",
    "Selection",
    "SelectionMode",
    "TapEvent",
    "Terminal",
    "TerminalCursorType",
    "TerminalKey",
    "TerminalMouseButton",
    "TerminalMouseButtonState",
    "TerminalStyle",
    "TerminalTargetPlatform",
    "TerminalTheme",
    "TerminalThemes",
]
