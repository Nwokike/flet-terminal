"""``TerminalKey``: every xterm.dart key, generated from its source."""

import sys
from pathlib import Path

from flet_terminal import TerminalKey

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from generate_terminal_keys import to_upper_snake

# xterm.dart 4.0.0, lib/src/core/input/keys.dart: 273 members, first to last.
XTERM_DART_4_0_0_MEMBER_COUNT = 273


def test_every_xterm_dart_key_is_present():
    assert len(TerminalKey) == XTERM_DART_4_0_0_MEMBER_COUNT


def test_first_and_last_members():
    assert TerminalKey.NONE.value == "none"
    # The enum ends with keys Flutter lacks: backtab and returnKey.
    assert TerminalKey.BACKTAB.value == "backtab"
    assert TerminalKey.RETURN_KEY.value == "returnKey"


def test_values_are_the_upstream_names():
    assert TerminalKey.KEY_A.value == "keyA"
    assert TerminalKey.DIGIT_1.value == "digit1"
    assert TerminalKey.NUMPAD_DIVIDE.value == "numpadDivide"
    assert TerminalKey.F13.value == "f13"
    assert TerminalKey.GAME_BUTTON_1.value == "gameButton1"
    assert TerminalKey.SUPER_KEY.value == "superKey"
    assert TerminalKey.FN_LOCK.value == "fnLock"


def test_values_are_unique():
    values = [key.value for key in TerminalKey]
    assert len(values) == len(set(values))


def test_a_key_compares_equal_to_its_upstream_name():
    assert TerminalKey.ENTER == "enter"


def test_name_conversion():
    assert to_upper_snake("keyA") == "KEY_A"
    assert to_upper_snake("digit1") == "DIGIT_1"
    assert to_upper_snake("numpadDivide") == "NUMPAD_DIVIDE"
    assert to_upper_snake("gameButton1") == "GAME_BUTTON_1"
    assert to_upper_snake("f13") == "F13"
    assert to_upper_snake("superKey") == "SUPER_KEY"
