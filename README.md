# flet-terminal

[![pypi](https://img.shields.io/pypi/v/flet-terminal.svg)](https://pypi.python.org/pypi/flet-terminal)
[![python](https://img.shields.io/badge/python-%3E%3D3.10-%2334D058)](https://pypi.org/project/flet-terminal)
[![license](https://img.shields.io/badge/License-MIT-green.svg)](https://github.com/Nwokike/flet-terminal/blob/main/LICENSE)

A terminal control for [Flet](https://flet.dev): [xterm.dart](https://pub.dev/packages/xterm) 4.0.0 wrapped 1:1.

`Terminal` has the options of xterm.dart's `Terminal`, `TerminalView` and
`TerminalController`, the events and methods those expose, and xterm.dart's own
behavior (reflow, stick-to-bottom, text selection, the default copy/paste/select-all
shortcuts). The program itself is the app's: write its output with `Terminal.write`
and send `Terminal.on_output` to it.

`flet-terminal` requires Flet 1.2 or later (CI checks 1.2.0 and the latest release).

## Test it without an account

Every release builds the demo app for every platform. Sideload or unpack any of them and every button is live:

| Variant | Download | Notes |
| :--- | :---: | :--- |
| 📱 **ARM64** (most phones/TVs) | [**fletterminal-arm64-v8a.apk**](https://github.com/Nwokike/flet-terminal/releases/latest/download/fletterminal-arm64-v8a.apk) | Modern 64-bit Android devices — grab this one unless you know otherwise |
| 📱 **ARMv7** (older phones) | [**fletterminal-armeabi-v7a.apk**](https://github.com/Nwokike/flet-terminal/releases/latest/download/fletterminal-armeabi-v7a.apk) | Legacy 32-bit Android devices |
| 💻 **x86_64** (emulators/ChromeOS) | [**fletterminal-x86_64.apk**](https://github.com/Nwokike/flet-terminal/releases/latest/download/fletterminal-x86_64.apk) | Android emulators & Chromebooks |
| 🪟 **Windows** | [**FletTerminal_windows_x64.zip**](https://github.com/Nwokike/flet-terminal/releases/latest/download/FletTerminal_windows_x64.zip) | Portable zip |
| 🐧 **Linux** | [**FletTerminal_linux_x86_64.tar.gz**](https://github.com/Nwokike/flet-terminal/releases/latest/download/FletTerminal_linux_x86_64.tar.gz) | Universal tarball |

Plain `flet run` launches Flet's prebuilt desktop client, which does not contain this third-party Dart extension: the terminal shows as an unknown control and its methods time out. Use a release artifact above, or a client built from this repo with `flet build` (Flet uses a built client when the app is started from its project folder).

## Platform Support

| Platform | Windows | Linux | macOS | Android | iOS | Web |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Supported | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

The control itself is Dart rendering (xterm.dart), so it runs wherever Flet runs. The demo app's local-pty service uses POSIX `openpty` (Windows demo uses WinPTY transport); mobile hosts own their own process/session layer.

## Install

```bash
uv add flet-terminal
```

## Usage

```python
import flet as ft
from flet_terminal import Terminal, TerminalStyle


@ft.component
def App():
    page = ft.context.page
    term = Terminal(
        on_output=lambda e: pty.write(e.data.encode()),
        on_resize=lambda e: pty.resize(e.width, e.height),
        text_style=TerminalStyle(font_family="JetBrains Mono", font_size=11),
        expand=True,
    )

    async def on_bytes(data: str):
        await term.write(data)

    pty.on_data(on_bytes)
    return term


def main(page: ft.Page):
    page.padding = 0
    page.render(App)


ft.run(main)
```

The `Terminal` is created on each render from the state it depends on, so
changing a property (theme, text style, cursor type) updates the same widget
without clearing its buffer.

## API

### Options

The columns map to xterm.dart's classes.

| `Terminal` | Type | Default |
| :--- | :--- | :--- |
| `max_lines` | `int` | `1000` |
| `platform` | `TerminalTargetPlatform` | `UNKNOWN` |
| `reflow_enabled` | `bool` | `True` |
| `word_separators` | `set[int] \| None` | `None` |

`max_lines`, `platform`, `reflow_enabled` and `word_separators` replace the
terminal and clear its buffer when they change.

| `TerminalView` | Type | Default |
| :--- | :--- | :--- |
| `theme` | `TerminalTheme` | `TerminalThemes.DEFAULT_THEME` |
| `text_style` | `TerminalStyle` | `TerminalStyle()` |
| `text_scaler` | `float \| None` | `None` |
| `padding` | `PaddingValue \| None` | `None` |
| `auto_resize` | `bool` | `True` |
| `background_opacity` | `float` | `1` |
| `autofocus` | `bool` | `False` |
| `mouse_cursor` | `MouseCursor` | `MouseCursor.TEXT` |
| `keyboard_type` | `KeyboardType` | `KeyboardType.EMAIL` |
| `keyboard_appearance` | `Brightness` | `Brightness.DARK` |
| `cursor_type` | `TerminalCursorType` | `BLOCK` |
| `always_show_cursor` | `bool` | `False` |
| `delete_detection` | `bool` | `False` |
| `read_only` | `bool` | `False` |
| `hardware_keyboard_only` | `bool` | `False` |
| `simulate_scroll` | `bool` | `True` |

| `TerminalController` | Type | Default |
| :--- | :--- | :--- |
| `selection_mode` | `SelectionMode` | `LINE` |
| `pointer_inputs` | `set[PointerInput]` | `{PointerInput.TAP}` |
| `suspend_pointer_input` | `bool` | `False` |

### Events

| Event | Data |
| :--- | :--- |
| `on_output` | `e.data`, the string to send to the program |
| `on_bell` | — |
| `on_title_change` | `e.data`, the title |
| `on_icon_change` | `e.data`, the icon name |
| `on_resize` | `ResizeEvent(width, height, pixel_width, pixel_height)` |
| `on_private_osc` | `PrivateOscEvent(code, args)` |
| `on_tap_up` | `TapEvent(x, y, local_x, local_y, global_x, global_y, kind)` |
| `on_secondary_tap_down` | `TapEvent` |
| `on_secondary_tap_up` | `TapEvent` |
| `on_modifier_reset` | — (see Sticky modifiers) |

### Methods

| Method | Returns | xterm.dart |
| :--- | :--- | :--- |
| `write(data)` | — | `Terminal.write` |
| `key_input(key, shift=False, alt=False, ctrl=False)` | `bool` | `Terminal.keyInput` |
| `char_input(char_code, alt=False, ctrl=False)` | `bool` | `Terminal.charInput` |
| `text_input(text)` | — | `Terminal.textInput` |
| `paste(text)` | — | `Terminal.paste` |
| `mouse_input(button, button_state, x, y)` | `bool` | `Terminal.mouseInput` |
| `resize(width, height, pixel_width=None, pixel_height=None)` | — | `Terminal.resize` |
| `set_selection(begin, extent, mode=None)` | — | `TerminalController.setSelection` |
| `clear_selection()` | — | `TerminalController.clearSelection` |
| `set_selection_mode(mode)` | — | `TerminalController.setSelectionMode` |
| `set_pointer_inputs(inputs)` | — | `TerminalController.setPointerInputs` |
| `set_suspend_pointer_input(suspend)` | — | `TerminalController.setSuspendPointerInput` |
| `highlight(p1, p2, color)` | `int` id | `TerminalController.highlight` |
| `remove_highlight(id)` | — | `TerminalHighlight.dispose` |
| `get_selection()` | `Selection \| None` | `TerminalController.selection` |
| `get_selection_text()` | `str \| None` | `buffer.getText(controller.selection)` |
| `get_text(begin=None, end=None, mode=LINE)` | `str` | `Buffer.getText` |
| `clear_scrollback()` | — | `Buffer.clearScrollback` |
| `clear()` | — | `Buffer.clear` |
| `request_keyboard()` | — | `TerminalViewState.requestKeyboard` |
| `close_keyboard()` | — | `TerminalViewState.closeKeyboard` |
| `focus()` / `blur()` | — | `FocusNode.requestFocus` / `unfocus` |
| `get_cursor_rect()` | `Rect \| None` | `TerminalViewState.cursorRect` |
| `get_global_cursor_rect()` | `Rect \| None` | `TerminalViewState.globalCursorRect` |
| `has_input_connection()` | `bool` | `TerminalViewState.hasInputConnection` |

`TerminalTheme` has the 23 colors of `qt.TerminalTheme`; `TerminalStyle` has
`font_size`, `height`, `font_family` and `font_family_fallback`;
`TerminalKey` has every member of xterm.dart's `TerminalKey` (generated from
its source with `scripts/generate_terminal_keys.py`).

### Dart-only members

Flutter objects and synchronous callbacks cannot cross the bridge and stay in
Dart: `focus_node` (`focus()` and `blur()` cover it), `scroll_controller`,
`shortcuts` (xterm.dart's `defaultTerminalShortcuts` are always used) and
`on_key_event`.

## Sticky modifiers (the one addition)

xterm.dart has no sticky Ctrl/Alt for on-screen keyboards. `Terminal` adds two
fields, `ctrl_active` and `alt_active`, marked client-writable:

- Set `ctrl_active=True` (or `alt_active=True`) from Python to arm Ctrl (Alt).
- The widget applies it to the next key from the terminal: Ctrl turns a letter
  into its control character (`a`-`z`, `A`-`Z` -> `\x01`-`\x1a`), Alt prefixes
  Escape. A set modifier is always consumed by the next key, even when Ctrl had
  nothing to turn.
- The widget then resets both fields to `False` (Python receives the new values)
  and calls `on_modifier_reset`, so the app can clear its toggle's highlight.

`char_input` with `ctrl=True` handles the extra control characters (`[`-`_`)
xterm.dart supports; the sticky path mirrors xterm.dart's `charInput` letters.

## Example

`examples/flet_terminal_example` is a local-shell demo with an extra-keys row
(including sticky CTRL and ALT), themes and zoom:

```bash
cd examples/flet_terminal_example
uv run flet run
```

The repository's GitHub Actions build the demo for Linux, Windows and Android
and publish the wheel to PyPI on a `v*` tag.

## License

MIT
