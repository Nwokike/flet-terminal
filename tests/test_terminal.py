"""Terminal control: wire identity, the default of every option, and what each method sends."""

import asyncio

import flet as ft
import pytest

from flet_terminal import (
    CellOffset,
    PointerInput,
    Selection,
    SelectionMode,
    Terminal,
    TerminalCursorType,
    TerminalKey,
    TerminalMouseButton,
    TerminalMouseButtonState,
    TerminalStyle,
    TerminalTargetPlatform,
    TerminalThemes,
)


class Recorder:
    """Stands in for ``_invoke_method``: records every call and answers from ``results``."""

    def __init__(self):
        self.calls: list[tuple[str, dict | None]] = []
        self.results: dict[str, object] = {}

    async def __call__(self, name, arguments=None, timeout=None):
        self.calls.append((name, arguments))
        return self.results.get(name)


@pytest.fixture
def wired():
    term = Terminal()
    recorder = Recorder()
    term._invoke_method = recorder
    return term, recorder


def run(coro):
    return asyncio.run(coro)


# ── identity and options ────────────────────────────────────────────────────


def test_control_type_and_base():
    assert Terminal()._c == "Terminal"
    assert isinstance(Terminal(), ft.LayoutControl)


def test_terminal_options_default_to_xterm_dart():
    t = Terminal()
    assert t.max_lines == 1000
    assert t.platform is TerminalTargetPlatform.UNKNOWN
    assert t.reflow_enabled is True
    assert t.word_separators is None


def test_view_options_default_to_xterm_dart():
    t = Terminal()
    assert t.theme == TerminalThemes.DEFAULT_THEME
    assert t.text_style == TerminalStyle()
    assert t.text_scaler is None
    assert t.padding is None
    assert t.auto_resize is True
    assert t.background_opacity == 1
    assert t.autofocus is False
    assert t.mouse_cursor is ft.MouseCursor.TEXT
    assert t.keyboard_type is ft.KeyboardType.EMAIL
    assert t.keyboard_appearance is ft.Brightness.DARK
    assert t.cursor_type is TerminalCursorType.BLOCK
    assert t.always_show_cursor is False
    assert t.delete_detection is False
    assert t.read_only is False
    assert t.hardware_keyboard_only is False
    assert t.simulate_scroll is True


def test_controller_options_default_to_xterm_dart():
    t = Terminal()
    assert t.selection_mode is SelectionMode.LINE
    assert t.pointer_inputs == {PointerInput.TAP}
    assert t.suspend_pointer_input is False


def test_each_control_gets_its_own_pointer_input_set():
    assert Terminal().pointer_inputs is not Terminal().pointer_inputs


def test_sticky_modifiers_are_the_only_client_writable_fields():
    """The widget resets ctrl_active/alt_active after one key; nothing else may be set from Dart."""
    assert set(Terminal()._client_writable) == {"ctrl_active", "alt_active"}
    assert Terminal().ctrl_active is False
    assert Terminal().alt_active is False


def test_events_default_to_none():
    t = Terminal()
    assert t.on_output is None
    assert t.on_bell is None
    assert t.on_title_change is None
    assert t.on_icon_change is None
    assert t.on_resize is None
    assert t.on_private_osc is None
    assert t.on_tap_up is None
    assert t.on_secondary_tap_down is None
    assert t.on_secondary_tap_up is None
    assert t.on_modifier_reset is None


# ── Terminal ────────────────────────────────────────────────────────────────


def test_write_sends_the_data(wired):
    t, rec = wired
    run(t.write("hello\r\n"))
    assert rec.calls == [("write", {"data": "hello\r\n"})]


def test_key_input_sends_the_key_and_its_modifiers(wired):
    t, rec = wired
    rec.results["key_input"] = True
    assert run(t.key_input(TerminalKey.KEY_C, ctrl=True)) is True
    assert rec.calls == [
        ("key_input", {"key": "keyC", "shift": False, "alt": False, "ctrl": True})
    ]


def test_key_input_reports_an_unhandled_key_as_false(wired):
    t, _ = wired
    assert run(t.key_input(TerminalKey.F1)) is False


def test_char_input_sends_the_code_point_and_its_modifiers(wired):
    t, rec = wired
    rec.results["char_input"] = True
    assert run(t.char_input(ord("a"), ctrl=True)) is True
    assert rec.calls == [("char_input", {"char_code": 97, "alt": False, "ctrl": True})]


def test_text_input_and_paste_send_the_text(wired):
    t, rec = wired
    run(t.text_input("ls"))
    run(t.paste("echo hi"))
    assert rec.calls == [
        ("text_input", {"text": "ls"}),
        ("paste", {"text": "echo hi"}),
    ]


def test_mouse_input_sends_the_button_and_the_cell(wired):
    t, rec = wired
    rec.results["mouse_input"] = True
    assert run(
        t.mouse_input(TerminalMouseButton.WHEEL_UP, TerminalMouseButtonState.DOWN, 3, 7)
    )
    assert rec.calls == [
        (
            "mouse_input",
            {"button": "wheelUp", "button_state": "down", "x": 3, "y": 7},
        )
    ]


def test_resize_sends_the_new_size(wired):
    t, rec = wired
    run(t.resize(100, 30, 800, 600))
    assert rec.calls == [
        (
            "resize",
            {"width": 100, "height": 30, "pixel_width": 800, "pixel_height": 600},
        )
    ]


def test_resize_without_pixels_sends_none(wired):
    t, rec = wired
    run(t.resize(80, 24))
    assert rec.calls == [
        (
            "resize",
            {"width": 80, "height": 24, "pixel_width": None, "pixel_height": None},
        )
    ]


# ── TerminalController ──────────────────────────────────────────────────────


def test_set_selection_sends_both_ends_and_the_mode(wired):
    t, rec = wired
    run(t.set_selection(CellOffset(0, 0), CellOffset(5, 2), SelectionMode.BLOCK))
    assert rec.calls == [
        (
            "set_selection",
            {"begin": {"x": 0, "y": 0}, "extent": {"x": 5, "y": 2}, "mode": "block"},
        )
    ]


def test_set_selection_without_a_mode_keeps_the_current_one(wired):
    t, rec = wired
    run(t.set_selection(CellOffset(0, 0), CellOffset(5, 2)))
    assert rec.calls[0][1]["mode"] is None


def test_selection_setters(wired):
    t, rec = wired
    run(t.clear_selection())
    run(t.set_selection_mode(SelectionMode.BLOCK))
    run(t.set_pointer_inputs({PointerInput.SCROLL, PointerInput.TAP}))
    run(t.set_suspend_pointer_input(True))
    assert rec.calls == [
        ("clear_selection", None),
        ("set_selection_mode", {"mode": "block"}),
        ("set_pointer_inputs", {"inputs": ["scroll", "tap"]}),
        ("set_suspend_pointer_input", {"suspend": True}),
    ]


def test_highlight_returns_the_id_and_remove_sends_it_back(wired):
    t, rec = wired
    rec.results["highlight"] = 7
    assert run(t.highlight(CellOffset(0, 0), CellOffset(4, 1), "#FF0000")) == 7
    assert rec.calls == [
        (
            "highlight",
            {"p1": {"x": 0, "y": 0}, "p2": {"x": 4, "y": 1}, "color": "#FF0000"},
        )
    ]
    run(t.remove_highlight(7))
    assert rec.calls[-1] == ("remove_highlight", {"id": 7})


def test_get_selection_builds_a_selection(wired):
    t, rec = wired
    rec.results["get_selection"] = {"begin": [1, 2], "end": [3, 4], "mode": "block"}
    assert run(t.get_selection()) == Selection(
        begin=CellOffset(1, 2), end=CellOffset(3, 4), mode=SelectionMode.BLOCK
    )


def test_get_selection_is_none_without_a_selection(wired):
    t, _ = wired
    assert run(t.get_selection()) is None


def test_get_selection_text(wired):
    t, rec = wired
    rec.results["get_selection_text"] = "echo hi"
    assert run(t.get_selection_text()) == "echo hi"
    rec.results["get_selection_text"] = None
    assert run(t.get_selection_text()) is None


# ── Buffer ──────────────────────────────────────────────────────────────────


def test_get_text_reads_the_whole_buffer_without_ends(wired):
    t, rec = wired
    rec.results["get_text"] = "$ "
    assert run(t.get_text()) == "$ "
    assert rec.calls == [("get_text", {"begin": None, "end": None, "mode": "line"})]


def test_get_text_sends_both_ends(wired):
    t, rec = wired
    run(t.get_text(CellOffset(0, 0), CellOffset(9, 1), SelectionMode.BLOCK))
    assert rec.calls == [
        (
            "get_text",
            {"begin": {"x": 0, "y": 0}, "end": {"x": 9, "y": 1}, "mode": "block"},
        )
    ]


def test_clear_methods(wired):
    t, rec = wired
    run(t.clear_scrollback())
    run(t.clear())
    assert rec.calls == [("clear_scrollback", None), ("clear", None)]


# ── TerminalView ────────────────────────────────────────────────────────────


def test_keyboard_and_focus_methods(wired):
    t, rec = wired
    run(t.request_keyboard())
    run(t.close_keyboard())
    run(t.focus())
    run(t.blur())
    assert [name for name, _ in rec.calls] == [
        "request_keyboard",
        "close_keyboard",
        "focus",
        "blur",
    ]


def test_has_input_connection(wired):
    t, rec = wired
    assert run(t.has_input_connection()) is False
    rec.results["has_input_connection"] = True
    assert run(t.has_input_connection()) is True


def test_get_cursor_rect_builds_a_rect(wired):
    t, rec = wired
    rec.results["get_cursor_rect"] = {
        "left": 1.0,
        "top": 2.0,
        "right": 3.0,
        "bottom": 4.0,
    }
    assert run(t.get_cursor_rect()) == ft.Rect(1.0, 2.0, 3.0, 4.0)


def test_get_cursor_rect_is_none_before_the_view_exists(wired):
    t, _ = wired
    assert run(t.get_cursor_rect()) is None
    assert run(t.get_global_cursor_rect()) is None
