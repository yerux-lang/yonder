# Windows on the desktop

`yonder.window` runs a `StatefulWidget` in a window on Linux. The frame is the same scene the text and SVG outputs
show, drawn into pixels by Yolk and sent to the X server. Wayland sessions work through XWayland.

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

One widget cell is 8 by 16 pixels. Resizing the window resizes the viewport.

| Input | Effect |
| --- | --- |
| Left button press, drag, release | taps, ranges and drag scrolling |
| Wheel | scrolls the list under the pointer |
| Tab, Shift+Tab | moves keyboard focus, shown by an outline |
| Enter, Space | activates the focused button |
| Arrow keys | adjust the focused range |
| Typing, Backspace, Enter in a field | emit change and submit events; the text is appended at the end |
| Escape | pops the navigator |
| Chords in `config.chords` | press their action; in a focused field, plain characters are typed instead |
| Close button of the window | ends `run` |

The module needs a local display: `DISPLAY` of the form `:0` or `unix:0`, with the `MIT-MAGIC-COOKIE-1`
authority from `XAUTHORITY` or `~/.Xauthority`. Only programs that import it contain it, so headless programs and
tests build for every target as before; a program that does import it builds for Linux only.

## Own event loop

`window.host(state, config)` is the same scene without a display: feed it `input.Input` values with `handle`, call
`tick`, and draw with `render`. To draw only what changed, keep the picture with `window.retain` and bring it up to
date with `window.repaint`: its `damage` lists the rectangles, in cells, to send again. `yonder.x11` opens the window
itself (`open`, `poll`, `present`, `present_area`).

## Limits

- A text field has no caret or selection; `textwork.Editor` is not wired to the keyboard by `run`.
- No clipboard or input method. Dead keys compose only the grave, acute, circumflex, tilde, diaeresis and cedilla
  accents, with the Latin-1 letters they make; other dead keys (ring, caron, macron, ...) type nothing. Keyboard
  layouts that send the legacy non-Latin keysyms (some Cyrillic and Greek ones) type nothing.
- A frame repaints and sends only the rectangles of cells that changed. The first frame, a resize, and a change that reaches
  most of the window (three quarters of its cells) are drawn whole: about 30 ms at 1280x720 on a desktop machine.
  Scrolling a list that fills the window repaints the list.
- One window, no cursor shapes, no display scaling, no remote displays.

## Checking it

`tools/window_x11_check.py` starts a private Xvfb server, drives `tools/window_demo.yx` with real pointer and
keyboard input and reads the pixels back. `check.sh` runs it when `Xvfb` is available.
