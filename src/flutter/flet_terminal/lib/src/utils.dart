import 'dart:ui' show Color;

import 'package:flet/flet.dart';
import 'package:flutter/widgets.dart';
import 'package:xterm/xterm.dart' as qt;

const _defaultFontFamilyFallback = [
  'Menlo',
  'Monaco',
  'Consolas',
  'Liberation Mono',
  'Courier New',
  'Noto Sans Mono CJK SC',
  'Noto Sans Mono CJK TC',
  'Noto Sans Mono CJK KR',
  'Noto Sans Mono CJK JP',
  'Noto Sans Mono CJK HK',
  'Noto Color Emoji',
  'Noto Sans Symbols',
  'monospace',
  'sans-serif',
];

/// Converts a Python `TerminalTheme`. A color it leaves out is the one of
/// xterm.dart's default theme.
qt.TerminalTheme parseTerminalTheme(dynamic value) {
  final theme = value as Map?;
  const d = qt.TerminalThemes.defaultTheme;
  final defaults = {
    "cursor": d.cursor,
    "selection": d.selection,
    "foreground": d.foreground,
    "background": d.background,
    "black": d.black,
    "red": d.red,
    "green": d.green,
    "yellow": d.yellow,
    "blue": d.blue,
    "magenta": d.magenta,
    "cyan": d.cyan,
    "white": d.white,
    "bright_black": d.brightBlack,
    "bright_red": d.brightRed,
    "bright_green": d.brightGreen,
    "bright_yellow": d.brightYellow,
    "bright_blue": d.brightBlue,
    "bright_magenta": d.brightMagenta,
    "bright_cyan": d.brightCyan,
    "bright_white": d.brightWhite,
    "search_hit_background": d.searchHitBackground,
    "search_hit_background_current": d.searchHitBackgroundCurrent,
    "search_hit_foreground": d.searchHitForeground,
  };
  Color resolve(String key) {
    final raw = theme?[key];
    if (raw is String) return parseColor(raw, null, defaults[key])!;
    if (raw is int) return Color(raw);
    return defaults[key]!;
  }
  return qt.TerminalTheme(
    cursor: resolve("cursor"),
    selection: resolve("selection"),
    foreground: resolve("foreground"),
    background: resolve("background"),
    black: resolve("black"),
    red: resolve("red"),
    green: resolve("green"),
    yellow: resolve("yellow"),
    blue: resolve("blue"),
    magenta: resolve("magenta"),
    cyan: resolve("cyan"),
    white: resolve("white"),
    brightBlack: resolve("bright_black"),
    brightRed: resolve("bright_red"),
    brightGreen: resolve("bright_green"),
    brightYellow: resolve("bright_yellow"),
    brightBlue: resolve("bright_blue"),
    brightMagenta: resolve("bright_magenta"),
    brightCyan: resolve("bright_cyan"),
    brightWhite: resolve("bright_white"),
    searchHitBackground: resolve("search_hit_background"),
    searchHitBackgroundCurrent: resolve("search_hit_background_current"),
    searchHitForeground: resolve("search_hit_foreground"),
  );
}

/// Converts a Python `TerminalStyle`.
qt.TerminalStyle parseTerminalStyle(dynamic value) {
  final style = value as Map?;
  if (style == null) return const qt.TerminalStyle();
  return qt.TerminalStyle(
    fontSize: parseDouble(style["font_size"], 13.0)!,
    height: parseDouble(style["height"], 1.2)!,
    fontFamily: style["font_family"] as String? ?? "monospace",
    fontFamilyFallback: (style["font_family_fallback"] as List?)?.cast<String>() ??
        _defaultFontFamilyFallback,
  );
}

qt.SelectionMode parseSelectionMode(String? value) =>
    parseEnum(qt.SelectionMode.values, value, qt.SelectionMode.line)!;

/// Converts a Python set of `PointerInput`; none given is xterm.dart's `{tap}`.
qt.PointerInputs parsePointerInputs(dynamic value) => qt.PointerInputs({
      for (final name in (value as List?) ?? const ["tap"])
        qt.PointerInput.values.byName(name as String),
    });

qt.TerminalTargetPlatform parseTerminalTargetPlatform(String? value) =>
    parseEnum(
    qt.TerminalTargetPlatform.values, value, qt.TerminalTargetPlatform.unknown)!;

Set<int>? parseWordSeparators(dynamic value) => value == null
    ? null
    : (value as List).cast<int>().toSet();

/// Applies the sticky Ctrl and Alt to one key press and says whether the
/// modifiers were in effect.
///
/// Ctrl turns a letter into its control character (a-z to 1-26, A-Z to 1-26).
/// Alt prefixes Escape. Any key press consumes a set modifier, so Ctrl or Alt
/// never stays on after the next key.
({String data, bool reset}) applyStickyModifiers(
    String output, {
    required bool ctrl,
    required bool alt,
}) {
  var data = output;
  if (ctrl && data.length == 1) {
    final code = data.codeUnitAt(0);
    if (code >= 97 && code <= 122) {
      data = String.fromCharCode(code - 96);
    } else if (code >= 65 && code <= 90) {
      data = String.fromCharCode(code - 64);
    }
  }
  if (alt) data = '\x1b$data';
  return (data: data, reset: ctrl || alt);
}
