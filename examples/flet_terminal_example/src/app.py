"""App — the example: a local shell in a Terminal, an extra-keys row and a settings menu.

`DemoState` is an @ft.observable model. The Terminal is built on every render
from that state, so a theme or font-size change reaches the same widget as a
property update; `_Bundle` keeps the PTY and the terminal of the current render.
"""

from __future__ import annotations

import asyncio
import codecs
import contextlib

import flet as ft
from pty_service import PTYService

from flet_terminal import (
    DEFAULT_THEME,
    WHITE_ON_BLACK,
    Terminal,
    TerminalKey,
    TerminalStyle,
    TerminalTheme,
)

DRACULA = TerminalTheme(
    cursor="#FFBBBBBB",
    selection="#FF44475A",
    foreground="#FFF8F8F2",
    background="#FF282A36",
    black="#FF21222C",
    red="#FFFF5555",
    green="#FF50FA7B",
    yellow="#FFF1FA8C",
    blue="#FFBD93F9",
    magenta="#FFFF79C6",
    cyan="#FF8BE9FD",
    white="#FFF8F8F2",
    bright_black="#FF6272A4",
    bright_red="#FFFF6E6E",
    bright_green="#FF69FF94",
    bright_yellow="#FFFFA659",
    bright_blue="#FFD6ACFF",
    bright_magenta="#FFFF92DF",
    bright_cyan="#FFA4FFFF",
    bright_white="#FFFFFFFF",
    search_hit_background="#FFFFFF2B",
    search_hit_background_current="#FF31FF26",
    search_hit_foreground="#FF000000",
)

THEMES = {
    "Default": DEFAULT_THEME,
    "White on black": WHITE_ON_BLACK,
    "Dracula": DRACULA,
}

# Label and TerminalKey for each key button.
EXTRA_KEYS = (
    ("ESC", TerminalKey.ESCAPE),
    ("TAB", TerminalKey.TAB),
    ("↑", TerminalKey.ARROW_UP),
    ("↓", TerminalKey.ARROW_DOWN),
    ("←", TerminalKey.ARROW_LEFT),
    ("→", TerminalKey.ARROW_RIGHT),
    ("HOME", TerminalKey.HOME),
    ("END", TerminalKey.END),
    ("PGUP", TerminalKey.PAGE_UP),
    ("PGDN", TerminalKey.PAGE_DOWN),
)


@ft.observable
class DemoState:
    def __init__(self):
        self.engines: list[str] = PTYService.available_engines()
        self.active_engine: str = PTYService.get_default_engine()
        self.theme: str = "Default"
        self.font_size: float = 13.0
        self.ctrl: bool = False
        self.alt: bool = False


class _Bundle:
    """The PTY and the Terminal of the current render."""

    def __init__(self, page: ft.Page, ds: DemoState):
        self.page = page
        self.ds = ds
        self.loop = asyncio.get_running_loop()
        self._term: Terminal | None = None
        self._decoder = codecs.getincrementaldecoder("utf-8")("replace")
        self.pty = PTYService(
            on_output=self._on_pty_output, on_error=self._on_pty_error
        )

    def _on_loop(self, fn, *args) -> None:
        """Run `fn` on the page's loop, from any thread; nothing after it closes."""
        with contextlib.suppress(RuntimeError):
            self.loop.call_soon_threadsafe(fn, *args)

    def _on_pty_output(self, data: bytes) -> None:
        self._on_loop(self.write, self._decoder.decode(data))

    def _on_pty_error(self, message: str) -> None:
        self._on_loop(
            self.page.show_dialog,
            ft.SnackBar(
                ft.Text(message),
                bgcolor="#F38BA8",
                duration=ft.Duration(milliseconds=2500),
            ),
        )

    def write(self, data: str) -> None:
        term = self._term
        if term is not None:
            self.page.run_task(term.write, data)

    def key(self, key: TerminalKey) -> None:
        term = self._term
        if term is not None:
            self.page.run_task(term.key_input, key)


def _item(label: str, icon, on_click, checked: bool | None = None) -> ft.PopupMenuItem:
    return ft.PopupMenuItem(
        content=ft.Text(label), icon=icon, on_click=on_click, checked=checked
    )


def _header(label: str) -> ft.PopupMenuItem:
    return ft.PopupMenuItem(
        content=ft.Text(label, weight=ft.FontWeight.BOLD), disabled=True
    )


@ft.component
def App() -> ft.Control:
    page = ft.context.page
    ds, _ = ft.use_state(DemoState)
    bundle, _ = ft.use_state(lambda: _Bundle(page, ds))

    def _on_output(e):
        bundle.pty.write(e.data.encode("utf-8"))

    def _on_resize(e):
        bundle.pty.resize(e.width, e.height)

    def _on_modifier_reset(_e):
        ds.ctrl = False
        ds.alt = False

    term = Terminal(
        theme=THEMES[ds.theme],
        text_style=TerminalStyle(font_size=ds.font_size, font_family="JetBrains Mono"),
        ctrl_active=ds.ctrl,
        alt_active=ds.alt,
        on_output=_on_output,
        on_resize=_on_resize,
        on_modifier_reset=_on_modifier_reset,
        expand=True,
    )
    bundle._term = term

    def _toggle(field: str):
        def _go(_e):
            setattr(ds, field, not getattr(ds, field))

        return _go

    _on = ft.ButtonStyle(
        bgcolor="#BD93F9" if ds.ctrl else "#313244",
        color="#282A36" if ds.ctrl else "#CDD6F4",
        padding=ft.Padding.symmetric(horizontal=8, vertical=0),
    )
    extra_keys = [
        ft.TextButton("CTRL", style=_on, on_click=_toggle("ctrl")),
        ft.TextButton(
            "ALT",
            style=ft.ButtonStyle(
                bgcolor="#BD93F9" if ds.alt else "#313244",
                color="#282A36" if ds.alt else "#CDD6F4",
                padding=ft.Padding.symmetric(horizontal=8, vertical=0),
            ),
            on_click=_toggle("alt"),
        ),
        *[
            ft.TextButton(
                label,
                style=ft.ButtonStyle(
                    bgcolor="#313244",
                    color="#CDD6F4",
                    padding=ft.Padding.symmetric(horizontal=8, vertical=0),
                ),
                on_click=lambda _e, k=key: bundle.key(k),
            )
            for label, key in EXTRA_KEYS
        ],
    ]

    def _zoom(delta: float):
        def _go(_e):
            ds.font_size = max(6.0, min(40.0, ds.font_size + delta))

        return _go

    def _copy_selection(_e):
        async def _go():
            text = await term.get_selection_text()
            if text:
                await page.clipboard.set(text)

        page.run_task(_go)

    def _paste(_e):
        async def _go():
            text = await page.clipboard.get()
            if text:
                await term.paste(text)

        page.run_task(_go)

    def _switch_engine(engine: str):
        def _go(_e):
            bundle.pty.stop_session()
            page.run_task(term.clear)
            bundle.pty.start_session(engine)
            ds.active_engine = engine

        return _go

    items: list[ft.PopupMenuItem] = [_header("Shell")]
    items += [
        _item(
            engine,
            ft.Icons.TERMINAL,
            _switch_engine(engine),
            engine == ds.active_engine,
        )
        for engine in ds.engines
    ]
    items += [
        ft.PopupMenuItem(),
        _header("Clipboard"),
        _item("Copy Selection", ft.Icons.COPY_ALL_ROUNDED, _copy_selection),
        _item("Paste", ft.Icons.CONTENT_PASTE_ROUNDED, _paste),
        ft.PopupMenuItem(),
        _header("Theme"),
        *[
            _item(
                name,
                ft.Icons.PALETTE_ROUNDED,
                lambda _e, n=name: setattr(ds, "theme", n),
                ds.theme == name,
            )
            for name in THEMES
        ],
        ft.PopupMenuItem(),
        _header("Font Size"),
        _item("Zoom In", ft.Icons.ADD_ROUNDED, _zoom(1.0)),
        _item("Zoom Out", ft.Icons.REMOVE_ROUNDED, _zoom(-1.0)),
        _item("Reset Zoom", ft.Icons.FIT_SCREEN_ROUNDED, _zoom(13.0 - ds.font_size)),
    ]

    fab = ft.FloatingActionButton(
        content=ft.PopupMenuButton(
            items=items,
            icon=ft.Icons.SETTINGS_ROUNDED,
            icon_color=ft.Colors.WHITE,
            icon_size=20,
        ),
        bgcolor="#F97316",
        mini=True,
        tooltip="Terminal settings",
    )

    ft.on_mounted(lambda: bundle.pty.start_session(ds.active_engine))
    ft.use_effect(lambda: None, [], cleanup=bundle.pty.stop_session)

    keys_bar = ft.Container(
        content=ft.Row(
            controls=extra_keys,
            spacing=2,
            scroll=ft.ScrollMode.AUTO,
        ),
        bgcolor="#181825",
        padding=ft.Padding(4, 2, 4, 4),
    )
    terminal_column = ft.Column(
        controls=[term, keys_bar],
        spacing=0,
        expand=True,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )
    return ft.SafeArea(
        expand=True,
        content=ft.Stack(
            controls=[
                terminal_column,
                ft.Container(content=fab, right=12, bottom=60),
            ],
            fit=ft.StackFit.EXPAND,
            expand=True,
        ),
    )


__all__ = ["App", "DemoState"]
