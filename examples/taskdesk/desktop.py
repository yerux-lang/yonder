#!/usr/bin/env python3
"""GTK window for the Yerux task desk."""

import argparse
import fcntl
import json
import os
from pathlib import Path
import subprocess
import time

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk


CELL_WIDTH = 8
CELL_HEIGHT = 16
WIDTH = 86 * CELL_WIDTH
HEIGHT = 28 * CELL_HEIGHT


class Desktop:
    def __init__(self, command, store):
        self.child = subprocess.Popen(
            [str(command), "--desk", str(store)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8",
        )
        self.window = Gtk.Window(title="Task Desk", resizable=False)
        self.window.connect("destroy", lambda unused: Gtk.main_quit() if Gtk.main_level() else None)
        self.window.connect("key-press-event", self.on_key)
        self.window.connect("focus-out-event", self.on_focus_out)

        self.pixbuf = None
        self.pressed = False
        self.rendering = False
        self.preedit = ""
        self.failed = False
        self.scroll_remainder = 0.0
        self.contacts = {}
        self.contact_id = 0
        self.touch_tap = None
        self.canvas = Gtk.EventBox()
        self.image = Gtk.Image()
        self.canvas.add(self.image)
        self.canvas.set_size_request(WIDTH, HEIGHT)
        self.canvas.set_can_focus(True)
        self.canvas.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK
            | Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.SCROLL_MASK
            | Gdk.EventMask.SMOOTH_SCROLL_MASK | Gdk.EventMask.TOUCH_MASK
        )
        self.canvas.connect("button-press-event", self.on_down)
        self.canvas.connect("button-release-event", self.on_up)
        self.canvas.connect("motion-notify-event", self.on_move)
        self.canvas.connect("scroll-event", self.on_scroll)
        self.canvas.connect("touch-event", self.on_touch)

        self.entry = Gtk.Entry(placeholder_text="Task title")
        self.entry.get_accessible().set_name("Task title")
        self.entry.set_no_show_all(True)
        self.entry.connect("changed", self.on_text)
        self.entry.connect("preedit-changed", self.on_preedit)
        self.entry.connect("activate", self.on_submit)
        self.status = Gtk.Label(xalign=0)
        self.status.set_margin_start(8)
        self.status.set_margin_end(8)
        self.status.set_line_wrap(True)
        self.status.set_max_width_chars(80)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.native = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.native.get_accessible().set_name("Task Desk controls")
        self.native_rows = []
        alternate = Gtk.ScrolledWindow()
        alternate.set_size_request(WIDTH, HEIGHT)
        alternate.add(self.native)
        self.views = Gtk.Stack()
        self.views.add_named(self.canvas, "canvas")
        self.views.add_named(alternate, "accessible")
        self.switch = Gtk.ToggleButton(label="Screen reader view")
        self.switch.connect("toggled", self.on_view)
        body.pack_start(self.switch, False, False, 0)
        body.pack_start(self.views, True, True, 0)
        body.pack_start(self.entry, False, False, 4)
        body.pack_start(self.status, False, False, 4)
        self.window.add(body)
        self.canvas.grab_focus()

    def request(self, op, **data):
        if self.failed:
            return
        data = {"op": op, "ms": time.monotonic_ns() // 1_000_000, **data}
        try:
            self.child.stdin.write(json.dumps(data, ensure_ascii=False) + "\n")
            self.child.stdin.flush()
            line = self.child.stdout.readline()
            if not line:
                raise RuntimeError("The Yerux process stopped.")
            response = json.loads(line)
            if "error" in response:
                raise RuntimeError(response["error"])
            if "svg" in response:
                self.update(response)
        except (OSError, ValueError, RuntimeError, GLib.Error) as error:
            self.failed = True
            self.status.set_text(str(error))
            self.entry.set_sensitive(False)

    def update(self, response):
        markup = response["svg"]
        loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
        loader.write(markup.encode("utf-8"))
        loader.close()
        self.pixbuf = loader.get_pixbuf()
        self.image.set_from_pixbuf(self.pixbuf)
        if self.status.get_text() != response["status"]:
            self.status.set_text(response["status"])
        self.update_native(response["semantics"])

        self.rendering = True
        try:
            if response["editing"]:
                was_visible = self.entry.get_visible()
                if not self.preedit and self.entry.get_text() != response["text"]:
                    self.entry.set_text(response["text"])
                    self.entry.set_position(-1)
                self.entry.show()
                if not was_visible:
                    self.entry.grab_focus()
            elif self.entry.get_visible():
                self.preedit = ""
                self.entry.reset_im_context()
                self.entry.hide()
                if self.switch.get_active():
                    first_action = next((widget for widget in self.native.get_children()
                                         if isinstance(widget, Gtk.Button)), self.switch)
                    first_action.grab_focus()
                else:
                    self.canvas.grab_focus()
        finally:
            self.rendering = False

    def on_view(self, button):
        self.views.set_visible_child_name("accessible" if button.get_active() else "canvas")
        if not button.get_active():
            self.canvas.grab_focus()

    def update_native(self, nodes):
        rows = [(item["id"], item["role"], item["label"], item["action"], item["selected"])
                for item in nodes if item["label"]]
        if rows == self.native_rows:
            return
        focused = self.window.get_focus()
        keep = getattr(focused, "semantic_id", None)
        for widget in self.native.get_children():
            self.native.remove(widget)
        for ident, role, label, action, selected in rows:
            if action:
                widget = Gtk.Button(label=label)
                widget.semantic_id = ident
                widget.connect("clicked", lambda _widget, key=ident: self.request("semantic", id=key))
                widget.get_accessible().set_description(role + (", selected" if selected else ""))
            else:
                widget = Gtk.Label(label=label, xalign=0)
            self.native.pack_start(widget, False, False, 0)
            widget.show()
            if keep == ident and action:
                widget.grab_focus()
        self.native_rows = rows

    def position(self, event):
        return {"x": int(event.x // CELL_WIDTH), "y": int(event.y // CELL_HEIGHT)}

    def on_down(self, _canvas, event):
        if event.button == 1 and event.type == Gdk.EventType.BUTTON_PRESS:
            self.pressed = True
            self.request("down", **self.position(event))
            return True
        return False

    def on_up(self, _canvas, event):
        if event.button == 1 and self.pressed:
            self.pressed = False
            self.request("up", **self.position(event))
            return True
        return False

    def on_move(self, _canvas, event):
        if self.pressed:
            self.request("move", **self.position(event))
        return False

    def on_touch(self, _canvas, event):
        sequence = event.get_event_sequence()
        position = self.position(event)
        point = (int(event.x), int(event.y))
        data = {**position, "px": point[0], "py": point[1]}
        if event.type == Gdk.EventType.TOUCH_BEGIN:
            if sequence in self.contacts:
                return True
            first = not self.contacts
            self.contact_id += 1
            self.contacts[sequence] = (self.contact_id, point)
            self.touch_tap = point if first else None
            self.request("touch-down", id=self.contact_id, first=first, **data)
        elif sequence in self.contacts:
            ident, previous = self.contacts[sequence]
            if self.touch_tap is not None:
                dx = point[0] - self.touch_tap[0]
                dy = point[1] - self.touch_tap[1]
                if dx * dx + dy * dy >= 36:
                    self.touch_tap = None
            if event.type == Gdk.EventType.TOUCH_UPDATE:
                if self.touch_tap is None and point != previous:
                    self.contacts[sequence] = (ident, point)
                    self.request("touch-move", id=ident, **data)
            elif event.type == Gdk.EventType.TOUCH_END:
                del self.contacts[sequence]
                tap = not self.contacts and self.touch_tap is not None
                if not tap and point != previous:
                    self.request("touch-move", id=ident, **data)
                self.request("touch-up", id=ident, **data)
                if tap:
                    self.request("down", **position)
                    self.request("up", **position)
                self.touch_tap = None
            elif event.type == Gdk.EventType.TOUCH_CANCEL:
                self.cancel_input()
        return True

    def on_scroll(self, _canvas, event):
        if event.direction == Gdk.ScrollDirection.SMOOTH:
            ok, _, dy = event.get_scroll_deltas()
            if not ok:
                return False
            self.scroll_remainder += dy * 2
            rows = int(self.scroll_remainder)
            self.scroll_remainder -= rows
        elif event.direction == Gdk.ScrollDirection.DOWN:
            rows = 2
        elif event.direction == Gdk.ScrollDirection.UP:
            rows = -2
        else:
            return False
        if rows:
            self.request("wheel", rows=rows, **self.position(event))
        return True

    def on_key(self, _window, event):
        key = Gdk.keyval_name(event.keyval)
        if self.entry.has_focus() and self.preedit:
            return False
        if self.switch.get_active() and key in ("Tab", "ISO_Left_Tab", "Return", "KP_Enter", "space"):
            return False
        if key in ("Tab", "ISO_Left_Tab"):
            self.request("focus", reverse=bool(event.state & Gdk.ModifierType.SHIFT_MASK))
        elif key == "Escape":
            self.request("back")
        elif key == "n" and event.state & Gdk.ModifierType.CONTROL_MASK:
            self.request("new")
        elif key in ("Return", "KP_Enter", "space") and not self.entry.has_focus():
            self.request("activate")
        else:
            return False
        return True

    def on_focus_out(self, _window, _event):
        self.cancel_input()
        return False

    def cancel_input(self):
        self.pressed = False
        self.contacts.clear()
        self.touch_tap = None
        self.request("cancel")

    def on_preedit(self, _entry, text):
        self.preedit = text

    def on_text(self, entry):
        if not self.rendering:
            self.request("text", value=entry.get_text())

    def on_submit(self, entry):
        if not self.preedit:
            self.request("submit", value=entry.get_text())

    def tick(self):
        self.request("tick")
        return not self.failed

    def run(self):
        try:
            self.window.show_all()
            self.request("frame")
            GLib.timeout_add(24, self.tick)
            Gtk.main()
        finally:
            self.close()

    def close(self):
        self.child.stdin.close()
        self.child.stdout.close()
        try:
            self.child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.child.kill()
            self.child.wait(timeout=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path, help="compiled Yerux taskdesk")
    data_home = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    parser.add_argument("--data", type=Path, default=data_home / "yonder-taskdesk" / "tasks.json")
    options = parser.parse_args()
    store = options.data.resolve()
    store.parent.mkdir(parents=True, exist_ok=True)
    with store.with_name(store.name + ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.exit(1, "Task Desk already has this file open.\n")
        Desktop(options.executable.resolve(), store).run()


if __name__ == "__main__":
    main()
