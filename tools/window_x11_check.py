#!/usr/bin/env python3
"""Drive the window demo on a private Xvfb server with real X input and read the pixels back.

Usage: window_x11_check.py DEMO_BINARY DEVICE_BINARY [--shot FILE.ppm]
Needs Xvfb (on PATH or named by $XVFB), libX11 and libXtst. It never touches the session's own DISPLAY.
"""
import ctypes as C
import os
import select
import struct
import subprocess
import sys
import tempfile
import time

TITLE = b"Yonder window demo"


class XImage(C.Structure):
    _fields_ = [("width", C.c_int), ("height", C.c_int), ("xoffset", C.c_int), ("format", C.c_int),
                ("data", C.c_void_p), ("byte_order", C.c_int), ("bitmap_unit", C.c_int),
                ("bitmap_bit_order", C.c_int), ("bitmap_pad", C.c_int), ("depth", C.c_int),
                ("bytes_per_line", C.c_int), ("bits_per_pixel", C.c_int)]


class ClientMessage(C.Structure):
    _fields_ = [("type", C.c_int), ("serial", C.c_ulong), ("send_event", C.c_int), ("display", C.c_void_p),
                ("window", C.c_ulong), ("message_type", C.c_ulong), ("format", C.c_int), ("data", C.c_long * 5)]


class Event(C.Union):
    _fields_ = [("client", ClientMessage), ("pad", C.c_long * 24)]


def load():
    x = C.CDLL("libX11.so.6")
    t = C.CDLL("libXtst.so.6")
    P, U, I = C.c_void_p, C.c_ulong, C.c_int
    signatures = {
        "XOpenDisplay": (P, [C.c_char_p]), "XDefaultRootWindow": (U, [P]), "XSync": (I, [P, I]),
        "XQueryTree": (I, [P, U, C.POINTER(U), C.POINTER(U), C.POINTER(C.POINTER(U)), C.POINTER(C.c_uint)]),
        "XFetchName": (I, [P, U, C.POINTER(C.c_char_p)]), "XFree": (I, [P]),
        "XGetImage": (C.POINTER(XImage), [P, U, I, I, C.c_uint, C.c_uint, U, I]),
        "XResizeWindow": (I, [P, U, C.c_uint, C.c_uint]), "XInternAtom": (U, [P, C.c_char_p, I]),
        "XSendEvent": (I, [P, U, I, C.c_long, C.POINTER(Event)]), "XKeysymToKeycode": (C.c_ubyte, [P, U]),
        "XCloseDisplay": (I, [P]),
    }
    for name, (result, arguments) in signatures.items():
        function = getattr(x, name)
        function.restype, function.argtypes = result, arguments
    t.XTestFakeMotionEvent.argtypes = [P, I, I, I, U]
    t.XTestFakeButtonEvent.argtypes = [P, C.c_uint, I, U]
    t.XTestFakeKeyEvent.argtypes = [P, C.c_uint, I, U]
    return x, t


class Screen:
    def __init__(self, name):
        self.x, self.t = load()
        self.d = self.x.XOpenDisplay(name.encode())
        assert self.d, "cannot open " + name
        self.root = self.x.XDefaultRootWindow(self.d)

    def find(self, title=TITLE):
        deadline = time.monotonic() + 10
        U = C.c_ulong
        while time.monotonic() < deadline:
            root, parent, children, count = U(), U(), C.POINTER(U)(), C.c_uint()
            self.x.XQueryTree(self.d, self.root, C.byref(root), C.byref(parent), C.byref(children), C.byref(count))
            for i in range(count.value):
                name = C.c_char_p()
                if self.x.XFetchName(self.d, children[i], C.byref(name)) and name.value == title:
                    return children[i]
            time.sleep(0.05)
        raise AssertionError("the window never appeared")

    def image(self, window, width, height):
        image = self.x.XGetImage(self.d, window, 0, 0, width, height, 0xFFFFFFFF, 2)
        assert image, "XGetImage failed"
        info = image.contents
        raw = C.string_at(info.data, info.bytes_per_line * info.height)
        rows = [raw[y * info.bytes_per_line:][:width * 4] for y in range(height)]
        return lambda px, py: (rows[py][px * 4 + 2], rows[py][px * 4 + 1], rows[py][px * 4])

    def move(self, px, py):
        self.t.XTestFakeMotionEvent(self.d, -1, px, py, 0)
        self.x.XSync(self.d, 0)

    def button(self, number, down):
        self.t.XTestFakeButtonEvent(self.d, number, down, 0)
        self.x.XSync(self.d, 0)

    def click(self, px, py, number=1):
        self.move(px, py)
        self.button(number, 1)
        self.button(number, 0)

    def press(self, sym, down):
        code = self.x.XKeysymToKeycode(self.d, sym)
        assert code, "keysym without keycode: %x" % sym
        self.t.XTestFakeKeyEvent(self.d, code, 1 if down else 0, 0)
        self.x.XSync(self.d, 0)

    def key(self, sym, *held):
        codes = [self.x.XKeysymToKeycode(self.d, s) for s in (*held, sym)]
        assert all(codes), "keysym without keycode: %x" % sym
        for code in codes:
            self.t.XTestFakeKeyEvent(self.d, code, 1, 0)
        for code in reversed(codes):
            self.t.XTestFakeKeyEvent(self.d, code, 0, 0)
        self.x.XSync(self.d, 0)

    def close_window(self, window):
        event = Event()
        event.client.type = 33
        event.client.window = window
        event.client.message_type = self.x.XInternAtom(self.d, b"WM_PROTOCOLS", 0)
        event.client.format = 32
        event.client.data[0] = self.x.XInternAtom(self.d, b"WM_DELETE_WINDOW", 0)
        self.x.XSendEvent(self.d, window, 0, 0, C.byref(event))
        self.x.XSync(self.d, 0)


class Lines:
    def __init__(self, stream):
        self.fd, self.pending = stream.fileno(), b""

    def expect(self, wanted):
        got = self.next(wanted)
        assert got == wanted, "expected %r, got %r" % (wanted, got)

    def next(self, wanted="a line"):
        deadline = time.monotonic() + 10
        while True:
            if b"\n" in self.pending:
                line, self.pending = self.pending.split(b"\n", 1)
                return line.decode()
            left = deadline - time.monotonic()
            assert left > 0 and select.select([self.fd], [], [], left)[0], "no output, expected %r" % wanted
            chunk = os.read(self.fd, 4096)
            assert chunk, "demo ended, expected %r" % wanted
            self.pending += chunk


def settle(check, what):
    deadline = time.monotonic() + 10
    while not check():
        assert time.monotonic() < deadline, "timed out: " + what
        time.sleep(0.05)


def refused(demo, display):
    env = dict(os.environ, DISPLAY=display, XAUTHORITY="/nonexistent")
    done = subprocess.run([demo], env=env, capture_output=True, timeout=20)
    assert done.returncode == 1 and b"refused" in done.stderr, done.stderr


def run(demo, display, shot):
    screen = Screen(display)
    env = dict(os.environ, DISPLAY=display)
    env.pop("YONDER_DARK", None)
    child = subprocess.Popen([demo], env=env, stdout=subprocess.PIPE)
    try:
        out = Lines(child.stdout)
        window = screen.find()

        def colors():
            at = screen.image(window, 320, 240)
            return {at(px, py) for px in range(0, 320, 2) for py in range(0, 80, 2)}

        settle(lambda: len(colors()) > 3, "first frame")
        before = screen.image(window, 320, 240)
        first = [before(px, py) for px in range(0, 80) for py in range(0, 16)]

        # the other buttons, the side wheel and lone modifiers are not for widgets: nothing reaches the state
        for button in (2, 3, 6, 7):
            screen.click(20, 40, number=button)
        screen.press(0xFFE1, True)
        screen.press(0xFFE1, False)

        screen.click(20, 40)
        out.expect("add=")
        settle(lambda: [screen.image(window, 320, 240)(px, py) for px in range(0, 80) for py in range(0, 16)] != first,
               "counter repaint")

        screen.click(20, 72)  # focus the field
        screen.key(ord("h"))
        out.expect("name=h")
        screen.key(ord("i"), 0xFFE1)  # Shift
        out.expect("name=hI")
        screen.key(0xFF08)  # Backspace
        out.expect("name=h")
        screen.key(ord("o"))
        out.expect("name=ho")
        screen.key(0xFF0D)  # Enter submits
        out.expect("name=ho")

        screen.click(84, 104)  # middle of the range
        out.expect("level=5")
        screen.key(0xFF53)  # Right
        out.expect("level=6")
        screen.move(84, 104)
        screen.button(1, 1)
        screen.move(160, 104)  # drag to the end
        out.expect("level=10")
        screen.button(1, 0)

        screen.click(40, 150, number=5)  # wheel down over the list
        out.expect("list=3")

        screen.key(ord("n"), 0xFFE3)  # Ctrl+N shortcut
        out.expect("add=")

        screen.x.XResizeWindow(screen.d, window, 480, 320)

        def resized():
            at = screen.image(window, 480, 320)
            return at(470, 310) == at(400, 10) != (0, 0, 0)

        settle(resized, "repaint after resize")
        screen.click(20, 40)
        out.expect("add=")
        if shot:
            time.sleep(0.3)
            at = screen.image(window, 480, 320)
            with open(shot, "wb") as f:
                f.write(b"P6 480 320 255\n" + bytes(c for py in range(320) for px in range(480) for c in at(px, py)))

        screen.close_window(window)
        out.expect("closed count=3 name=ho level=10")
        assert child.wait(timeout=10) == 0
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
        screen.x.XCloseDisplay(screen.d)


def devices(demo, display):
    screen = Screen(display)
    child = subprocess.Popen([demo], env=dict(os.environ, DISPLAY=display), stdout=subprocess.PIPE)
    try:
        out = Lines(child.stdout)
        window = screen.find(b"Yonder device demo")
        # the window of the run before has left the pointer somewhere
        screen.move(700, 500)
        out.expect("ready")

        screen.move(10, 20)  # no button held
        out.expect("move 10,20")
        for button in (1, 2, 3, 8, 9):
            screen.button(button, 1)
            screen.button(button, 0)
            out.expect("down %d 10,20 " % button)
            out.expect("up %d 10,20 " % button)
        for button, turn in ((4, "-3 0"), (5, "3 0"), (6, "0 -3"), (7, "0 3")):
            screen.button(button, 1)
            screen.button(button, 0)
            out.expect("wheel " + turn)

        screen.press(0xFFE1, True)
        out.expect("press ShiftLeft [] repeat=false ")
        screen.press(ord("a"), True)
        out.expect("press a [A] repeat=false S")
        screen.press(ord("a"), False)
        out.expect("release a S")
        screen.press(0xFFE1, False)
        out.expect("release ShiftLeft S")
        for sym, name, held in ((0xFFE4, "ControlRight", "C"), (0xFFE9, "AltLeft", "A"), (0xFFEB, "SuperLeft", "W")):
            screen.press(sym, True)
            out.expect("press %s [] repeat=false " % name)
            screen.press(sym, False)
            out.expect("release %s %s" % (name, held))

        # a key held down repeats as presses, with one release at the end
        screen.press(ord("b"), True)
        out.expect("press b [b] repeat=false ")
        out.expect("press b [b] repeat=true ")
        out.expect("press b [b] repeat=true ")
        screen.press(ord("b"), False)
        line = out.next()
        while line == "press b [b] repeat=true ":
            line = out.next()
        assert line == "release b ", line

        screen.press(ord("r"), True)
        screen.press(ord("r"), False)
        seen = {out.next(), out.next(), out.next()}
        assert seen == {"press r [r] repeat=false ", "release r ", "resize 400x300"}, seen
        settle(lambda: screen.image(window, 400, 300)(390, 290) == (0x33, 0x66, 0x99), "paint at the new size")

        screen.close_window(window)
        out.expect("closed")
        assert child.wait(timeout=10) == 0
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
        screen.x.XCloseDisplay(screen.d)


def main():
    demo = os.path.abspath(sys.argv[1])
    device_demo = os.path.abspath(sys.argv[2])
    shot = sys.argv[sys.argv.index("--shot") + 1] if "--shot" in sys.argv else None
    # a private authority file, so the cookie handshake is exercised too
    handle, authority = tempfile.mkstemp()
    name, cookie = b"MIT-MAGIC-COOKIE-1", os.urandom(16)
    entry = struct.pack(">H", 0xFFFF) + b"".join(struct.pack(">H", len(v)) + v for v in (b"", b"", name, cookie))
    os.write(handle, entry)
    os.close(handle)
    os.environ["XAUTHORITY"] = authority
    read, write = os.pipe()
    server = subprocess.Popen([os.environ.get("XVFB", "Xvfb"), "-displayfd", str(write), "-screen", "0",
                               "1024x768x24", "-nolisten", "tcp", "-auth", authority], pass_fds=[write],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.close(write)
    try:
        assert select.select([read], [], [], 20)[0], "Xvfb did not start"
        number = os.read(read, 16).decode().strip()
        assert number, "Xvfb did not start"
        run(demo, ":" + number, shot)
        devices(device_demo, ":" + number)
        refused(demo, ":" + number)
    finally:
        server.terminate()
        server.wait(timeout=10)
        os.unlink(authority)
    print("window check passed")


if __name__ == "__main__":
    main()
