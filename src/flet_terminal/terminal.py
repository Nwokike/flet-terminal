"""``Terminal``: xterm.dart's ``Terminal``, ``TerminalView`` and ``TerminalController``
as one Flet control."""

from dataclasses import dataclass, field
from typing import Annotated, Optional

import flet as ft
from flet.controls.base_control import control

from .keys import TerminalKey
from .types import (
    DEFAULT_THEME,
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
)

__all__ = ["PrivateOscEvent", "ResizeEvent", "TapEvent", "Terminal"]


@dataclass
class ResizeEvent(ft.Event[ft.EventControlType]):
    """Event data for when the terminal's dimensions change."""

    width: int = 0
    """The new number of columns."""

    height: int = 0
    """The new number of rows."""

    pixel_width: int = 0
    """The new width in pixels."""

    pixel_height: int = 0
    """The new height in pixels."""


@dataclass
class PrivateOscEvent(ft.Event[ft.EventControlType]):
    """Event data for an unrecognized OSC escape sequence."""

    code: str = ""
    """The sequence's code."""

    args: list[str] = field(default_factory=list)
    """The sequence's arguments."""


@dataclass
class TapEvent(ft.Event[ft.EventControlType]):
    """Event data for a tap on the terminal."""

    x: int = 0
    """The column of the tapped cell."""

    y: int = 0
    """The line of the tapped cell."""

    local_x: float = 0.0
    local_y: float = 0.0
    """The tap position inside the terminal."""

    global_x: float = 0.0
    global_y: float = 0.0
    """The tap position in the window."""

    kind: str = ""
    """The pointer type, such as ``"touch"`` or ``"mouse"``."""


def _cell(value: CellOffset) -> dict:
    return {"x": value.x, "y": value.y}


def _rect(result) -> Optional[ft.Rect]:
    if not result:
        return None
    return ft.Rect(result["left"], result["top"], result["right"], result["bottom"])


@control("Terminal")
class Terminal(ft.LayoutControl):
    """A terminal emulator widget.

    It renders what the program prints and turns user input into what the
    program understands. The program itself is the app's: write its output
    with :meth:`write` and send :attr:`on_output` to it.

    Example:
        ```python
        term = Terminal()
        term.on_output = lambda e: pty.write(e.data)
        page.add(term)
        pty.on_data(lambda data: asyncio.create_task(term.write(data)))
        ```
    """

    # ── Terminal ─────────────────────────────────────────────────────────────

    max_lines: int = 1000
    """The number of lines the scrollback buffer can hold. Lines beyond it are
    dropped from the top. Changing it replaces the terminal and its buffer."""

    platform: TerminalTargetPlatform = TerminalTargetPlatform.UNKNOWN
    """The platform xterm.dart applies platform-specific behavior for. Changing
    it replaces the terminal and its buffer."""

    reflow_enabled: bool = True
    """Whether lines are reflowed when the width changes, instead of truncated.
    Changing it replaces the terminal and its buffer."""

    word_separators: set[int] | None = None
    """Code points that end a word when selecting. `None` uses xterm.dart's
    defaults. Changing it replaces the terminal and its buffer."""

    # ── TerminalView ─────────────────────────────────────────────────────────

    theme: TerminalTheme = field(default_factory=lambda: DEFAULT_THEME)
    """The colors of the terminal."""

    text_style: TerminalStyle = field(default_factory=TerminalStyle)
    """How the text is painted."""

    text_scaler: Optional[ft.Number] = None
    """A fixed text scale. `None` follows the system's text size setting."""

    padding: Optional[ft.PaddingValue] = None
    """Space around the scrollable terminal."""

    auto_resize: bool = True
    """Whether the terminal is resized to the widget's size."""

    background_opacity: ft.Number = 1
    """Opacity of the theme's background color. `0` makes it transparent."""

    autofocus: bool = False
    """Whether the terminal takes focus when no other control has it."""

    mouse_cursor: ft.MouseCursor = ft.MouseCursor.TEXT
    """The mouse pointer over the terminal."""

    keyboard_type: ft.KeyboardType = ft.KeyboardType.EMAIL
    """The on-screen keyboard layout."""

    keyboard_appearance: ft.Brightness = ft.Brightness.DARK
    """The on-screen keyboard's appearance. iOS only."""

    cursor_type: TerminalCursorType = TerminalCursorType.BLOCK
    """The cursor's shape."""

    always_show_cursor: bool = False
    """Whether the cursor is shown even when the program hides it."""

    delete_detection: bool = False
    """Whether a deleted character in the text field is read as a backspace key
    press. Needed on on-screen keyboards that send no key events."""

    read_only: bool = False
    """Whether the user's input is ignored."""

    hardware_keyboard_only: bool = False
    """Whether only a hardware keyboard is listened to. The on-screen keyboard
    is then never shown."""

    simulate_scroll: bool = True
    """Whether scrolling in the alternate screen sends up and down arrow keys
    to a program that did not ask for mouse events."""

    # ── TerminalController ───────────────────────────────────────────────────

    selection_mode: SelectionMode = SelectionMode.LINE
    """How a selection grows between its two ends."""

    pointer_inputs: set[PointerInput] = field(
        default_factory=lambda: {PointerInput.TAP}
    )
    """The pointer event types sent to the program as mouse input."""

    suspend_pointer_input: bool = False
    """Whether pointer events are withheld from the program, whatever
    :attr:`pointer_inputs` says."""

    # The one addition to xterm.dart: sticky modifiers for on-screen keyboards.
    ctrl_active: Annotated[bool, ft.ClientPolicy.WRITABLE] = False
    """Whether the next key press is sent with Ctrl. The widget resets it after
    that key."""

    alt_active: Annotated[bool, ft.ClientPolicy.WRITABLE] = False
    """Whether the next key press is sent with Alt. The widget resets it after
    that key."""

    on_output: Optional[ft.ControlEventHandler["Terminal"]] = None
    """Called when the terminal emits data for the program: user input, or a
    reply the program asked for. :attr:`~flet.Event.data` is the string to
    send."""

    on_bell: Optional[ft.ControlEventHandler["Terminal"]] = None
    """Called when the program rings the bell."""

    on_title_change: Optional[ft.ControlEventHandler["Terminal"]] = None
    """Called when the program sets the window title. :attr:`~flet.Event.data`
    is the title."""

    on_icon_change: Optional[ft.ControlEventHandler["Terminal"]] = None
    """Called when the program sets the window icon. :attr:`~flet.Event.data`
    is the icon's name."""

    on_resize: Optional[ft.EventHandler[ResizeEvent["Terminal"]]] = None
    """Called when the terminal's dimensions change."""

    on_private_osc: Optional[ft.EventHandler[PrivateOscEvent["Terminal"]]] = None
    """Called for an OSC escape sequence xterm.dart does not know."""

    on_tap_up: Optional[ft.EventHandler[TapEvent["Terminal"]]] = None
    """Called when the user taps the terminal."""

    on_secondary_tap_down: Optional[ft.EventHandler[TapEvent["Terminal"]]] = None
    """Called when a secondary button press starts on the terminal."""

    on_secondary_tap_up: Optional[ft.EventHandler[TapEvent["Terminal"]]] = None
    """Called when a secondary button press ends on the terminal."""

    on_modifier_reset: Optional[ft.ControlEventHandler["Terminal"]] = None
    """Called after a sticky :attr:`ctrl_active` or :attr:`alt_active` was
    applied to a key and both were reset."""

    # ── Terminal ─────────────────────────────────────────────────────────────

    async def write(self, data: str) -> None:
        """Feed the program's output to the terminal."""
        await self._invoke_method("write", {"data": data})

    async def key_input(
        self,
        key: TerminalKey,
        shift: bool = False,
        alt: bool = False,
        ctrl: bool = False,
    ) -> bool:
        """Send a key press to the program.

        Args:
            key: The key.
            shift: Whether Shift is held.
            alt: Whether Alt is held.
            ctrl: Whether Ctrl is held.

        Returns:
            `True` when the program was sent something for the key.
        """
        return bool(
            await self._invoke_method(
                "key_input",
                {"key": key.value, "shift": shift, "alt": alt, "ctrl": ctrl},
            )
        )

    async def char_input(
        self, char_code: int, alt: bool = False, ctrl: bool = False
    ) -> bool:
        """Send a character to the program as a key press with a modifier.

        With Ctrl, ``a`` to ``z`` and ``[`` to ``_`` become control characters.
        With Alt, ``a`` to ``z`` are prefixed with Escape.

        Args:
            char_code: The character's code point.
            alt: Whether Alt is held.
            ctrl: Whether Ctrl is held.

        Returns:
            `True` when the program was sent something for the character.
        """
        return bool(
            await self._invoke_method(
                "char_input", {"char_code": char_code, "alt": alt, "ctrl": ctrl}
            )
        )

    async def text_input(self, text: str) -> None:
        """Send text to the program as typed input."""
        await self._invoke_method("text_input", {"text": text})

    async def paste(self, text: str) -> None:
        """Send text to the program as a paste: wrapped in the bracketed paste
        sequences when the program asked for them."""
        await self._invoke_method("paste", {"text": text})

    async def mouse_input(
        self,
        button: TerminalMouseButton,
        button_state: TerminalMouseButtonState,
        x: int,
        y: int,
    ) -> bool:
        """Send a mouse event to the program.

        Args:
            button: The button, or wheel direction.
            button_state: Whether it was pressed or released.
            x: The column of the cell.
            y: The line of the cell.

        Returns:
            `True` when the program was sent something for the event.
        """
        return bool(
            await self._invoke_method(
                "mouse_input",
                {
                    "button": button.value,
                    "button_state": button_state.value,
                    "x": x,
                    "y": y,
                },
            )
        )

    async def resize(
        self,
        width: int,
        height: int,
        pixel_width: Optional[int] = None,
        pixel_height: Optional[int] = None,
    ) -> None:
        """Resize the terminal.

        Args:
            width: The new number of columns, at least 1.
            height: The new number of rows, at least 1.
            pixel_width: The new width in pixels.
            pixel_height: The new height in pixels.
        """
        await self._invoke_method(
            "resize",
            {
                "width": width,
                "height": height,
                "pixel_width": pixel_width,
                "pixel_height": pixel_height,
            },
        )

    # ── TerminalController ───────────────────────────────────────────────────

    async def set_selection(
        self,
        begin: CellOffset,
        extent: CellOffset,
        mode: Optional[SelectionMode] = None,
    ) -> None:
        """Select from ``begin`` to ``extent``.

        Args:
            begin: Where the selection starts.
            extent: Where the selection ends.
            mode: A selection mode to switch to. `None` keeps the current one.
        """
        await self._invoke_method(
            "set_selection",
            {
                "begin": _cell(begin),
                "extent": _cell(extent),
                "mode": mode.value if mode is not None else None,
            },
        )

    async def clear_selection(self) -> None:
        """Clear the selection."""
        await self._invoke_method("clear_selection")

    async def set_selection_mode(self, mode: SelectionMode) -> None:
        """Switch the selection mode.

        Args:
            mode: How a selection grows between its two ends.
        """
        await self._invoke_method("set_selection_mode", {"mode": mode.value})

    async def set_pointer_inputs(self, inputs: set[PointerInput]) -> None:
        """Set the pointer event types sent to the program as mouse input.

        Args:
            inputs: The pointer event types.
        """
        await self._invoke_method(
            "set_pointer_inputs", {"inputs": sorted(item.value for item in inputs)}
        )

    async def set_suspend_pointer_input(self, suspend: bool) -> None:
        """Withhold pointer events from the program, or send them again.

        Args:
            suspend: `True` to withhold them.
        """
        await self._invoke_method("set_suspend_pointer_input", {"suspend": suspend})

    async def highlight(
        self, p1: CellOffset, p2: CellOffset, color: ft.ColorValue
    ) -> int:
        """Highlight the lines from ``p1`` to ``p2``.

        Args:
            p1: Where the highlight starts.
            p2: Where the highlight ends.
            color: The highlight's color.

        Returns:
            The highlight's id, for :meth:`remove_highlight`.
        """
        return int(
            await self._invoke_method(
                "highlight", {"p1": _cell(p1), "p2": _cell(p2), "color": color}
            )
        )

    async def remove_highlight(self, highlight_id: int) -> None:
        """Remove a highlight placed with :meth:`highlight`.

        Args:
            highlight_id: The id :meth:`highlight` returned.
        """
        await self._invoke_method("remove_highlight", {"id": highlight_id})

    async def get_selection(self) -> Optional[Selection]:
        """Get the selection.

        Returns:
            The selection, or `None` when nothing is selected.
        """
        result = await self._invoke_method("get_selection")
        if not result:
            return None
        return Selection(
            begin=CellOffset(*result["begin"]),
            end=CellOffset(*result["end"]),
            mode=SelectionMode(result["mode"]),
        )

    async def get_selection_text(self) -> Optional[str]:
        """Get the selected text.

        Returns:
            The text, or `None` when nothing is selected.
        """
        result = await self._invoke_method("get_selection_text")
        return None if result is None else str(result)

    # ── Buffer ───────────────────────────────────────────────────────────────

    async def get_text(
        self,
        begin: Optional[CellOffset] = None,
        end: Optional[CellOffset] = None,
        mode: SelectionMode = SelectionMode.LINE,
    ) -> str:
        """Get the buffer's text.

        Args:
            begin: Where the text starts. `None` reads the whole buffer.
            end: Where the text ends. `None` reads the whole buffer.
            mode: How the range grows between the two ends.

        Returns:
            The text.
        """
        return str(
            await self._invoke_method(
                "get_text",
                {
                    "begin": _cell(begin) if begin is not None else None,
                    "end": _cell(end) if end is not None else None,
                    "mode": mode.value,
                },
            )
        )

    async def clear_scrollback(self) -> None:
        """Clear the scrollback buffer."""
        await self._invoke_method("clear_scrollback")

    async def clear(self) -> None:
        """Clear the scrollback buffer and the screen."""
        await self._invoke_method("clear")

    # ── TerminalView ─────────────────────────────────────────────────────────

    async def request_keyboard(self) -> None:
        """Show the on-screen keyboard."""
        await self._invoke_method("request_keyboard")

    async def close_keyboard(self) -> None:
        """Hide the on-screen keyboard."""
        await self._invoke_method("close_keyboard")

    async def focus(self) -> None:
        """Give the terminal the keyboard focus."""
        await self._invoke_method("focus")

    async def blur(self) -> None:
        """Take the keyboard focus from the terminal."""
        await self._invoke_method("blur")

    async def get_cursor_rect(self) -> Optional[ft.Rect]:
        """Get the cursor's position and size inside the terminal."""
        return _rect(await self._invoke_method("get_cursor_rect"))

    async def get_global_cursor_rect(self) -> Optional[ft.Rect]:
        """Get the cursor's position and size in the window."""
        return _rect(await self._invoke_method("get_global_cursor_rect"))

    async def has_input_connection(self) -> bool:
        """Whether the terminal's text field is connected to the on-screen
        keyboard."""
        return bool(await self._invoke_method("has_input_connection"))
