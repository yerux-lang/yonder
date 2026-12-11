"""Send a drag through GTK and check the resulting vector path and pixels."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desktop import Editor, Gdk, Gtk, open_editor, stop_editor


def main(binary):
    assert Gtk.init_check()[0]
    child = open_editor(binary)
    try:
        editor = Editor(child)
        editor.show_all()
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        for signal, kind, x, y in [
            ("button-press-event", Gdk.EventType.BUTTON_PRESS, 20, 20),
            ("motion-notify-event", Gdk.EventType.MOTION_NOTIFY, 80, 20),
            ("button-release-event", Gdk.EventType.BUTTON_RELEASE, 80, 60),
        ]:
            event = Gdk.Event.new(kind)
            event.x, event.y = x, y
            if kind != Gdk.EventType.MOTION_NOTIFY:
                event.button = 1
            assert editor.board.emit(signal, event)
        assert b"M20 20 L80 20 L80 60" in editor.svg
        pixbuf = editor.pixbuf
        start = 20 * pixbuf.get_rowstride() + 50 * pixbuf.get_n_channels()
        assert pixbuf.get_pixels()[start:start + 3] == bytes.fromhex("146d79")
        editor.render("undo")
        assert b"M20 20" not in editor.svg
        editor.destroy()
    finally:
        stop_editor(child)


if __name__ == "__main__":
    main(sys.argv[1])
