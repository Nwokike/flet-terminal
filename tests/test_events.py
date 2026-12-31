"""Event surface: the shape of every event class and typed-event resolution.

Flet resolves the concrete event class for an `on_*` handler from the control's
annotations at runtime; a handler whose class is not resolved falls back to the
plain control event and its fields are never populated. These tests pin that.
"""

from typing import get_origin

from flet.controls.control_event import Event, get_event_field_type

from flet_terminal import PrivateOscEvent, ResizeEvent, TapEvent, Terminal


def test_events_are_flet_events():
    for cls in (ResizeEvent, PrivateOscEvent, TapEvent):
        assert issubclass(cls, Event)


def test_resize_event_shape():
    e = ResizeEvent(name="resize", control=Terminal(), width=100, height=30)
    assert (e.width, e.height, e.pixel_width, e.pixel_height) == (100, 30, 0, 0)


def test_private_osc_event_shape():
    e = PrivateOscEvent(name="private_osc", control=None, code="133", args=["A"])
    assert e.code == "133"
    assert e.args == ["A"]


def test_private_osc_event_args_default_is_per_event():
    assert (
        PrivateOscEvent(name="private_osc", control=None).args
        is not PrivateOscEvent(name="private_osc", control=None).args
    )


def test_tap_event_shape():
    e = TapEvent(name="tap_up", control=None, x=3, y=7, kind="touch")
    assert (e.x, e.y, e.kind) == (3, 7, "touch")
    assert (e.local_x, e.local_y, e.global_x, e.global_y) == (0.0, 0.0, 0.0, 0.0)


def test_annotations_are_real_objects_not_strings():
    # A PEP 563 future import would turn these into strings and break flet's
    # field-type resolution.
    assert ResizeEvent.__annotations__["width"] is int
    assert PrivateOscEvent.__annotations__["code"] is str
    assert TapEvent.__annotations__["x"] is int


def test_typed_handlers_resolve_their_event_classes():
    t = Terminal()
    # A handler is annotated with the subscripted class (`ResizeEvent["Terminal"]`),
    # so the resolver answers a generic alias of it.
    for name, cls in (
        ("on_resize", ResizeEvent),
        ("on_private_osc", PrivateOscEvent),
        ("on_tap_up", TapEvent),
        ("on_secondary_tap_down", TapEvent),
        ("on_secondary_tap_up", TapEvent),
    ):
        assert get_origin(get_event_field_type(t, name)) is cls, name


def test_output_and_other_handlers_are_plain_control_handlers():
    t = Terminal()
    for name in (
        "on_output",
        "on_bell",
        "on_title_change",
        "on_icon_change",
        "on_modifier_reset",
    ):
        assert get_origin(get_event_field_type(t, name)) is not ResizeEvent
