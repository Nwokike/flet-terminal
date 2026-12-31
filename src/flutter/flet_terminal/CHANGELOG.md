# 0.5.3

- Example app: extra-keys bar moved back to the bottom (terminal first), root `SafeArea` now expands and the FAB is positioned above the keys; Android example uses `legacy_packaging = true`.
- README: restored the release download table and the note that plain `flet run` uses a desktop client without third-party Dart extensions.

# 0.5.2

- Fix Dart analyzer errors: rename the terminal platform parser so it no longer collides with Flet's `parseTargetPlatform`, and use `package:material_ui/material_ui.dart` (Flet 1.2's Material package) for `ThemeData` and theme widgets.

# 0.5.1

- Fix the Dart package's `pubspec.yaml`: quote the description so `flutter pub get` accepts it (the 0.5.0 package could not build).

# 0.5.0

- **Rebuilt as a 1:1 wrap of xterm.dart 4.0.0.** One `Terminal` control exposes
  the options of xterm.dart's `Terminal`, `TerminalView` and `TerminalController`,
  their events (`on_output`, `on_bell`, `on_title_change`, `on_icon_change`,
  `on_resize`, `on_private_osc`, `on_tap_up`, `on_secondary_tap_down/up`),
  and their methods (`write`, `key_input`, `char_input`, `text_input`, `paste`,
  `mouse_input`, `resize`, selection and controller methods, buffer reads and
  clears, keyboard and focus). `TerminalTheme` (23 colors), `TerminalStyle`,
  `TerminalKey` (generated from xterm.dart's enum), `TerminalTargetPlatform`,
  `TerminalCursorType`, `SelectionMode`, `PointerInput`, `TerminalMouseButton`,
  `TerminalMouseButtonState`.
- **Removed** (not in xterm.dart): `MobileTerminal`, `ExtraKeysBar`,
  `TerminalSearchBar`, `BUILTIN_THEMES`/`get_theme`, `frozen_support`, the
  DataChannel write queue, the cursor-blink timer and the Dart shortcut
  interceptor. Apps compose those themselves.
- **Sticky CTRL/ALT kept as the one deliberate addition**: `ctrl_active` and
  `alt_active` are declared `Annotated[..., ClientPolicy.WRITABLE]`, so the
  widget's reset reaches Python (required by Flet 1.2's client-writable rule).
  The next key is transformed and both modifiers always reset, even when Ctrl
  had no letter to turn; `on_modifier_reset` fires so the app clears its UI.
- **Flet 1.2 required** (`flet>=1.2.0`); CI checks 1.2.0 and latest.
- No `DataChannel`; output and input are strings on the control protocol.
  `Terminal.write` is a method call (`write`), like the rest of the API.

## 0.4.2

- Soft-keyboard resize payload carried `bottom_inset`.
- Demo wired `on_data` alongside `set_on_bytes`; `auto_focus=False`.

## 0.4.0

- `MobileTerminal` composite, extra-keys bar, search bar, themes, zoom, blink,
  DataChannel fast path, host keyboard shortcuts, frozen-control support.
