#!/usr/bin/env python3
"""Drive the window demo on a private Xvfb server with real X input and read the pixels back.

Usage: window_x11_check.py DEMO_BINARY DEVICE_BINARY [CLIPBOARD_BINARY [WINDOWS_BINARY]] [--shot FILE.ppm]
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


class SelectionEvent(C.Structure):
    _fields_ = [("type", C.c_int), ("serial", C.c_ulong), ("send_event", C.c_int), ("display", C.c_void_p),
                ("requestor", C.c_ulong), ("selection", C.c_ulong), ("target", C.c_ulong),
                ("property", C.c_ulong), ("time", C.c_ulong)]


class SelectionRequestEvent(C.Structure):
    _fields_ = [("type", C.c_int), ("serial", C.c_ulong), ("send_event", C.c_int), ("display", C.c_void_p),
                ("owner", C.c_ulong), ("requestor", C.c_ulong), ("selection", C.c_ulong),
                ("target", C.c_ulong), ("property", C.c_ulong), ("time", C.c_ulong)]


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
        "XCloseDisplay": (I, [P]), "XMoveWindow": (I, [P, U, I, I]),
        "XTranslateCoordinates": (I, [P, U, U, I, I, C.POINTER(I), C.POINTER(I), C.POINTER(U)]),
        "XCreateSimpleWindow": (U, [P, U, I, I, C.c_uint, C.c_uint, C.c_uint, U, U]),
        "XDestroyWindow": (I, [P, U]), "XFlush": (I, [P]), "XPending": (I, [P]),
        "XConnectionNumber": (I, [P]), "XNextEvent": (I, [P, C.c_void_p]),
        "XSetSelectionOwner": (I, [P, U, U, U]), "XGetSelectionOwner": (U, [P, U]),
        "XConvertSelection": (I, [P, U, U, U, U, U]),
        "XGetWindowProperty": (I, [P, U, U, C.c_long, C.c_long, I, U, C.POINTER(U), C.POINTER(I),
                                   C.POINTER(C.c_ulong), C.POINTER(C.c_ulong), C.POINTER(C.c_void_p)]),
        "XChangeProperty": (I, [P, U, U, U, I, I, C.c_void_p, I]),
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


def run(demo, display, shot, screen=None, command=(), resize=True):
    screen = screen or Screen(display)
    env = dict(os.environ, DISPLAY=display)
    env.pop("YONDER_DARK", None)
    child = subprocess.Popen([*command, demo], env=env, stdout=subprocess.PIPE)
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

        if resize:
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
        out.expect("closed count=%d name=ho level=10" % (3 if resize else 2))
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

        drop_files(screen, window, out,
                   b"# comment\r\nfile:///tmp/a%20file.txt\r\nhttp://example.com/x\r\nfile://host/tmp/%C3%B1\r\n",
                   ["drop 30,40 [/tmp/a file.txt", "/tmp/\u00f1]"])
        drop_files(screen, window, out, b"http://example.com/only\r\n", [])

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

        # 100 by 50 pixels in 400 by 300: four times as large, with bars of 50 above and below; the white pixel
        # is smoothed into the blue around it
        screen.press(ord("s"), True)
        screen.press(ord("s"), False)
        seen = {out.next(), out.next(), out.next()}
        assert seen == {"press s [s] repeat=false ", "release s ", "scaled 75,10"}, seen

        def scaled():
            pixel = screen.image(window, 400, 300)
            want = {(10, 10): (0, 255, 0), (10, 299): (0, 255, 0), (10, 150): (255, 0, 0),
                    (390, 150): (0, 0, 255), (10, 51): (255, 0, 0), (302, 92): (195, 195, 255)}
            return all(pixel(*at) == color for at, color in want.items())

        settle(scaled, "a scaled picture")

        screen.close_window(window)
        out.expect("closed")
        assert child.wait(timeout=10) == 0
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
        screen.x.XCloseDisplay(screen.d)


def several(demo, display):
    """Two undecorated windows showing parts of one picture, with no window manager."""
    screen = Screen(display)
    x, d = screen.x, screen.d
    screen.move(900, 700)
    child = subprocess.Popen([demo], env=dict(os.environ, DISPLAY=display), stdout=subprocess.PIPE)
    try:
        out = Lines(child.stdout)
        first = screen.find(b"Yonder windows A")
        second = screen.find(b"Yonder windows B")

        def expect(*wanted):
            missing = set(wanted)
            while missing:
                line = out.next(missing)
                missing.discard(line)

        def origin(window):
            left, top, child_window = C.c_int(), C.c_int(), C.c_ulong()
            x.XTranslateCoordinates(d, window, screen.root, 0, 0, C.byref(left), C.byref(top), C.byref(child_window))
            return left.value, top.value

        def shows(window, width, height, want):
            def check():
                pixel = screen.image(window, width, height)
                return all(pixel(*at) == color for at, color in want.items())
            settle(check, "%r in %d" % (want, window))

        expect("A drawn", "B drawn", "A at 40,60 40,60", "B at 400,300 400,300")
        assert origin(first) == (40, 60) and origin(second) == (400, 300), (origin(first), origin(second))

        kind, form, count, after, value = C.c_ulong(), C.c_int(), C.c_ulong(), C.c_ulong(), C.c_void_p()
        hints = x.XInternAtom(d, b"_MOTIF_WM_HINTS", 0)

        def frame(window):
            x.XGetWindowProperty(d, window, hints, 0, 5, 0, 0, C.byref(kind), C.byref(form), C.byref(count),
                                 C.byref(after), C.byref(value))
            assert kind.value == hints and form.value == 32 and count.value == 5, (kind.value, form.value, count.value)
            words = C.cast(value, C.POINTER(C.c_ulong))
            result = (words[0], words[2])
            x.XFree(value)
            return result

        assert frame(first) == (2, 0) and frame(second) == (2, 0)

        def icon(window, words):
            name, cardinal = x.XInternAtom(d, b"_NET_WM_ICON", 0), 6
            x.XGetWindowProperty(d, window, name, 0, words, 0, 0, C.byref(kind), C.byref(form), C.byref(count),
                                 C.byref(after), C.byref(value))
            assert kind.value == cardinal and form.value == 32 and after.value == 0, (kind.value, form.value)
            result = C.cast(value, C.POINTER(C.c_ulong))[:count.value]
            x.XFree(value)
            return [word & 0xFFFFFFFF for word in result]

        assert icon(first, 16) == [2, 2, 0xFFFF0000, 0x80FF0000, 0, 0xFF00FF00], icon(first, 16)
        assert icon(second, 65538) == [256, 256] + [0] * 65536

        red, green, blue, white, grey = (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255), (128, 128, 128)
        # pixel for pixel: the part starts at 50,50 of the picture, so the middle of the picture is at 100,50
        shows(first, 200, 150, {(0, 0): red, (99, 49): red, (100, 49): green, (99, 50): blue, (100, 50): white,
                                (199, 149): white})
        # twice as large
        shows(second, 100, 100, {(0, 0): red, (99, 0): green, (0, 99): blue, (99, 99): white, (47, 47): red,
                                 (52, 52): white})

        # each window gets its own input, and waking does not wait for the other one
        screen.click(410, 320)
        expect("B down 10,20")
        screen.click(45, 66)
        expect("A down 5,6")

        screen.press(ord("m"), True)
        screen.press(ord("m"), False)
        expect("A at 50,65 50,65")
        assert origin(first) == (50, 65) and origin(second) == (400, 300)

        # moved by another program
        x.XMoveWindow(d, second, 500, -20)
        x.XSync(d, 0)
        expect("B at 500,-20 500,-20")

        # keys go to the window under the pointer: A has moved, so has where it is
        screen.move(60, 80)
        screen.press(ord("p"), True)
        screen.press(ord("p"), False)
        expect("A patched 57,59")
        shows(first, 200, 150, {(0, 0): (0, 0, 0), (9, 9): (0, 0, 0), (11, 11): red, (100, 50): white})

        screen.press(ord("c"), True)
        screen.press(ord("c"), False)
        expect("A outside")
        shows(first, 200, 150, {(0, 0): grey, (99, 149): grey, (199, 74): grey, (100, 75): red, (199, 149): red})

        screen.press(ord("d"), True)
        screen.press(ord("d"), False)
        expect("A framed")
        x.XSync(d, 0)
        settle(lambda: frame(first) == (2, 1), "the frame asked back")
        screen.press(ord("u"), True)
        screen.press(ord("u"), False)
        expect("A bare")
        settle(lambda: frame(first) == (2, 0), "the frame taken away")

        screen.close_window(second)
        out.expect("closed")
        assert child.wait(timeout=10) == 0
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
        x.XCloseDisplay(d)


def selection_setup(screen):
    x, d = screen.x, screen.d
    return {
        "x": x, "d": d,
        "clipboard": x.XInternAtom(d, b"CLIPBOARD", 0),
        "utf8": x.XInternAtom(d, b"UTF8_STRING", 0),
        "targets": x.XInternAtom(d, b"TARGETS", 0),
        "property": x.XInternAtom(d, b"YONDER_TEST_CLIP", 0),
        "window": x.XCreateSimpleWindow(d, screen.root, 0, 0, 1, 1, 0, 0, 0),
    }


def read_selection(screen, target=None, timeout=10):
    info = selection_setup(screen)
    x, d = info["x"], info["d"]
    window = info["window"]
    property = info["property"]
    target = target or info["utf8"]
    x.XConvertSelection(d, info["clipboard"], target, property, window, 0)
    x.XFlush(d)
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        # the answer may already be in Xlib's queue, read along with another event: then the socket says nothing
        if not x.XPending(d):
            select.select([x.XConnectionNumber(d)], [], [], max(0, deadline - time.monotonic()))
            continue
        buf = C.create_string_buffer(192)
        x.XNextEvent(d, buf)
        if struct.unpack_from("<i", buf, 0)[0] != 31:
            continue
        event = C.cast(buf, C.POINTER(SelectionEvent)).contents
        if event.requestor != window or event.selection != info["clipboard"]:
            continue
        if event.property == 0:
            return None
        actual_type, actual_format = C.c_ulong(), C.c_int()
        count, after, value = C.c_ulong(), C.c_ulong(), C.c_void_p()
        status = x.XGetWindowProperty(d, window, event.property, 0, 262145, 1, 0, C.byref(actual_type),
                                      C.byref(actual_format), C.byref(count), C.byref(after), C.byref(value))
        assert status == 0, "XGetWindowProperty failed"
        try:
            if actual_type.value == 0 or count.value == 0:
                return b""
            if actual_format.value == 32:
                items = C.cast(value, C.POINTER(C.c_ulong))
                return [items[i] for i in range(count.value)]
            return C.string_at(value, count.value)
        finally:
            if value:
                x.XFree(value)
            x.XDestroyWindow(d, window)


def offer_selection(screen, payload, paste, done, timeout=20):
    """Own CLIPBOARD with `payload`, call `paste` and answer who asks for it until `done` has something to read."""
    info = selection_setup(screen)
    x, d, window = info["x"], info["d"], info["window"]
    x.XSetSelectionOwner(d, info["clipboard"], window, 0)
    x.XSync(d, 0)
    assert x.XGetSelectionOwner(d, info["clipboard"]) == window
    paste()
    deadline = time.monotonic() + timeout
    while not select.select([done], [], [], 0.005)[0]:
        assert time.monotonic() < deadline, "nobody pasted %r" % payload
        if not x.XPending(d):
            continue
        buf = C.create_string_buffer(192)
        x.XNextEvent(d, buf)
        if struct.unpack_from("<i", buf, 0)[0] != 30:
            continue
        request = C.cast(buf, C.POINTER(SelectionRequestEvent)).contents
        property = request.property or request.target
        if request.target == info["utf8"]:
            data = C.create_string_buffer(payload, len(payload))
            x.XChangeProperty(d, request.requestor, property, request.target, 8, 0, data, len(payload))
        elif request.target == info["targets"]:
            offered = (C.c_ulong * 2)(info["targets"], info["utf8"])
            x.XChangeProperty(d, request.requestor, property, 4, 32, 0, offered, 2)
        else:
            property = 0
        answer = C.create_string_buffer(192)
        reply = C.cast(answer, C.POINTER(SelectionEvent)).contents
        reply.type, reply.send_event, reply.display = 31, 1, d
        reply.requestor, reply.selection, reply.target = request.requestor, request.selection, request.target
        reply.property, reply.time = property, request.time
        x.XSendEvent(d, request.requestor, 0, 0, C.cast(answer, C.POINTER(Event)))
        x.XFlush(d)


def editing(demo, display, screen=None, command=(), outside=True):
    """The caret, the selection and the clipboard of a text field, with real keys and pointer."""
    screen = screen or Screen(display)
    env = dict(os.environ, DISPLAY=display)
    env.pop("YONDER_DARK", None)
    child = subprocess.Popen([*command, demo], env=env, stdout=subprocess.PIPE)
    shift, control, left, home, delete = 0xFFE1, 0xFFE3, 0xFF51, 0xFF50, 0xFFFF
    try:
        out = Lines(child.stdout)
        window = screen.find()
        settle(lambda: len({screen.image(window, 320, 240)(px, py)
                            for px in range(0, 320, 2) for py in range(0, 80, 2)}) > 3, "first frame")

        def field():
            at = screen.image(window, 320, 240)
            return [at(px, py) for px in range(0, 200) for py in range(64, 80)]

        screen.click(20, 72)
        for i, letter in enumerate("abcd"):
            screen.key(ord(letter))
            out.expect("name=" + "abcd"[:i + 1])
        plain = field()
        screen.key(left, shift)
        screen.key(left, shift)
        settle(lambda: field() != plain, "the selection drawn")
        screen.key(ord("x"), control)
        out.expect("name=ab")
        screen.key(ord("v"), control)
        out.expect("name=abcd")
        screen.key(ord("v"), control)
        out.expect("name=abcdcd")
        screen.key(home)
        screen.key(delete)
        out.expect("name=bcdcd")
        screen.key(ord("a"), control)
        screen.key(ord("c"), control)
        if outside:
            # what the program copied, read by another program
            deadline = time.monotonic() + 10
            while read_selection(screen) != b"bcdcd":
                assert time.monotonic() < deadline, "the copied text never reached the clipboard"
                time.sleep(0.1)
            # and the other way round
            offer_selection(screen, "de fuera: \u00f1".encode(), lambda: screen.key(ord("v"), control),
                            child.stdout.fileno())
            out.expect("name=de fuera: \u00f1")
        else:
            screen.key(0xFF57)  # End
            screen.key(ord("v"), control)
            out.expect("name=bcdcdbcdcd")
        # dragging selects: from the start of the field to past its end
        screen.move(9, 72)
        screen.button(1, 1)
        screen.move(150, 72)
        screen.button(1, 0)
        screen.key(ord("z"))
        out.expect("name=z")
        # a click puts the caret where it is made
        time.sleep(0.6)
        screen.click(9, 72)
        screen.key(ord("y"))
        out.expect("name=yz")
        screen.close_window(window)
        out.expect("closed count=0 name=yz level=0")
        assert child.wait(timeout=20) == 0
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
        screen.x.XCloseDisplay(screen.d)


def drop_files(screen, window, out, uris, expected):
    x, d = screen.x, screen.d
    x.XInternAtom.restype = C.c_ulong
    atom = {name: x.XInternAtom(d, name.encode(), 0) for name in (
        "XdndAware", "XdndEnter", "XdndPosition", "XdndStatus", "XdndDrop", "XdndFinished", "XdndSelection",
        "XdndActionCopy", "text/uri-list")}
    source = x.XCreateSimpleWindow(d, screen.root, 0, 0, 1, 1, 0, 0, 0)
    x.XSetSelectionOwner(d, atom["XdndSelection"], source, 0)

    def send(kind, *words):
        event = C.create_string_buffer(192)
        struct.pack_into("<i", event, 0, 33)
        struct.pack_into("<QQQi4x5q", event, 24, d, window, atom[kind], 32, *(list(words) + [0] * 5)[:5])
        x.XSendEvent(d, window, 0, 0, C.cast(event, C.POINTER(Event)))
        x.XFlush(d)

    def answer(kind):
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if not x.XPending(d):
                time.sleep(0.01)
                continue
            event = C.create_string_buffer(192)
            x.XNextEvent(d, event)
            event_type = struct.unpack_from("<i", event, 0)[0]
            if event_type == 30:
                request = C.cast(event, C.POINTER(SelectionRequestEvent)).contents
                data = C.create_string_buffer(uris, len(uris))
                x.XChangeProperty(d, request.requestor, request.property, request.target, 8, 0, data, len(uris))
                reply = C.create_string_buffer(192)
                answer_event = C.cast(reply, C.POINTER(SelectionEvent)).contents
                answer_event.type, answer_event.send_event, answer_event.display = 31, 1, d
                answer_event.requestor, answer_event.selection = request.requestor, request.selection
                answer_event.target, answer_event.property = request.target, request.property
                answer_event.time = request.time
                x.XSendEvent(d, request.requestor, 0, 0, C.cast(reply, C.POINTER(Event)))
                x.XFlush(d)
            elif event_type == 33 and struct.unpack_from("<Q", event, 40)[0] == atom[kind]:
                return struct.unpack_from("<5q", event, 56)
        raise AssertionError("no " + kind)

    origin_x, origin_y, child = C.c_int(), C.c_int(), C.c_ulong()
    x.XTranslateCoordinates(d, window, screen.root, 0, 0, C.byref(origin_x), C.byref(origin_y), C.byref(child))
    send("XdndEnter", source, 5 << 24, atom["text/uri-list"])
    send("XdndPosition", source, 0, ((origin_x.value + 30) << 16) | (origin_y.value + 40), 0, atom["XdndActionCopy"])
    status = answer("XdndStatus")
    assert status[0] == window and status[1] == 1 and status[4] == atom["XdndActionCopy"], status
    send("XdndDrop", source, 0, 0)
    finished = answer("XdndFinished")
    assert finished[1] == (1 if expected else 0), finished
    for line in expected:
        out.expect(line)
    x.XDestroyWindow(d, source)


def clipboard(demo, display):
    screen = Screen(display)
    x, d = screen.x, screen.d
    info = selection_setup(screen)
    x.XDestroyWindow(d, info["window"])
    clipboard, utf8, targets = info["clipboard"], info["utf8"], info["targets"]
    text = "portapapeles X11: ñandú, Ω, 🎉\nsegunda línea".encode()
    try:
        child = subprocess.Popen([demo, "serve", text.decode()], env=dict(os.environ, DISPLAY=display),
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            out = Lines(child.stdout)
            out.expect("ready")
            owner = x.XGetSelectionOwner(d, clipboard)
            assert owner, "the demo did not take the CLIPBOARD selection"
            assert read_selection(screen) == text, "the clipboard text did not survive a round trip"
            assert read_selection(screen) == text, "a second request failed"
            offered = read_selection(screen, target=targets)
            assert offered is not None and targets in offered and utf8 in offered, offered
            window = screen.find(b"Yonder clipboard demo")
            screen.close_window(window)
            out.expect("closed")
            assert child.wait(timeout=10) == 0
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
        settle(lambda: x.XGetSelectionOwner(d, clipboard) == 0, "the selection owner to clear")

        child = subprocess.Popen([demo, "roundtrip", text.decode()], env=dict(os.environ, DISPLAY=display),
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        got, err = child.communicate(timeout=20)
        assert child.returncode == 0, err
        assert got.decode().strip() == "text=" + text.decode(), (got, err)

        x.XSetSelectionOwner(d, clipboard, 0, 0)
        x.XFlush(d)
        child = subprocess.Popen([demo, "read"], env=dict(os.environ, DISPLAY=display),
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        got, err = child.communicate(timeout=20)
        assert child.returncode == 0 and got.decode().strip() == "text=", (got, err)

        owner_window = x.XCreateSimpleWindow(d, screen.root, 0, 0, 1, 1, 0, 0, 0)
        payload = "dueño externo: café 🚀".encode()
        x.XSetSelectionOwner(d, clipboard, owner_window, 0)
        x.XSync(d, 0)
        assert x.XGetSelectionOwner(d, clipboard) == owner_window
        child = subprocess.Popen([demo, "read"], env=dict(os.environ, DISPLAY=display),
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        deadline = time.monotonic() + 20
        while child.poll() is None and time.monotonic() < deadline:
            if not x.XPending(d):
                time.sleep(0.01)
                continue
            buf = C.create_string_buffer(192)
            x.XNextEvent(d, buf)
            if struct.unpack_from("<i", buf, 0)[0] != 30:
                continue
            request = C.cast(buf, C.POINTER(SelectionRequestEvent)).contents
            property = request.property or request.target
            if request.selection == clipboard and request.target == utf8:
                data = C.create_string_buffer(payload, len(payload))
                x.XChangeProperty(d, request.requestor, property, utf8, 8, 0, data, len(payload))
            else:
                property = 0
            answer = C.create_string_buffer(192)
            reply = C.cast(answer, C.POINTER(SelectionEvent)).contents
            reply.type, reply.send_event, reply.display = 31, 1, d
            reply.requestor, reply.selection, reply.target = request.requestor, request.selection, request.target
            reply.property, reply.time = property, request.time
            x.XSendEvent(d, request.requestor, 0, 0, C.cast(answer, C.POINTER(Event)))
            x.XFlush(d)
        got, err = child.communicate(timeout=20)
        assert child.returncode == 0 and got.decode().strip() == "text=" + payload.decode(), (got, err)
        x.XDestroyWindow(d, owner_window)

        owner_window = x.XCreateSimpleWindow(d, screen.root, 0, 0, 1, 1, 0, 0, 0)
        bad = b"bad \xff\xfe bytes"
        x.XSetSelectionOwner(d, clipboard, owner_window, 0)
        x.XSync(d, 0)
        child = subprocess.Popen([demo, "read"], env=dict(os.environ, DISPLAY=display),
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        deadline = time.monotonic() + 20
        while child.poll() is None and time.monotonic() < deadline:
            if not x.XPending(d):
                time.sleep(0.01)
                continue
            buf = C.create_string_buffer(192)
            x.XNextEvent(d, buf)
            if struct.unpack_from("<i", buf, 0)[0] != 30:
                continue
            request = C.cast(buf, C.POINTER(SelectionRequestEvent)).contents
            property = request.property or request.target
            if request.selection == clipboard and request.target == utf8:
                data = C.create_string_buffer(bad, len(bad))
                x.XChangeProperty(d, request.requestor, property, utf8, 8, 0, data, len(bad))
            else:
                property = 0
            answer = C.create_string_buffer(192)
            reply = C.cast(answer, C.POINTER(SelectionEvent)).contents
            reply.type, reply.send_event, reply.display = 31, 1, d
            reply.requestor, reply.selection, reply.target = request.requestor, request.selection, request.target
            reply.property, reply.time = property, request.time
            x.XSendEvent(d, request.requestor, 0, 0, C.cast(answer, C.POINTER(Event)))
            x.XFlush(d)
        got, err = child.communicate(timeout=20)
        assert child.returncode == 1 and b"UTF-8" in err, (got, err)
        x.XDestroyWindow(d, owner_window)

        child = subprocess.Popen([demo, "limit"], env=dict(os.environ, DISPLAY=display),
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        got, err = child.communicate(timeout=30)
        assert child.returncode == 0, err
        assert got.decode().splitlines() == ["exact=1048576", "over=refused"], (got, err)
    finally:
        screen.x.XCloseDisplay(screen.d)


def early(demo, display):
    """The first Expose survives a request that waits for its answer before the first poll."""
    done = subprocess.run([demo, "early"], env=dict(os.environ, DISPLAY=display), capture_output=True, timeout=20)
    assert (done.returncode, done.stdout) == (0, b"early drawn\nclosed\n"), (done.returncode, done.stdout, done.stderr)


def main():
    demo = os.path.abspath(sys.argv[1])
    device_demo = os.path.abspath(sys.argv[2])
    clipboard_demo = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else None
    windows_demo = os.path.abspath(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != "--shot" else None
    shot = sys.argv[sys.argv.index("--shot") + 1] if "--shot" in sys.argv else None
    # a private authority file, so the cookie handshake is exercised too
    handle, authority = tempfile.mkstemp()
    name, cookie = b"MIT-MAGIC-COOKIE-1", os.urandom(16)
    entry = struct.pack(">H", 0xFFFF) + b"".join(struct.pack(">H", len(v)) + v for v in (b"", b"", name, cookie))
    os.write(handle, entry)
    os.close(handle)
    os.environ["XAUTHORITY"] = authority
    read, write = os.pipe()
    # -noreset: the server would start over each time its last client leaves, as between two phases of this check, and
    # refuse whoever connects meanwhile
    server = subprocess.Popen([os.environ.get("XVFB", "Xvfb"), "-displayfd", str(write), "-screen", "0",
                               "1024x768x24", "-nolisten", "tcp", "-noreset", "-auth", authority], pass_fds=[write],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.close(write)
    try:
        assert select.select([read], [], [], 20)[0], "Xvfb did not start"
        number = os.read(read, 16).decode().strip()
        assert number, "Xvfb did not start"
        run(demo, ":" + number, shot)
        editing(demo, ":" + number)
        devices(device_demo, ":" + number)
        if clipboard_demo:
            clipboard(clipboard_demo, ":" + number)
        if windows_demo:
            several(windows_demo, ":" + number)
            early(windows_demo, ":" + number)
        refused(demo, ":" + number)
    finally:
        server.terminate()
        server.wait(timeout=10)
        os.unlink(authority)
    print("window check passed")


if __name__ == "__main__":
    main()
