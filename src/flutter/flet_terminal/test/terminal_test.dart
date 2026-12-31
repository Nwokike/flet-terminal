import 'package:flet/flet.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:xterm/xterm.dart' as qt;

import 'package:flet_terminal/src/extension.dart';
import 'package:flet_terminal/src/terminal.dart';
import 'package:flet_terminal/src/utils.dart';

/// Fabricates a wire-level Control the same way Flet's backend would.
Control _control(String type, [Map<String, dynamic> properties = const {}]) {
  final backend = FletBackend(
    pageUri: Uri.parse("uri"),
    assetsDir: "",
    extensions: [],
    multiView: false,
  );
  return Control(
    id: 1,
    type: type,
    properties: properties,
    backend: backend,
  );
}

void main() {
  test("createWidget maps 'Terminal' to TerminalControl", () {
    final widget = Extension().createWidget(null, _control("Terminal"));
    expect(widget, isA<TerminalControl>());
  });

  test("createWidget returns null for unknown control types", () {
    expect(Extension().createWidget(null, _control("NotATerminal")), isNull);
  });

  test("createService returns null (terminal is widget-only)", () {
    expect(Extension().createService(_control("Terminal")), isNull);
  });

  group("parsers", () {
    test("a theme takes the colors it is given", () {
      final theme = parseTerminalTheme({
        "cursor": "#FF0000FF",
        "background": "#00112233",
      });
      expect(theme.cursor, const Color(0xFF0000FF));
      expect(theme.background, const Color(0x00112233));
    });

    test("a color a theme leaves out is the default theme's", () {
      final theme = parseTerminalTheme(const {});
      const d = qt.TerminalThemes.defaultTheme;
      expect(theme.foreground, d.foreground);
      expect(theme.brightWhite, d.brightWhite);
      expect(theme.searchHitForeground, d.searchHitForeground);
    });

    test("no theme is the default theme", () {
      final theme = parseTerminalTheme(null);
      expect(theme.background, qt.TerminalThemes.defaultTheme.background);
    });

    test("a text style keeps xterm.dart's defaults", () {
      final style = parseTerminalStyle(null);
      expect(style.fontSize, 13.0);
      expect(style.height, 1.2);
      expect(style.fontFamily, "monospace");
      expect(style.fontFamilyFallback.first, "Menlo");
    });

    test("a text style takes what it is given", () {
      final style = parseTerminalStyle({
        "font_size": 11,
        "font_family": "JetBrains Mono",
        "font_family_fallback": ["Noto Sans Mono CJK SC"],
      });
      expect(style.fontSize, 11.0);
      expect(style.fontFamily, "JetBrains Mono");
      expect(style.fontFamilyFallback, ["Noto Sans Mono CJK SC"]);
    });

    test("selection mode defaults to line", () {
      expect(parseSelectionMode(null), qt.SelectionMode.line);
      expect(parseSelectionMode("block"), qt.SelectionMode.block);
    });

    test("pointer inputs default to a tap", () {
      expect(parsePointerInputs(null).inputs, {qt.PointerInput.tap});
      expect(
        parsePointerInputs(["tap", "scroll"]).inputs,
        {qt.PointerInput.tap, qt.PointerInput.scroll},
      );
    });

    test("target platform defaults to unknown", () {
      expect(parseTerminalTargetPlatform(null), qt.TerminalTargetPlatform.unknown);
      expect(parseTerminalTargetPlatform("macos"), qt.TerminalTargetPlatform.macos);
    });

    test("word separators are a set of code points", () {
      expect(parseWordSeparators(null), isNull);
      expect(parseWordSeparators([32, 58]), {32, 58});
    });
  });

  group("sticky modifiers", () {
    test("no modifier leaves the key alone and does not reset", () {
      final r = applyStickyModifiers("a", ctrl: false, alt: false);
      expect(r.data, "a");
      expect(r.reset, isFalse);
    });

    test("Ctrl turns a lower-case letter into its control character", () {
      final r = applyStickyModifiers("c", ctrl: true, alt: false);
      expect(r.data, "\x03");
      expect(r.reset, isTrue);
    });

    test("Ctrl turns an upper-case letter into the same control character", () {
      final r = applyStickyModifiers("A", ctrl: true, alt: false);
      expect(r.data, "\x01");
      expect(r.reset, isTrue);
    });

    test("Alt prefixes Escape", () {
      final r = applyStickyModifiers("b", ctrl: false, alt: true);
      expect(r.data, "\x1bb");
      expect(r.reset, isTrue);
    });

    test("Ctrl and Alt together prefix the control character with Escape", () {
      final r = applyStickyModifiers("a", ctrl: true, alt: true);
      expect(r.data, "\x1b\x01");
      expect(r.reset, isTrue);
    });

    test("a set modifier is consumed by the next key even when Ctrl has nothing to turn", () {
      // The old composite kept Ctrl active after a digit; the field must reset
      // so the sticky toggle never sticks forever.
      final r = applyStickyModifiers("5", ctrl: true, alt: false);
      expect(r.data, "5");
      expect(r.reset, isTrue);
    });

    test("Alt prefixes multi-character output too", () {
      final r = applyStickyModifiers("ab", ctrl: false, alt: true);
      expect(r.data, "\x1bab");
      expect(r.reset, isTrue);
    });
  });
}
