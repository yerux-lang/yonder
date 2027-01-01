#!/usr/bin/env python3
"""Drive tools/menus_demo.yx on a private Xvfb server: a menu bar, a dropdown, the menu of a table row and an alert
dialog, by pointer and with Escape. With `--wine` the demo is built for Windows and run under wine.

Usage: window_menus_check.py DEMO          the demo built for Linux
       window_menus_check.py --wine        (needs yerux and wine)
"""
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
import window_win32_check as win32
import window_x11_check as x11

TITLE = b"Yonder menus demo"
ESCAPE = 0xFF1B


def run(demo, screen, env, command):
    child = subprocess.Popen([*command, demo], env=env, stdout=subprocess.PIPE)
    try:
        out = x11.Lines(child.stdout)
        window = screen.find(TITLE)

        def color(px, py):
            return screen.image(window, 320, 240)(px, py)

        def click(px, py, *said):
            screen.click(px, py)
            for line in said:
                out.expect(line)
            time.sleep(0.4)

        def escape(said):
            screen.key(ESCAPE)
            out.expect(said)
            time.sleep(0.4)

        x11.settle(lambda: color(2, 24) != color(2, 40), "first frame")
        # where a menu will be, before any is open
        bare = color(4, 40)

        def opened(what):
            x11.settle(lambda: color(4, 40) != bare, what + " is drawn")

        def closed(what):
            x11.settle(lambda: color(4, 40) == bare, what + " is gone")

        click(14, 8, "bar:open:File=")
        opened("the File menu")
        escape("bar:close=")
        closed("the File menu")
        # a press outside closes it and reaches nothing behind it
        click(14, 8, "bar:open:File=")
        click(300, 200, "bar:close=")
        closed("the File menu")
        click(14, 8, "bar:open:File=")
        click(30, 39, "new=")
        closed("the File menu")

        click(40, 24, "mode:open=")
        escape("mode:close=")
        click(40, 24, "mode:open=")
        click(30, 71, "mode=slow")

        click(294, 104, "table:menu:alpha=alpha")
        escape("row:close=")
        click(294, 104, "table:menu:alpha=alpha")
        click(270, 135, "open=alpha")

        click(20, 56, "ask=")
        # a dialog takes no press beside it, and Escape leaves it: it wants an answer
        screen.click(300, 200)
        screen.key(ESCAPE)
        time.sleep(0.4)
        click(128, 151, "no=")
        click(20, 56, "ask=")
        click(178, 151, "yes=")

        screen.close_window(window)
        out.expect("closed done=1 mode=slow")
        assert child.wait(timeout=10) == 0
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
        screen.x.XCloseDisplay(screen.d)


def build_windows(out):
    with open(os.path.join(win32.TOOLS, "menus_demo.yx")) as f:
        source = f.read()
    assert "\nimport window\n" in source
    path = os.path.join(win32.TOOLS, "menus_demo_win32.yx")
    with open(path, "w") as f:
        f.write(source.replace("\nimport window\n", "\nimport window_win32 as window\n"))
    try:
        subprocess.run(["yerux", "build", "--target", "windows", path, "-o", out], check=True,
                       cwd=os.path.dirname(win32.TOOLS))
    finally:
        os.remove(path)


def main():
    windows = sys.argv[1:] == ["--wine"]
    assert windows or len(sys.argv) == 2, __doc__
    with tempfile.TemporaryDirectory() as temp:
        demo, command = (None, ()) if windows else (os.path.abspath(sys.argv[1]), ())
        if windows:
            wine = shutil.which("wine")
            assert wine, "wine is needed"
            demo, command = os.path.join(temp, "menus-demo.exe"), (wine,)
            build_windows(demo)
        read, write = os.pipe()
        server = subprocess.Popen([os.environ.get("XVFB", "Xvfb"), "-displayfd", str(write), "-screen", "0",
                                   "1024x768x24", "-nolisten", "tcp", "-noreset"], pass_fds=[write],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.close(write)
        try:
            assert select.select([read], [], [], 20)[0], "Xvfb did not start"
            number = os.read(read, 16).decode().strip()
            assert number, "Xvfb did not start"
            display = ":" + number
            env = dict(os.environ, DISPLAY=display)
            env.pop("WAYLAND_DISPLAY", None)
            env.pop("YONDER_DARK", None)
            if windows:
                env.update(WINEPREFIX=os.path.join(temp, "prefix"), WINEDEBUG="-all",
                           WINEDLLOVERRIDES="mscoree,mshtml=")
                subprocess.run([command[0], "wineboot", "--init"], env=env, check=True, timeout=300,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            screen = (win32.Screen if windows else x11.Screen)(display)
            run(demo, screen, env, command)
        finally:
            if windows:
                subprocess.run(["wineserver", "-k"], env=dict(os.environ, WINEPREFIX=os.path.join(temp, "prefix")),
                               check=False)
            server.terminate()
            server.wait(timeout=10)
    print("window_menus_check: ok" + (" (wine)" if windows else ""))


if __name__ == "__main__":
    main()
