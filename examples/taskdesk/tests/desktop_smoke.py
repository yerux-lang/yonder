"""Exercise the GTK desktop and inspect the accessibility objects it exposes."""

import shlex
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desktop import Desktop, Gtk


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
            host.switch.set_active(True)
            assert host.views.get_visible_child_name() == "accessible"
            action = next(item for item in host.native.get_children()
                          if isinstance(item, Gtk.Button) and item.get_accessible().get_name() == "New task")
            action.clicked()
            for _ in range(8):
                host.request("tick")
            assert any(isinstance(item, Gtk.Button) and item.get_accessible().get_name() == "Save"
                       for item in host.native.get_children())
        finally:
            host.close()
            host.window.destroy()


if __name__ == "__main__":
    main(sys.argv[1])
