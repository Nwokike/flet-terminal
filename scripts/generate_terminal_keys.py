"""Regenerate ``src/flet_terminal/keys.py`` from xterm.dart's ``TerminalKey`` enum.

Every member of the upstream enum becomes a member of the same name in
UPPER_SNAKE_CASE, keeping the upstream name as the value, so the wrapper
never lags behind or invents a key.

Usage, from the repository root::

    python scripts/generate_terminal_keys.py /path/to/xterm.dart/lib/src/core/input/keys.dart
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "src" / "flet_terminal" / "keys.py"

ENUM_RE = re.compile(r"^enum TerminalKey \{(.*?)^\}", re.MULTILINE | re.DOTALL)
COMMENT_RE = re.compile(r"//[^\n]*")
MEMBER_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9]*)\s*,?\s*$", re.MULTILINE)
UPPER_BOUNDARY_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
DIGIT_BOUNDARY_RE = re.compile(r"(?<=[A-Za-z])(?=\d)")
F_KEY_RE = re.compile(r"^f_(?=\d)")


def to_upper_snake(name: str) -> str:
    """``keyA`` -> ``KEY_A``, ``digit1`` -> ``DIGIT_1``, ``numpadDivide`` -> ``NUMPAD_DIVIDE``,
    ``f13`` -> ``F13``."""
    snake = DIGIT_BOUNDARY_RE.sub("_", UPPER_BOUNDARY_RE.sub("_", name))
    return F_KEY_RE.sub("f", snake).upper()


def parse_members(source: str) -> list[str]:
    match = ENUM_RE.search(source)
    if match is None:
        sys.exit("generate_terminal_keys: no `enum TerminalKey { ... }` block found")
    body = COMMENT_RE.sub("", match.group(1))
    members = [name for name in MEMBER_RE.findall(body) if name]
    if not members:
        sys.exit("generate_terminal_keys: the TerminalKey enum has no members")
    seen: set[str] = set()
    duplicates = [name for name in members if name in seen or seen.add(name)]
    if duplicates:
        sys.exit(f"generate_terminal_keys: duplicate members {duplicates}")
    return members


def render(version: str, members: list[str]) -> str:
    width = max(len(to_upper_snake(name)) for name in members)
    lines = [
        '"""``TerminalKey`` — every key xterm.dart can send to the program.',
        "",
        "Generated from xterm.dart's ``TerminalKey`` enum; do not edit by hand.",
        f"Regenerate with ``python scripts/generate_terminal_keys.py <keys.dart>`` (xterm.dart {version}).",
        '"""',
        "",
        "from enum import Enum",
        "",
        '__all__ = ["TerminalKey"]',
        "",
        "",
        "class TerminalKey(str, Enum):",
        '    """A key, named after its xterm.dart member. The value is the upstream name."""',
        "",
    ]
    for name in members:
        lines.append(f"    {to_upper_snake(name).ljust(width)} = {name!r}")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = Path(sys.argv[1]).read_text(encoding="utf-8")
    pubspec = Path(sys.argv[1]).parents[4] / "pubspec.yaml"
    version = re.search(
        r"^version:\s*(\S+)", pubspec.read_text(encoding="utf-8"), re.MULTILINE
    )
    members = parse_members(source)
    rendered = render(version.group(1) if version else "?", members)
    OUTPUT.write_text(rendered, encoding="utf-8")
    print(
        f"generate_terminal_keys: wrote {OUTPUT.relative_to(ROOT)} ({len(members)} keys)"
    )


if __name__ == "__main__":
    main()
