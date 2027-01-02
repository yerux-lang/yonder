# Windows on the desktop

`yonder.window` runs a `StatefulWidget` in a window on Linux, `yonder.window_win32` on Windows,
`yonder.window_android` on Android and, experimental, `yonder.window_macos` on macOS ([MACOS](MACOS.md)) and
`yonder.window_web` [in a web page](#in-a-web-page-experimental). The frame is the
same scene the text and SVG outputs show, drawn into pixels by Yolk and sent to the X server or to Windows. Wayland
sessions work through XWayland.

```yerux
import yonder.window

var config = window.options("Counter", 320, 240)
config.dark = false
let bound = config.chords.bind("Ctrl+N", "add")
match window.run(state, config) {
  Ok(frames) => {}                      // the window was closed
  Err(reason) => { print(reason) }      // no display, refused or lost connection
}
```

On Windows the program is the same but for the import, which needs Yerux 3.17.0 or newer:

```yerux
import yonder.window_win32 as window
```

`window_win32` has `options` and `run`; what else a program uses of `yonder.window`, such as `host`, needs
`import yonder.window` too, under its own name or as the only import of a headless part. There is no single import
for both systems: the language has no way to choose a module by target.

One widget cell is 8 by 16 pixels. Resizing the window resizes the viewport.

| Input | Effect |
| --- | --- |
| Left button press, drag, release | taps, ranges and drag scrolling |
| Wheel | scrolls the list under the pointer |
| Tab, Shift+Tab | moves keyboard focus, shown by an outline |
| Enter, Space | activates the focused button |
| Arrow keys | adjust the focused range |
| Typing, Backspace, Delete, Enter in a field | emit change and submit events; typing replaces the selection, else it goes in at the caret |
| Left, Right, Home, End in a field | move the caret; with Shift they select |
| Press and drag in a field | places the caret and selects |
| Ctrl+A, Ctrl+C, Ctrl+X, Ctrl+V in a field | select all, copy, cut and paste through the clipboard of the system |
| Escape | closes an open menu, popover or dialog, else pops the navigator |
| Chords in `config.chords` | press their action, also in place of the field keys above; in a focused field, plain characters are typed instead |
| Close button of the window | ends `run` |

A field focused with the keyboard has the caret at the end. When the state changes the text of the focused field,
the caret and the selection stay if the length in bytes is the same, else the caret goes to the end. A text longer
than its field scrolls to keep the caret in sight. Pasted line breaks and tabs become spaces and other control
characters are left out. An `entry_pane` has no caret from `window`: it gets the text typed, as before.

With a finger (`Options.touch`) there are no chords: held still on a field for half a second, it selects the word under
it and opens a menu above the field (below it when there is no room) with Cut, Copy, Paste and Select all. Cut and Copy
show when something is selected; past the end of the text only the caret is placed, to paste there. A press anywhere
else, a key or a scroll closes the menu.

On X11 copied text is offered to other programs while the window lives.

`yonder.window` needs a local display: `DISPLAY` of the form `:0` or `unix:0`, with the `MIT-MAGIC-COOKIE-1`
authority from `XAUTHORITY` or `~/.Xauthority`. Only programs that import it contain it, so headless programs and
tests build for every target as before; a program that runs `window.run` works on Linux only, and one that imports
`window_win32` builds for Windows only.

## Other writings

The font of Yonder has Latin letters and common punctuation. For any other character a window looks for a font of the
system, once for each kind of writing and only when a text shows it: Arial or Segoe UI on Windows and Liberation or
DejaVu on Linux for Cyrillic and Greek; Microsoft YaHei, SimSun or SimHei and Droid Sans Fallback or WenQuanYi for
Chinese; MS Gothic for Japanese and Malgun Gothic for Korean. Only TrueType fonts and collections can be read: a
system whose only Chinese font has PostScript outlines, such as Noto Sans CJK, still shows boxes. A large Chinese
font takes some 20 MiB of memory. A program with its own loop and font calls `window.cover(host, face, have)`, and one
that draws text itself `typeface.cover(face, have, text)`.

## In a web page (experimental)

`yonder.window_web` is `window.run` in a browser: the same scene, options and loop, painted into a canvas. A program
writes `import window_web as window`; `tools/web_build.sh` does that and builds the page with a yerux that has
`--target wasm32-web`:

```bash
YERUX_LOADER=../yerux/tools/wasm/yerux.mjs tools/web_build.sh tools/window_demo.yx /tmp/site
python3 web/serve.py /tmp/site
node tools/web_check.mjs /tmp/site   # drives it in a headless Chromium
```

The module runs in a worker, which waits for input in the loop as a desktop program does, and the page paints what it
sends. That needs memory shared between the two, so the server has to answer with `Cross-Origin-Opener-Policy:
same-origin` and `Cross-Origin-Embedder-Policy: require-corp`; `web/serve.py` does. What the program prints goes to the
console and under the canvas.

A page has no fonts of the system: Cyrillic, Greek and the writings of Asia show as boxes.

The canvas has the size of the options. Ctrl and Command are the same modifier; Ctrl+V pastes what the browser gives,
and copying writes to the browser's clipboard where it allows it. Not there yet: composed input and on-screen keyboards
(a canvas is not a text field), accessibility, touch gestures, and screens denser than one pixel to a pixel.

## Own event loop

`window.host(state, config)` is the same scene without a display: feed it `input.Input` values with `handle`, call
`tick`, and draw with `render`. For the clipboard,
call `set_clipboard` before handling an input for which `wants_clipboard` is true, and after each input take what
was copied with `take_copied`. `window.run_on` is the loop of `run` for a window that implements `window.Backend`;
`window.from_device` turns the events of `poll_devices` into the input of a scene. To draw only what changed, keep the picture with `window.retain` and bring it up to
date with `window.repaint`: its `damage` lists the rectangles, in cells, to send again. `yonder.x11` opens the window
itself (`open`, `poll`, `poll_devices`, `resize`, `present`, `present_area`).

## Devices and size

A program that draws its own content and passes input on, such as a remote desktop or an emulator, opens the window
with `x11.open` and reads it with `poll_devices` instead of `poll`:

```yerux
import input
import x11

var screen = x11.open("Machine", 640, 480)?
while true {
  let events = screen.poll_devices(16)?
  for i in 0..events.len() {
    let event = events.at(i)
    match event.action {
      input.Action.KeyDown => {}       // event.key, event.code, event.text, event.repeat
      input.Action.KeyUp => {}
      input.Action.PointerDown => {}   // event.button: 1 left, 2 middle, 3 right, 8 back, 9 forward
      input.Action.Wheel => {}         // event.rows, event.columns (the side wheel)
      _ => {}
    }
  }
}
```

It reports every mouse button, both wheels, moves with no button held, and the press and release of every key,
modifiers included (`ShiftLeft`, `ControlRight`, `AltGr`, `SuperLeft`, ..). `key` names the physical key with no
modifiers and `code` is its X key code; a held key gives presses with `repeat` set and one release. A window is read
with one of the two calls, not both: `poll`, and so `window.run`, is unchanged and sees only the left button and the
vertical wheel. The releases of keys held when the window loses the focus may not arrive, so treat `FocusLost` as
releasing them all. The keyboard is not grabbed: chords the window manager takes, such as Alt+Tab, do not arrive.

`screen.resize(width, height)` asks for another size without opening the window again. The size the window gets
arrives as a `Resize` event (a window manager may choose another one); `present` uses the old size until then.

## Scaling

`present` draws a surface pixel for pixel. A program with a picture of its own size, such as the screen of another
machine, draws it with `present_scaled(picture, under)`: as large as the window holds it with its proportions, centred
and smoothed, the bars in the color `under`. `present_scaled_area(picture, under, x, y, w, h)` sends only what a change
of that rectangle of the picture alters, and `surface_point(picture, x, y)` gives the pixel of the picture under a point
of the window, the nearest edge for a point on the bars. Draw whole again after a `Resize`. `yonder.fit` has the same
arithmetic on its own. `yonder.win32` has the three methods too.

## Frames, places and parts

A program that shows windows of another system, each with its own title bar in the picture, opens one window for
each with `open_bare`, puts it where it belongs and paints its part of the picture:

```yerux
var app = x11.open_bare("Editor", 640, 400)?        // no title bar, no border
app.move_to(120, 80)?                               // the screen pixel of the top left corner of its inside
app.present_crop(screen, 0x000000, (120, 80, 640, 400))?
```

A `FocusGained` event says which of the windows has the keyboard, `activate()` asks the window manager to raise one
and give it the keyboard, and `set_class(instance, class)` sets the `WM_CLASS` that task bars group windows by (a new
window has its title there). The last two are `yonder.x11` only.

`set_icon(surface)` gives a window its icon, for the task bar and the window switcher, on X11 (`_NET_WM_ICON`) and on
Windows. The surface has 1 to 256 pixels a side, 32 or 64 square being usual; the system scales it, and the
transparency is kept. Each window has its own. Without a window of `x11.open` or `win32.open` there is no way to set
it: `window.run` opens its window itself.

```yerux
let icon = yolk.load_png("icon.png")?
app.set_icon(icon)?
```

`set_decorated(false)` and `set_decorated(true)` hide and show the frame of an open window. On X11 it is the
`_MOTIF_WM_HINTS` request, which most window managers follow and none is obliged to.

`move_to(x, y)` asks for a place; both numbers may be negative. A window manager may choose another one, for example
to keep a window on the screen. `poll_devices` reports `input.Action.Move` with the `x`, `y` of the inside of the
window each time they differ from the last reported ones, whoever moved it: a program that moves its own windows
must expect its own moves back. `position()` is the last place heard. To follow a drag while moving the window, use `screen_x`, `screen_y` of the pointer events
(`yonder.x11`): `x`, `y` are told from the window's corner, which is moving. On X11 it is 0, 0 until the first `Move`; a
window manager that places the window sends one. On Windows it is known from `open`. `poll` reports no moves.

`present_crop(picture, under, (left, top, width, height))` shows that part of the picture as the whole window: pixel
for pixel when the window has its size, else as large as it fits with its proportions, centred, smoothed without
mixing in what is outside the part. Where the part reaches outside the picture the window takes `under`.
`present_crop_area(picture, under, part, x, y, w, h)` takes a changed rectangle of the picture and sends only what
it alters in the window, nothing when it does not touch the part, so one damaged rectangle can be given to every
window. `crop_point(part, x, y)` is the pixel of the picture under a point of the window.

## Several windows

`x11.open` can be called once per window; each has its own connection. To sleep until any of them has something,
take `watch()` of each and give the list to `x11.wait`, which returns the places in the list of those to read:

```yerux
var watches = List<input.Watch>.new()
watches.push(first.watch())
watches.push(second.watch())
watches.push(input.watch(socket))          // any other descriptor of the program; on Windows, a socket
let ready = x11.wait(watches, 1000)?       // none after a second; -1 waits without limit
for i in 0..ready.len() {
  if ready.at(i) == 0 {
    for event in first.poll_devices(0)? {
      // ..
    }
  }
}
```

Take `watch()` again before every wait: it knows about events the window has already read and not handed over. A
window reported ready may give no events, for example after an event that means nothing to the program.
`win32.wait` is the same call for windows of one thread; it cannot watch descriptors.

## Clipboard

`x11.Window` moves UTF-8 text through the X11 `CLIPBOARD` selection, up to 1 MiB:

```yerux
screen.set_clipboard("Hola, ñandú")?   // owns CLIPBOARD while the window lives
let copied = screen.clipboard()?        // "" when there is no owner or no text
```

A program with nothing to show opens `x11.open_hidden()`, a window that is never mapped, and calls `poll_devices` on it
to answer those who paste.

`set_clipboard` refuses text over 1 MiB. While the window owns the selection it answers `SelectionRequest` events
from other programs as its events are read (`poll` or `poll_devices`), offering `UTF8_STRING` and `TARGETS`; large
transfers use the `BIG-REQUESTS` extension when the display supports it. `clipboard` reads the current selection,
waiting up to two seconds for its owner; it returns an empty string when there is no owner, an error when the owner
does not answer, offers no UTF-8 text or the text exceeds 1 MiB. Another program taking the selection releases this
window's ownership.

## Windows of the programs you start

Windows keeps the window of a program started by another behind it. A launcher calls `win32.allow_foreground()` just
before it starts one.

## Dropped files

```yerux
screen.accept_files()?            // once, after opening
for event in screen.poll_devices(16)? {
  // a Drop: `x`, `y` say where, `text` holds the absolute paths, one per line
}
```

Files dragged from a file manager (the XDND protocol) arrive as `input.Action.Drop`. Only local `file:` entries are
reported: other schemes, bad escapes, names with a line break and names that are not UTF-8 are left out. `poll` does
not report drops.

## On Windows

`yonder.win32` is the same window over user32 and gdi32: `open`, `open_bare`, `present`, `present_area`,
`present_crop`, `poll_devices`, `resize`, `move_to`, `set_decorated`, `wait`, `set_title` and `set_icon`, with the same `input.DeviceEvent` values, so a program picks the module for its system and the rest of
its code is shared. `code` is the X key code of the physical key on both, and `key` the same names (the X module calls
the right Alt key of some layouts `AltGr`; here it is `AltRight`, and AltGr also reports Control, as Windows sends it).
A program that imports it builds for Windows only, with Yerux 3.17.0 or newer, which has callbacks on Windows and
`std.callback`.

While a border or the title bar is dragged, Windows runs a loop of its own. The window's procedure, a Yerux function,
draws from inside it: `window.run` shows the scene at each new size and keeps its timers going, and a program with its
own loop uses `poll_live` instead of `poll_devices`. Where Windows drags only an outline (the setting "show window
contents while dragging" off, as Windows Server has it), the new size is drawn when the button is released.

A program built for Windows is a console program: started from a shortcut, Win+R or Explorer it gets an empty console
window beside its own. `leave_console`, called before a window is opened, starts the program again without one and
returns `true`, for the caller to end. The console of a terminal is left alone. The first console still shows for a
moment; build with `yerux build --target windows --detached-console` and Windows 11 24H2 and Server 2025 make none, in
which case `leave_console` starts the program again too, so that what it runs does not open consoles of its own.

`clipboard`, `set_clipboard` and `accept_files` are there too, with the same limit of 1 MiB. Lines of clipboard text end
in "\n" for the program and go to Windows as "\r\n". `Drop` text holds paths as Windows writes them (`C:\...`). A
program run as administrator gets no drops from programs that are not.

- Widgets run with `window_win32.run`, over `open` and `poll_devices`. Text from AltGr is typed; dead keys compose as
  Windows does; input methods that send characters without a key press type nothing.
- While the user drags a border or the title bar, Windows runs its own loop: `poll_devices` returns when the button is
  released. A drag therefore gives one `Move`, at its end.
- A window made with `open_bare` starts at 100, 100. Minimising it reports no `Move`.
- Closing the window (its button, Alt+F4) only reports `Close`; the window goes when it is dropped.
- The keyboard is not grabbed, so Alt+Tab and the Windows key combinations do not arrive.

## On Android

A program that uses `window.run` imports `window_android` instead, and builds for `android-arm64` with a yerux that has
that target, and `extern` functions declared `= *`:

```yerux
import window_android as window
```

```bash
yerux build app.yx --target android-arm64 -o libyerux.so
YERUX/tools/android_apk.sh libyerux.so app.apk        # YERUX: a checkout of the yerux repository
adb install -r app.apk
```

There is no Java: the program runs in the system's `NativeActivity`, and `main` runs on its own thread.

* **Size.** A cell is 8 points wide, by the density of the screen (`Options.unit`, 16 pixels at 320 dots per inch), and
  text is drawn at the screen's pixels. `width` and `height` of the options are ignored.
* **System bars.** The application is drawn edge to edge, and the program in what the status bar, the navigation bar
  and the cut-outs leave, by the insets of the window. Before Android 11 the content rectangle of the activity is used.
* **Touch.** A tap presses. A finger that travels a cell's width drags: up or down it scrolls a `scrolling_list`, and on a
  range it moves it. A list let go while moving coasts on, until it stops, ends or is touched. Only the first finger
  counts.
* **Back.** The back button is the key `Back`: a chord of the program bound to it wins, else the navigator goes to the
  route before, and with none `run` returns and the activity ends. Starting the application again runs `main` again.
* **Lifecycle.** While the program is not on the screen it waits and `tick` is not called. Turning the screen only
  changes the size. Nothing is saved: the system may end a program in the background without telling it.
* **Keyboard.** A tap on a text field brings the on screen keyboard of the system, and leaving the field or the back
  button puts it away. A field it would cover is moved above it, with the rest of the picture. What is typed comes as
  keys, read by the character map of the system: Latin letters, digits, symbols and the accents of a plugged in keyboard.
  There is no composed text, so no suggestions, swipe typing, emoji or most non Latin input: that takes a view of our own
  written in Java.
* **Clipboard.** Copy and paste in a text field use the clipboard of the system, up to 1 MiB. They are the chords
  Control with A, C, X and V of a keyboard: a finger has no menu for them yet.
* **Colors.** The icons of the system bars are dark, so a dark program leaves them hard to see.

The Java side of Android is reached through JNI by address, in `yonder.android_jni`, with no Java class of ours.
`yonder.android` is the window underneath, for a program with its own loop, and `window.Options.unit` works on any
window. `tools/window_android_check.sh` drives the window demo on an emulator.

## Limits

- A text field is one line. It has no word jumps, double click selection, Shift+click or undo, and the caret does
  not blink. `textwork.Editor` behind an `entry_pane` is not wired to the keyboard by `run`.
- No input method. Dead keys compose only the grave, acute, circumflex, tilde, diaeresis and cedilla
  accents, with the Latin-1 letters they make; other dead keys (ring, caron, macron, ...) type nothing. Keyboard
  layouts that send the legacy non-Latin keysyms (some Cyrillic and Greek ones) type nothing.
- A frame repaints and sends only the rectangles of cells that changed. The first frame, a resize, and a change that reaches
  most of the window (three quarters of its cells) are drawn whole: about 30 ms at 1280x720 on a desktop machine.
  Scrolling a list that fills the window repaints the list.
- `window.run` has one window. No menus or tooltips (windows that take no focus over their parent), no cursor shapes, no display scaling, no remote displays.

## Checking it

`tools/window_x11_check.py` starts a private Xvfb server, drives `tools/window_demo.yx`, `tools/device_demo.yx` and
`tools/windows_demo.yx` (two windows without frames, with no window manager) with real pointer and keyboard input,
reads the pixels back, and exercises `tools/clipboard_demo.yx` against an external X client. `check.sh` runs it when
`Xvfb` is available. `tools/window_win32_check.py` builds the window demo for Windows and
drives it under wine on its own Xvfb server; `check.sh` runs it when both are there.
