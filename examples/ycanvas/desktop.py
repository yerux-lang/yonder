"""GTK pointer and file dialog adapter for the native Ycanvas editor."""
from pathlib import Path
import subprocess
import sys

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, Gtk


class Editor(Gtk.Window):
    def __init__(self, process):
        super().__init__(title="Ycanvas")
        self.process = process
        self.set_border_width(12)
        layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.add(layout)
        tools = Gtk.Box(spacing=6)
        layout.pack_start(tools, False, False, 0)
        for label, command in (
            ("Teal", "ink 0"), ("Copper", "ink 1"), ("Indigo", "ink 2"),
            ("Undo", "undo"), ("Redo", "redo"), ("Clear", "clear"),
        ):
            button = Gtk.Button(label=label)
            button.connect("clicked", lambda _button, cmd=command: self.render(cmd))
            tools.pack_start(button, False, False, 0)
        save = Gtk.Button(label="Save SVG")
        save.connect("clicked", self.save)
        tools.pack_end(save, False, False, 0)

        self.board = Gtk.EventBox()
        self.image = Gtk.Image()
        self.board.add(self.image)
        self.board.set_size_request(320, 192)
        self.board.get_accessible().set_name("Drawing canvas")
        self.board.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK
            | Gdk.EventMask.POINTER_MOTION_MASK
        )
        self.board.connect("button-press-event", self.press)
        self.board.connect("motion-notify-event", self.move)
        self.board.connect("button-release-event", self.release)
        self.board.connect("grab-broken-event", self.cancel)
        viewport = Gtk.Box()
        viewport.pack_start(self.board, False, False, 0)
        layout.pack_start(viewport, False, False, 0)
        self.drawing = False
        self.render("show")

    def render(self, command):
        self.process.stdin.write(command + "\n")
        self.process.stdin.flush()
        parts = []
        for line in self.process.stdout:
            parts.append(line)
            if line == "</svg>\n":
                break
        else:
            raise RuntimeError("Ycanvas stopped before completing its SVG frame")
        self.svg = "".join(parts).encode()
        loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
        loader.write(self.svg)
        loader.close()
        self.pixbuf = loader.get_pixbuf()
        self.image.set_from_pixbuf(self.pixbuf)

    def press(self, _area, event):
        if event.button != 1 or self.drawing:
            return False
        self.drawing = True
        self.render(f"down {int(event.x)} {int(event.y)}")
        return True

    def move(self, _area, event):
        if not self.drawing:
            return False
        self.render(f"move {int(event.x)} {int(event.y)}")
        return True

    def release(self, _area, event):
        if event.button != 1 or not self.drawing:
            return False
        self.drawing = False
        self.render(f"up {int(event.x)} {int(event.y)}")
        return True

    def cancel(self, _area, _event):
        if self.drawing:
            self.drawing = False
            self.render("cancel")
        return False

    def save(self, _button):
        dialog = Gtk.FileChooserNative.new(
            "Save drawing", self, Gtk.FileChooserAction.SAVE, "Save", "Cancel"
        )
        dialog.set_current_name("drawing.svg")
        dialog.set_do_overwrite_confirmation(True)
        try:
            if dialog.run() == Gtk.ResponseType.ACCEPT:
                Path(dialog.get_filename()).write_bytes(self.svg)
        except OSError as error:
            message = Gtk.MessageDialog(
                transient_for=self, modal=True, message_type=Gtk.MessageType.ERROR,
                buttons=Gtk.ButtonsType.CLOSE, text=str(error),
            )
            message.run()
            message.destroy()
        finally:
            dialog.destroy()


def open_editor(binary):
    return subprocess.Popen(
        [binary, "--desktop-protocol"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        text=True, encoding="utf-8",
    )


def stop_editor(process):
    if process.poll() is None:
        try:
            process.stdin.write("quit\n")
            process.stdin.flush()
            process.wait(timeout=2)
        except (BrokenPipeError, subprocess.TimeoutExpired):
            process.terminate()
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
    process.stdin.close()
    process.stdout.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: /usr/bin/python3 desktop.py /path/to/ycanvas")
    child = open_editor(sys.argv[1])
    try:
        window = Editor(child)
        window.connect("destroy", Gtk.main_quit)
        window.show_all()
        Gtk.main()
    finally:
        stop_editor(child)
