# A window on macOS (design, first step)

Goal: the frame of a `StatefulWidget` in a native window of macOS, with keyboard, pointer and close. Status:
experimental, x86-64 (Intel) only; Apple silicon is not tried.

It needs a Yerux with symbol names for `extern` functions, callbacks (`extern "C" fn`) and `std.callback`, which no
release up to 3.16.0 has.

```
yerux build tools/macos_demo.yx --target macos-x86_64 -o demo
```

## Modules

| Module | Does | Like |
| --- | --- | --- |
| `yonder.macos` | opens the window, reads events as `input.DeviceEvent`, shows a `yolk.Surface`, clipboard | `yonder.win32` |
| `yonder.window_macos` | `window.Backend` for it, `options`, `run` | `yonder.window_win32` |

A program writes `import window_macos as window` and builds with `--target macos-x86_64`.

## How it reaches the system

* `link` names the frameworks by path (`AppKit`, `CoreGraphics`, `QuartzCore`) and `libobjc`.
* The object runtime is `objc_getClass`, `sel_registerName` and `objc_msgSend`. `objc_msgSend` is not one function with
  one signature: each shape of message is a declaration of its own with the same symbol. The language needs a way to
  say that (`fn send_size(to: .., what: .., width: Float, height: Float) = "objc_msgSend"`), added to Yerux on its own
  branch. A variadic declaration would work by accident on Intel and not at all on Apple silicon.
* **One callback.** The loop takes events with `nextEventMatchingMask:untilDate:inMode:dequeue:` and hands them on
  with `sendEvent:`. A closed window is one that stopped being visible, a new size is read from the content view, focus
  from `isKeyWindow`. While an edge is dragged `sendEvent:` does not return: the window has a delegate, of a class made
  while the program runs, whose `windowDidResize:` is a Yerux function.
* **Drawing while resizing.** `poll_live` lends that callback a closure with `std.callback` around each `sendEvent:`.
  The closure reads the new size, asks the program for a frame and shows it. `window.Backend.inputs_live` is how the
  loop of `window.run` gives the frame; other backends keep the default, which is `inputs`. Timers of the scene
  (`tick`) wait until the drag ends.
* **No structs by value.** A size is two `Float` arguments, which both ABIs pass as the two-double struct. Rectangles and
  points are never results: they are boxed with `valueForKey:` and copied into memory with `getValue:`.
* **Pixels.** The frame is composed into a buffer, a bitmap context makes an image of it, and the image is the contents
  of the layer of the content view. No `drawRect:`.

## Input

Key names and text are those of `yonder.x11`, so scenes and chords behave alike. Dead keys (Option+E, Option+N, ...,
or those of an international layout) are composed here with `input.compose`, as on X: the press of the dead key names no
key, and the next letter carries the accent. `code` is the virtual key code of
macOS. Command is reported as `super_key`, and `window_macos` treats it as Control, so that Command+C copies.

## Tried

On macOS 13.7.8 in a virtual machine, with `tools/macos_demo.yx` and `tools/macos_device_demo.yx`: the picture and its
colors, left button, wheel, typing with Shift, arrows and function keys, Command+A, C and V against the system
pasteboard, focus, minimise and restore, resizing by the corner with the picture redrawn during the drag, dead keys of the US layout (é, ñ, ü,
ô, à, É, an accent alone), and the close button, which ends the program with status 0. Not tried: right and middle buttons, drag inside the window, a trackpad, a Retina screen, another keyboard
layout than US. Nothing of this runs in `check.sh` or in CI.

The wheel follows the scrolling direction set in the system, which by default is the natural one.

## Limits of this step

* No input methods (Japanese, Chinese, the press-and-hold accent picker): they need a view that is a text client, and
  results that are rectangles, which the language does not give yet.
* No menu bar, so Command+Q and Command+W do what the scene's chords say, not what a Mac user expects.
* One pixel of the scene is one point: on a Retina screen the picture is enlarged.
* One window per program.

A menu bar can be built with the same callbacks; Retina and several windows need no new language.
