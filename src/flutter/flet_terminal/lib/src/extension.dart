import 'package:flet/flet.dart';
import 'package:flutter/widgets.dart';

import 'terminal.dart';

class Extension extends FletExtension {
  @override
  Widget? createWidget(Key? key, Control control) {
    switch (control.type) {
      case "Terminal":
        return TerminalControl(key: key, control: control);
      default:
        return null;
    }
  }
}
