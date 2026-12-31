"""Example app contracts that phone testing depends on."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "flet_terminal_example"


def test_example_android_uses_legacy_packaging():
    pyproject = (EXAMPLE / "pyproject.toml").read_text(encoding="utf-8")
    assert "[tool.flet.android]" in pyproject
    assert "legacy_packaging = true" in pyproject


def test_example_puts_extra_keys_at_the_bottom_inside_an_expanded_safe_area():
    source = (EXAMPLE / "src" / "app.py").read_text(encoding="utf-8")
    assert "ft.SafeArea(\n        expand=True," in source
    term_at = source.index("controls=[term, keys_bar]")
    assert term_at > 0
    assert source.index("keys_bar =") < term_at
    assert "right=12, bottom=60" in source


def test_readme_has_the_download_table_and_the_flet_run_warning():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "## Test it without an account" in readme
    assert "releases/latest/download/fletterminal-arm64-v8a.apk" in readme
    assert "Plain `flet run` launches Flet's prebuilt desktop client" in readme
