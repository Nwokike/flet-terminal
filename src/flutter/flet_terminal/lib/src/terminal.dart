import 'dart:ui' show PointerDeviceKind;

import 'package:flet/flet.dart';
import 'package:flutter/foundation.dart';
import 'package:material_ui/material_ui.dart';
import 'package:xterm/xterm.dart' as qt;

import 'utils.dart';

/// Shows a `Terminal` through a `TerminalView`, as the `Terminal` control.
class TerminalControl extends StatefulWidget {
  final Control control;

  const TerminalControl({super.key, required this.control});

  @override
  State<TerminalControl> createState() => _TerminalControlState();
}

class _TerminalControlState extends State<TerminalControl> {
  final GlobalKey<qt.TerminalViewState> _viewKey = GlobalKey<qt.TerminalViewState>();
  final FocusNode _focusNode = FocusNode();
  final Map<int, qt.TerminalHighlight> _highlights = {};
  late final qt.TerminalController _controller;
  late qt.Terminal _terminal;
  late int _maxLines;
  late qt.TerminalTargetPlatform _platform;
  late bool _reflowEnabled;
  Set<int>? _wordSeparators;
  int _nextHighlightId = 1;

  Control get _control => widget.control;

  @override
  void initState() {
    super.initState();
    _controller = qt.TerminalController(
      selectionMode: parseSelectionMode(_control.getString("selection_mode")),
      pointerInputs: parsePointerInputs(_control.get("pointer_inputs")),
      suspendPointerInput: _control.getBool("suspend_pointer_input", false)!,
    );
    _terminal = _createTerminal();
    _control.addInvokeMethodListener(_invokeMethod);
  }

  qt.Terminal _createTerminal() {
    _maxLines = _control.getInt("max_lines", 1000)!;
    _platform = parseTerminalTargetPlatform(_control.getString("platform"));
    _reflowEnabled = _control.getBool("reflow_enabled", true)!;
    _wordSeparators = parseWordSeparators(_control.get("word_separators"));
    return qt.Terminal(
      maxLines: _maxLines,
      platform: _platform,
      reflowEnabled: _reflowEnabled,
      wordSeparators: _wordSeparators,
      onOutput: _onOutput,
      onBell: () => _control.triggerEvent("bell"),
      onTitleChange: (title) => _control.triggerEvent("title_change", title),
      onIconChange: (icon) => _control.triggerEvent("icon_change", icon),
      onResize: (width, height, pixelWidth, pixelHeight) =>
          _control.triggerEvent("resize", {
            "width": width,
            "height": height,
            "pixel_width": pixelWidth,
            "pixel_height": pixelHeight,
          }),
      onPrivateOSC: (code, args) =>
          _control.triggerEvent("private_osc", {"code": code, "args": args}),
    );
  }

  /// Applies the sticky Ctrl and Alt to one key press, then clears both.
  void _onOutput(String output) {
    final control = _control;
    final result = applyStickyModifiers(
      output,
      ctrl: control.getBool("ctrl_active", false)!,
      alt: control.getBool("alt_active", false)!,
    );
    if (result.reset) {
      control.updateProperties({"ctrl_active": false, "alt_active": false});
      control.triggerEvent("modifier_reset");
    }
    control.triggerEvent("output", result.data);
  }

  @override
  void didUpdateWidget(covariant TerminalControl oldWidget) {
    super.didUpdateWidget(oldWidget);
    final control = _control;
    if (control.getInt("max_lines", 1000) != _maxLines ||
        parseTerminalTargetPlatform(control.getString("platform")) != _platform ||
        control.getBool("reflow_enabled", true) != _reflowEnabled ||
        !setEquals(
            parseWordSeparators(control.get("word_separators")), _wordSeparators)) {
      _controller.clearSelection();
      for (final highlight in _highlights.values) {
        highlight.dispose();
      }
      _highlights.clear();
      _terminal = _createTerminal();
    }
    final mode = parseSelectionMode(control.getString("selection_mode"));
    if (mode != _controller.selectionMode) _controller.setSelectionMode(mode);
    final inputs = parsePointerInputs(control.get("pointer_inputs"));
    if (!setEquals(inputs.inputs, _controller.pointerInput.inputs)) {
      _controller.setPointerInputs(inputs);
    }
    final suspend = control.getBool("suspend_pointer_input", false)!;
    if (suspend != _controller.suspendedPointerInputs) {
      _controller.setSuspendPointerInput(suspend);
    }
  }

  Map<String, dynamic> _tapData(Offset localPosition, Offset globalPosition,
          PointerDeviceKind? kind, qt.CellOffset offset) =>
      {
        "x": offset.x,
        "y": offset.y,
        "local_x": localPosition.dx,
        "local_y": localPosition.dy,
        "global_x": globalPosition.dx,
        "global_y": globalPosition.dy,
        "kind": kind?.name ?? "",
      };

  @override
  Widget build(BuildContext context) {
    final control = _control;
    final textScaler = control.getDouble("text_scaler");
    return LayoutControl(
      control: control,
      child: qt.TerminalView(
        _terminal,
        key: _viewKey,
        controller: _controller,
        theme: parseTerminalTheme(control.get("theme")),
        textStyle: parseTerminalStyle(control.get("text_style")),
        textScaler: textScaler == null ? null : TextScaler.linear(textScaler),
        padding: parsePadding(control.get("padding")),
        autoResize: control.getBool("auto_resize", true)!,
        backgroundOpacity: control.getDouble("background_opacity", 1)!,
        focusNode: _focusNode,
        autofocus: control.getBool("autofocus", false)!,
        onTapUp: control.hasEventHandler("tap_up")
            ? (details, offset) => control.triggerEvent(
                "tap_up",
                _tapData(details.localPosition, details.globalPosition,
                    details.kind, offset))
            : null,
        onSecondaryTapDown: control.hasEventHandler("secondary_tap_down")
            ? (details, offset) => control.triggerEvent(
                "secondary_tap_down",
                _tapData(details.localPosition, details.globalPosition,
                    details.kind, offset))
            : null,
        onSecondaryTapUp: control.hasEventHandler("secondary_tap_up")
            ? (details, offset) => control.triggerEvent(
                "secondary_tap_up",
                _tapData(details.localPosition, details.globalPosition,
                    details.kind, offset))
            : null,
        mouseCursor: parseMouseCursor(
            control.getString("mouse_cursor"), SystemMouseCursors.text)!,
        keyboardType: parseTextInputType(
            control.getString("keyboard_type"), TextInputType.emailAddress)!,
        keyboardAppearance: parseBrightness(
            control.getString("keyboard_appearance"), Brightness.dark)!,
        cursorType: parseEnum(qt.TerminalCursorType.values,
            control.getString("cursor_type"), qt.TerminalCursorType.block)!,
        alwaysShowCursor: control.getBool("always_show_cursor", false)!,
        deleteDetection: control.getBool("delete_detection", false)!,
        readOnly: control.getBool("read_only", false)!,
        hardwareKeyboardOnly: control.getBool("hardware_keyboard_only", false)!,
        simulateScroll: control.getBool("simulate_scroll", true)!,
      ),
    );
  }

  Map<String, dynamic> _rectData(Rect rect) => {
        "left": rect.left,
        "top": rect.top,
        "right": rect.right,
        "bottom": rect.bottom,
      };

  Color _highlightColor(dynamic value) {
    if (value is int) return Color(value);
    return parseColor(value as String?, Theme.of(context)) ?? const Color(0x66FFFF00);
  }

  Future<dynamic> _invokeMethod(String name, dynamic args) async {
    final terminal = _terminal;
    switch (name) {
      case "write":
        terminal.write(args?["data"] ?? "");
        return null;
      case "key_input":
        return terminal.keyInput(
          qt.TerminalKey.values.byName(args?["key"]),
          shift: args?["shift"] ?? false,
          alt: args?["alt"] ?? false,
          ctrl: args?["ctrl"] ?? false,
        );
      case "char_input":
        return terminal.charInput(
          args?["char_code"],
          alt: args?["alt"] ?? false,
          ctrl: args?["ctrl"] ?? false,
        );
      case "text_input":
        terminal.textInput(args?["text"] ?? "");
        return null;
      case "paste":
        terminal.paste(args?["text"] ?? "");
        return null;
      case "mouse_input":
        return terminal.mouseInput(
          qt.TerminalMouseButton.values.byName(args?["button"]),
          qt.TerminalMouseButtonState.values.byName(args?["button_state"]),
          qt.CellOffset(args?["x"], args?["y"]),
        );
      case "resize":
        terminal.resize(
          args?["width"],
          args?["height"],
          args?["pixel_width"],
          args?["pixel_height"],
        );
        return null;
      case "set_selection":
        _controller.setSelection(
          terminal.buffer.createAnchor(args?["begin"]["x"], args?["begin"]["y"]),
          terminal.buffer.createAnchor(args?["extent"]["x"], args?["extent"]["y"]),
          mode: args?["mode"] == null ? null : parseSelectionMode(args?["mode"]),
        );
        return null;
      case "clear_selection":
        _controller.clearSelection();
        return null;
      case "set_selection_mode":
        _controller.setSelectionMode(parseSelectionMode(args?["mode"]));
        return null;
      case "set_pointer_inputs":
        _controller.setPointerInputs(parsePointerInputs(args?["inputs"]));
        return null;
      case "set_suspend_pointer_input":
        _controller.setSuspendPointerInput(args?["suspend"] ?? false);
        return null;
      case "highlight":
        final id = _nextHighlightId++;
        _highlights[id] = _controller.highlight(
          p1: terminal.buffer.createAnchor(args?["p1"]["x"], args?["p1"]["y"]),
          p2: terminal.buffer.createAnchor(args?["p2"]["x"], args?["p2"]["y"]),
          color: _highlightColor(args?["color"]),
        );
        return id;
      case "remove_highlight":
        _highlights.remove(args?["id"])?.dispose();
        return null;
      case "get_selection":
        final selection = _controller.selection;
        if (selection == null) return null;
        return {
          "begin": [selection.begin.x, selection.begin.y],
          "end": [selection.end.x, selection.end.y],
          "mode": _controller.selectionMode.name,
        };
      case "get_selection_text":
        final selection = _controller.selection;
        return selection == null ? null : terminal.buffer.getText(selection);
      case "get_text":
        final begin = args?["begin"];
        final end = args?["end"];
        if (begin == null || end == null) return terminal.buffer.getText();
        final from = qt.CellOffset(begin["x"], begin["y"]);
        final to = qt.CellOffset(end["x"], end["y"]);
        return terminal.buffer.getText(
          parseSelectionMode(args?["mode"]) == qt.SelectionMode.block
              ? qt.BufferRangeBlock(from, to)
              : qt.BufferRangeLine(from, to),
        );
      case "clear_scrollback":
        terminal.buffer.clearScrollback();
        return null;
      case "clear":
        terminal.buffer.clear();
        return null;
      case "request_keyboard":
        _viewKey.currentState?.requestKeyboard();
        return null;
      case "close_keyboard":
        _viewKey.currentState?.closeKeyboard();
        return null;
      case "focus":
        _focusNode.requestFocus();
        return null;
      case "blur":
        _focusNode.unfocus();
        return null;
      case "get_cursor_rect":
        final rect = _viewKey.currentState?.cursorRect;
        return rect == null ? null : _rectData(rect);
      case "get_global_cursor_rect":
        final rect = _viewKey.currentState?.globalCursorRect;
        return rect == null ? null : _rectData(rect);
      case "has_input_connection":
        return _viewKey.currentState?.hasInputConnection ?? false;
      default:
        throw Exception("Unknown Terminal method: $name");
    }
  }

  @override
  void dispose() {
    _control.removeInvokeMethodListener(_invokeMethod);
    for (final highlight in _highlights.values) {
      highlight.dispose();
    }
    _highlights.clear();
    _controller.dispose();
    _focusNode.dispose();
    super.dispose();
  }
}
