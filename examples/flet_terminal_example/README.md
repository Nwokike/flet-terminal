# FletTerminal Cross-Platform Demo & Example

This folder contains the official multi-engine test harness and example app for [`flet-terminal`](https://github.com/Nwokike/flet-terminal).

## Building Across Platforms (`flet build`)

From inside this folder (`examples/flet_terminal_example`), run `flet build` for any target platform:

```bash
# Web
flet build web -v

# Linux Desktop Bundle & Portable tar.gz
flet build linux -v

# Windows Desktop .exe
flet build windows -v

# Android APK (split per ABI or universal)
flet build apk --split-per-abi -v
```

## Running Locally

```bash
uv run flet run
```

`flet run` starts Flet's prebuilt desktop client, which does not include third-party Dart extensions such as `flet_terminal`; the terminal appears as an unknown control there. Start the app from a built client instead: download the Linux/Windows release artifact, or build one with `flet build` and run it from this project folder. On Android, install the release APK (`legacy_packaging = true` is set here).

The extra-keys row (including sticky CTRL/ALT) is at the bottom, below the terminal.
