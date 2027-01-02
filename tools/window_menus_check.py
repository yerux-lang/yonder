#!/usr/bin/env python3
"""Drive tools/menus_demo.yx on a private Xvfb server: a menu bar with a submenu, a dropdown, the menu of a table row, the
menu of a right click and an alert dialog, by pointer, arrows and Escape. With `--wine` the demo is built for Windows and run under wine.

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
LEFT, RIGHT, DOWN = 0xFF51, 0xFF53, 0xFF54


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

        x11.settle(lambda: color(200, 20) != color(200, 31), "first frame")
        # where the border of a menu will be, before any is open
        bare = color(4, 100)

        def opened(what):
            x11.settle(lambda: color(4, 100) != bare, what + " is drawn")

        def closed(what):
            x11.settle(lambda: color(4, 100) == bare, what + " is gone")

        click(14, 16, "bar:open:File=")
        opened("the File menu")
        escape("bar:close=")
        closed("the File menu")
        # a press outside closes it and reaches nothing behind it
        click(14, 16, "bar:open:File=")
        click(300, 200, "bar:close=")
        closed("the File menu")
        click(14, 16, "bar:open:File=")
        click(28, 63, "new=")
        closed("the File menu")

        # the submenu is beside its entry: its first entry is at the same height
        click(14, 16, "bar:open:File=")
        click(28, 159, "more:open=")
        click(170, 159, "about=")
        closed("the File menu")
        click(14, 16, "bar:open:File=")
        for _ in range(3):
            screen.key(DOWN)
        screen.key(RIGHT)
        out.expect("more:open=")
        time.sleep(0.4)
        screen.key(LEFT)
        out.expect("more:close=")
        time.sleep(0.4)
        escape("bar:close=")
        closed("the File menu")

        # a right click opens a menu there
        screen.click(200, 80, 3)
        out.expect("body:context=25,5")
        time.sleep(0.4)
        escape("place:close=")
        screen.click(200, 80, 3)
        out.expect("body:context=25,5")
        time.sleep(0.4)
        click(240, 112, "refresh=")

        click(40, 48, "mode:open=")
        escape("mode:close=")
        click(40, 48, "mode:open=")
        click(30, 127, "mode=slow")

        click(294, 160, "table:menu:alpha=alpha")
        escape("row:close=")
        click(294, 160, "table:menu:alpha=alpha")
        click(270, 207, "open=alpha")

        click(20, 88, "ask=")
        # a dialog takes no press beside it; Escape cancels it
        screen.click(300, 200)
        time.sleep(0.4)
        escape("no=")
        click(20, 88, "ask=")
        click(232, 143, "no=")
        click(20, 88, "ask=")
        click(274, 143, "yes=")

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
