#!/usr/bin/env python3
"""Drive the window demo built for Windows, under wine on a private Xvfb server, with the checks of
window_x11_check.py: real X input and the pixels read back, copy and paste through the Windows clipboard. Left out,
as without a window manager wine does not carry them across: resizing from outside (tools/win32_check.yx covers the
event) and the clipboard of X clients.

Usage: window_win32_check.py  (needs yerux, wine and Xvfb; it never touches the session's own DISPLAY)
"""
import ctypes as C
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
import window_x11_check as x11

TOOLS = os.path.dirname(os.path.abspath(__file__))


class Screen(x11.Screen):
    """Wine puts the window where it likes: pointer places are told from the window's corner."""

    origin = (0, 0)

    def find(self, title=x11.TITLE):
        deadline = time.monotonic() + 90
        while True:
            try:
                window = super().find(title)
                break
            except AssertionError:
                assert time.monotonic() < deadline, "the window never appeared"
        time.sleep(1)
        left, top, child = C.c_int(), C.c_int(), C.c_ulong()
        self.x.XTranslateCoordinates(self.d, window, self.root, 0, 0, C.byref(left), C.byref(top), C.byref(child))
        self.origin = (left.value, top.value)
        return window

    def move(self, px, py):
        super().move(px + self.origin[0], py + self.origin[1])
        time.sleep(0.05)


def build(out):
    """window_demo.yx with the one line that differs on Windows."""
    with open(os.path.join(TOOLS, "window_demo.yx")) as f:
        source = f.read()
    assert "\nimport window\n" in source
    path = os.path.join(TOOLS, "window_demo_win32.yx")
    with open(path, "w") as f:
        f.write(source.replace("\nimport window\n", "\nimport window_win32 as window\n"))
    try:
        subprocess.run(["yerux", "build", "--target", "windows", path, "-o", out], check=True,
                       cwd=os.path.dirname(TOOLS))
    finally:
        os.remove(path)


def main():
    wine = shutil.which("wine")
    assert wine, "wine is needed"
    with tempfile.TemporaryDirectory() as temp:
        demo = os.path.join(temp, "window-demo.exe")
        build(demo)
        read, write = os.pipe()
        # -noreset: the server would start over each time its last client leaves and refuse whoever connects meanwhile
        server = subprocess.Popen([os.environ.get("XVFB", "Xvfb"), "-displayfd", str(write), "-screen", "0",
                                   "1024x768x24", "-nolisten", "tcp", "-noreset"], pass_fds=[write],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.close(write)
        # a prefix of its own, so that no wine of the session is used or stopped
        os.environ.update(WINEPREFIX=os.path.join(temp, "prefix"), WINEDEBUG="-all",
                          WINEDLLOVERRIDES="mscoree,mshtml=")
        try:
            assert select.select([read], [], [], 20)[0], "Xvfb did not start"
            number = os.read(read, 16).decode().strip()
            assert number, "Xvfb did not start"
            display = ":" + number
            os.environ["DISPLAY"] = display
            os.environ.pop("WAYLAND_DISPLAY", None)
            subprocess.run([wine, "wineboot", "--init"], check=True, timeout=300,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            x11.run(demo, display, None, screen=Screen(display), command=[wine],
                    resize=False)
            x11.editing(demo, display, screen=Screen(display), command=[wine], outside=False)
        finally:
            subprocess.run(["wineserver", "-k"], check=False)
            server.terminate()
            server.wait(timeout=10)
    print("window_win32_check: ok")


if __name__ == "__main__":
    main()
