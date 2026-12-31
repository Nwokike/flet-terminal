"""The public export surface: exact names, importability, and version marker."""

import re

import flet_terminal

EXPECTED_ALL = [
    "DEFAULT_THEME",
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
    "WHITE_ON_BLACK",
]


def test_all_is_exact():
    assert sorted(flet_terminal.__all__) == sorted(EXPECTED_ALL)


def test_every_export_is_importable():
    for name in EXPECTED_ALL:
        assert hasattr(flet_terminal, name), f"missing export: {name}"


def test_version_marker():
    assert re.fullmatch(r"\d+\.\d+\.\d+", flet_terminal.__version__), (
        f"unexpected version format: {flet_terminal.__version__!r}"
    )


def test_root_classes_resolve_to_package_modules():
    from flet_terminal.terminal import Terminal
    from flet_terminal.types import TerminalTheme

    assert flet_terminal.Terminal is Terminal
    assert flet_terminal.TerminalTheme is TerminalTheme
