"""Exercise the GTK desktop and inspect the accessibility objects it exposes."""

import shlex
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desktop import Desktop, Gdk, Gtk


def main(executable):
    assert Gtk.init_check()[0], "GTK display unavailable"
    with TemporaryDirectory() as directory:
        root = Path(directory)
        wrapper = root / "desk"
        wrapper.write_text(f'#!/bin/sh\nexec timeout --kill-after=2s 20s {shlex.quote(executable)} "$@"\n')
        wrapper.chmod(0o700)
        host = Desktop(wrapper, root / "tasks.json")
        try:
            host.window.show_all()
            host.request("frame")
            assert host.pixbuf.get_width() == 688
            assert host.canvas.get_events() & Gdk.EventMask.TOUCH_MASK
            calls, request = [], host.request
            host.request = lambda op, **data: calls.append((op, data))
            def contact(kind, sequence, x, y):
                event = SimpleNamespace(type=kind, x=x, y=y, get_event_sequence=lambda: sequence)
                assert host.on_touch(host.canvas, event)

            contact(Gdk.EventType.TOUCH_BEGIN, "finger-a", 24, 96)
            contact(Gdk.EventType.TOUCH_BEGIN, "finger-b", 40, 96)
            contact(Gdk.EventType.TOUCH_UPDATE, "finger-a", 20, 64)
            contact(Gdk.EventType.TOUCH_END, "finger-a", 20, 64)
            contact(Gdk.EventType.TOUCH_CANCEL, "finger-b", 40, 96)
            assert [op for op, _ in calls] == [
                "touch-down", "touch-down", "touch-move", "touch-up", "cancel",
            ]
            assert calls[0][1]["id"] != calls[1][1]["id"] == 2
            assert calls[0][1]["id"] == calls[2][1]["id"] == calls[3][1]["id"]
            assert not host.contacts
            host.request = request
            host.switch.set_active(True)
            assert host.views.get_visible_child_name() == "accessible"
            def action_named(name):
                return next(item for item in host.native.get_children()
                            if isinstance(item, Gtk.Button)
                            and item.get_accessible().get_name() == name)

            action_named("New task").clicked()
            for _ in range(8):
                host.request("tick")
            action_named("Task title").clicked()
            assert host.entry.get_visible()
            assert host.entry.get_accessible().get_name() == "Task title"
            host.entry.set_text("Accessibility smoke task")
            host.entry.emit("preedit-changed", "に")
            host.entry.emit("activate")
            assert host.entry.get_visible() and not (root / "tasks.json").exists()
            host.request("frame")
            assert host.preedit == "に" and host.entry.get_text() == "Accessibility smoke task"
            host.entry.emit("preedit-changed", "")
            host.entry.insert_text(" 日本語 🎵", len(host.entry.get_text()))
            action_named("Save").clicked()
            for _ in range(8):
                host.request("tick")
            assert "Accessibility smoke task 日本語 🎵" in (root / "tasks.json").read_text()
            assert not host.entry.get_visible()
            assert isinstance(host.window.get_focus(), Gtk.Button)
        finally:
            host.close()
            host.window.destroy()


if __name__ == "__main__":
    main(sys.argv[1])
