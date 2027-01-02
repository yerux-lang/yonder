# Changelog

## 1.21.0

- `set_icon` on a window of `yonder.x11` (`_NET_WM_ICON`) and of `yonder.win32`: the icon of the task bar and the window
  switcher, from a `yolk.Surface`.
- Fixed: on X11, a call that waits for an answer from the server (such as `set_title`) made between `open` and the
  first `poll_devices` lost the events that had already arrived, the first `Expose` among them.

## 1.20.0

**Check your `match`es before you update.** `yonder.Icon` has the new variants `Home`, `Search`, `Person` and `Add`,
and [STABILITY.md](docs/STABILITY.md) now lets it grow in a minor release. `components.Destination` has a new field,
`icon`: build destinations with `destination` or `icon_destination`.

A web page joins the windows. It is built with a Yerux that has `--target wasm32-web`, 3.18.0; the rest builds with
the same Yerux as before.

- `components.icon_destination`: sections of `navigation_rail` and `bottom_navigation` marked by an icon.
- `vector.current_ink`: a picture painted with the ink of its widget.
- `kit`: `action_chip`, `input_chip`, `choice_chips`, `filter_chips`, `number_stepper`, `progress_bar`,
  `progress_ring` and `floating_button`.
- `components.bottom_navigation`.
- `window.Backend` has `font_loader`, what gives the font of the scene the characters its texts need: by default
  `typeface.cover`. A window on a system without files, as `window_web`, returns one that reads none.
- `yonder.window_web.run` is `window.run` in a web page, experimental: the program, built with `--target wasm32-web`, runs
  in a worker and paints into a canvas. `tools/web_build.sh` builds the page, `web/serve.py` serves it.

## 1.19.0

**Check your `match`es before you update.** Two public enums have a new variant: `input.Kind` has `Secondary` and
`yonder.Kind` has `Split`. An exhaustive `match` on either stops compiling until it has an arm for it, or `_`.
[STABILITY.md](docs/STABILITY.md) now lets these enums, which grow with each widget, do so in a minor release, as
1.17.0 already did with `yonder.Kind.Popover` and `painting.Drawing.Symbol`. `menus.Entry` also has new fields: build entries with the
functions of `menus`.

- `yonder.split_pane`: two panes with a divider that is dragged, or moved with the arrows once it has the focus.
- `menus.submenu`: an entry that opens its entries beside the menu, level with it where the window has room.
- In an open menu or popover, Up, Down, Home and End walk the entries, Right and Left open and close a submenu, Escape
  closes one level, and in a menu bar Left and Right go to the next menu.
- A menu taller than the window scrolls, by wheel, finger and arrows (`yonder.scroll_column`).
- Right click: `yonder.on_context` and `menus.context_area` give a widget a context action, which a finger held on it
  also emits, and `menus.context_menu_at` opens the menu there. On a text field it opens the menu to cut, copy and
  paste.
- `window.from_device` gives the right button, which it used to drop.

## 1.18.0

- `yonder.window` and the windows of the other systems draw Cyrillic, Greek, Chinese, Japanese and Korean with the
  fonts of the system, where it has TrueType ones, instead of boxes. They are read only when a text needs them. The
  layout gives those characters their width. Needs Yolk 0.2.3.
- `typeface.cover` and `window.cover` do the same for a program that draws with its own font and loop.
- `win32.allow_foreground()` lets the windows of a program started next come to the front.

## 1.17.0

Windows on macOS, Windows and Android. The windows of macOS, Windows and Android need Yerux 3.17.0; `yonder.window` on
Linux and the headless parts build as before.

- `yonder.window_macos` and `yonder.macos`, experimental: a window on macOS (x86-64) with the scene's pixels, keyboard,
  pointer, clipboard and close. The scene is redrawn while an edge is dragged, and dead keys compose accents
  ([design](docs/MACOS.md)).
- `yonder.window_android.run` is `window.run` on Android, over the new `yonder.android` window: cells sized by the
  density of the screen, the content inside the system bars, a finger that taps, scrolls and flings, the back button,
  the on screen keyboard and the clipboard of the system, without Java. It builds with `--target android-arm64`.
- `yonder.win32` draws while a border or the title bar is dragged (`poll_live`).
- With `Options.touch` a scrolling list let go while moving coasts on, and a finger held on a text field opens a menu
  to cut, copy, paste and select all. How fast a finger goes is measured in time: `window.Host` has `tick_after`, told
  how long since the last tick, and `input.Input` has `time`, when a pointer event happened (0 where the window system
  does not say).
- `window.Backend` has `inputs_live`, for a window that is resized in a loop of the system, and `text_field`, told
  which text field has the keyboard; by default the first is `inputs` and the second does nothing.
- `window.Options` has `unit`, the pixels a cell is wide, and `touch`. `painting.DisplayList` has `unit` too: a program
  that builds one by hand adds `unit: 8`.
- `window.Host` takes the key `Back`: the route before, or with none the end of the program.
- `input.compose` gives the letter a dead accent makes.
- X11: `set_clipboard` returns once the server has the window as the owner. Another program that asked right after could
  find no owner.
- `yonder.popover` and `yonder.popover_at` float a panel over the screen, next to a button or at a cell, and
  `Tree.dismiss` gives the event that closes it.
- New module `yonder.menus`: `popup_menu` and `context_menu`, with disabled entries, separators and shortcut hints.
- `menus.dropdown_button` and `menus.dropdown_menu`: a dropdown whose list floats over the screen.
- `menus.menu_bar`: a row of menus, such as File and Machine, above the screen.
- `components.alert_dialog`: a question with a cancel and a confirm button, which can be marked destructive.
- `components.navigation_rail`: the sections of an application in a side column, with or without names.
- `components.data_table`: rows chosen by a press, sortable headers that stay while the rows scroll, and a menu
  button for each row.
- `components.expansion_tile`: a section that opens and closes under its header.
- In `yonder.window`, Escape and `Back` close an open menu, popover or dialog before they leave the route. In
  `alert_dialog` they answer as the button that cancels.
- The menus, the dropdown, the menu bar, the alert dialog, the data table, the navigation rail and the expansion tile
  are drawn after Material 3: rounded cards with a thin border and a shadow, separators and dividers as lines, arrows
  and dots as shapes, rows two cells high. `ui.Decor` says how a fill is drawn, `ui.decorated` puts one behind a
  widget; `painting.Command` has `decor` too.

## 1.16.0

- A wide text is no longer drawn smaller by the pixel renderer. The layout gives it the cells its width needs in the
  font of Yonder (`yonder.metrics`), so it wraps where there is height, widens its button or column where there is
  room, and is cut where there is none. A text field scrolls by that width, so the caret stays in view. With another
  font, what passes the cells is cut.
- `yonder.win32.leave_console()` also starts the program again when it has no console at all, for one built with
  `yerux build --detached-console`.

## 1.15.0

- `yonder.win32.leave_console()` rids a program of the empty console window that Windows opens for it when it is not
  started from a terminal.
- `yonder.win32` now needs Yerux 3.14.0 or newer.

## 1.14.0

- A text that does not fit the width takes more lines, broken between words, and `\n` starts a new line. In a box one
  cell high it stays one line, cut at the right edge, as before. A `row` offers its children all the width they ask
  for, so wrap a long text in `expanded`, a `column` or a `sized_box` with a width.
- The pixel renderer no longer draws a short text with wide letters, such as `CPUs`, smaller than the text around it:
  a run may pass its cells by three pixels before it is made smaller.
- `RenderObject` has a new field, `lines`.

## 1.13.0

- `yonder.win32.wait` also waits on sockets, from `input.watch`, beside the windows, and ends when a window gains or
  loses the keyboard.
- `yonder.win32` fills `screen_x` and `screen_y` of pointer events, and has `Window.activate`.
- `yonder.win32` reports `Close` when the task bar asks to close the window, instead of the window being destroyed.

## 1.12.0

- `yonder.x11.open_hidden()` connects a window that is never shown, for a program with nothing to draw that uses the
  clipboard.

## 1.11.0

- `window.run` on Windows: `yonder.window_win32` has `run` and `options`, so a program changes its import to
  `import yonder.window_win32 as window`. Needs Yerux 3.13.0 or newer.
- Text fields of `window.run` have a caret and a selection: Left, Right, Home, End (with Shift to select), Delete,
  press and drag with the mouse, and Ctrl+A, Ctrl+C, Ctrl+X, Ctrl+V with the clipboard of the system. Before, typing
  always went to the end of the text; a click now puts the caret where it is made.
- New in `yonder.window`: the `Backend` trait and `run_on`, `from_device`, and `Host.set_clipboard`,
  `Host.wants_clipboard` and `Host.take_copied`.

## 1.10.0

- `yonder.win32` reports `input.Action.Close` when the close button of the title bar is released, not when it is
  pressed. The release no longer reaches the window behind, whose own close button could be under the pointer.
- `yonder.x11` gives the screen pixel under the pointer, `screen_x` and `screen_y`, in the `input.DeviceEvent` of a
  button, a motion and the wheel, so a drag can be measured while the program moves its own window.

## 1.9.0

- `poll_devices` reports `input.Action.FocusGained` when a window takes the keyboard, on `yonder.x11` and
  `yonder.win32`. A `match` over every `input.Action` needs the new arm.
- `yonder.x11.Window.activate()` asks the window manager to raise a window and give it the keyboard.
- `yonder.x11` windows have a `WM_CLASS`, their title, and `set_class(instance, class)` changes it.

## 1.8.0

- `yonder.x11` and `yonder.win32` have what a program with a window per application needs: `open_bare` and
  `set_decorated` for windows without a frame, `move_to` and `position`, `present_crop`, `present_crop_area` and
  `crop_point` to show a part of a surface (scaled when the window has another size), and `wait` with
  `Window.watch` to sleep on several windows at once (on Linux also on other descriptors).
- `poll_devices` reports `input.Action.Move` when the window's place changes. A `match` over every `input.Action`
  needs the new arm.
- `yonder.fit.render_part` draws a part of a surface.

## 1.7.0

- `yonder.x11` and `yonder.win32` windows draw a surface scaled to their size with its proportions kept:
  `present_scaled`, `present_scaled_area` for a part that changed, and `surface_point` for the pointer. The new
  `yonder.fit` module holds the arithmetic.
- `yonder.win32.Window` has `clipboard()`, `set_clipboard(text)` and `accept_files()` with `input.Action.Drop`, the same
  calls as `yonder.x11`. Clipboard text ends its lines in "\n" for the program and in "\r\n" on the Windows clipboard.

## 1.6.1

- `yonder.win32` windows have their title bar buttons and can be minimised, maximised and resized: they were created
  with only the caption and visible styles.

## 1.6.0

- `yonder.win32`, a native window on Windows over user32 and gdi32: `open`, `present`, `present_area`, `poll_devices`,
  `resize` and `set_title`, with the same `input.DeviceEvent` values as `yonder.x11`. It needs Yerux 3.13.0 or newer;
  there is no `window.run` for widgets on Windows yet.

## 1.5.0

- `yonder.x11.Window.accept_files()` lets other programs drop files on the window: `poll_devices` reports
  `input.Action.Drop` with the local paths in `text`, one per line. A `match` over every `input.Action` needs the new arm.
- `yonder.x11.Window.set_clipboard(text)` and `Window.clipboard()` use the X11 `CLIPBOARD` selection for UTF-8 text,
  up to 1 MiB. The window answers `SelectionRequest` events for its text while it lives and its events are read;
  `clipboard()` returns empty when no owner or no text, and large transfers use `BIG-REQUESTS` when available.

## 1.4.0

Needs Yerux 3.11.0 or newer (it was 3.5.0). `check.sh`, the CI workflow, the examples and the docs now use 3.11.0.

- `x11.Window.poll_devices`: the devices as they are, for programs such as a remote desktop or an emulator. Every mouse
  button, the vertical and side wheels, pointer moves with no button held, and the press and release of every key,
  modifiers included, as `input.DeviceEvent` with an `input.Action`; a held key repeats presses and releases once.
  `poll`, `input.Input`, `input.Kind` and `window.run` are unchanged.
- `x11.Window.resize(width, height)` changes the size of an open window; the new size arrives as a `Resize` event.
- `yonder.window` on Linux: dead keys compose with the next letter (grave, acute, circumflex, tilde, diaeresis and
  cedilla, with Shift). A dead key followed by a letter that does not combine types the accent, then the
  letter; followed by Space it types the accent alone. Before, the dead key typed nothing.
- `yonder.window` on Linux refuses an X server setup whose keycodes are outside 8 to 255 or whose last keycode is
  below the first, instead of asking the server for a keyboard mapping of no keys.

## 1.3.0

- The window repaints and sends only what changed: at 1280x720 a counter, typing or a focus move take about 1 ms
  instead of about 55 ms. Whole frames no longer copy the surface. New: `window.retain` and `window.repaint`,
  `painting.changed`, `x11.Window.present_area`. The captures are the same byte for byte.
- Yolk 0.2.2, which draws text faster: scrolling a list that fills the window takes about 17 ms (27 ms with
  Yolk 0.2.1) and a whole frame about 30 ms (43 ms).

## 1.2.0

- `yonder.window`: an interactive window for a `StatefulWidget` on Linux (X11 or XWayland), drawn by Yolk, with mouse,
  keyboard, resize and close. `yonder.x11` and `yonder.input` are its connection and event types. Optional: programs
  that do not import it are unchanged. See `docs/WINDOW.md`.
- `Tree.focused_text` returns the content of the focused text field; `painting.parse_color` is public;
  `shortcuts.Shortcuts` is `Clone`.
- Tests for `app_bar`, `scaffold`, `right_to_left`, `decoration`, `entry_pane`, `image_board`, `screen_frame`,
  `role_name`, `textwork.line_view`, `kit.stack_aligned` and `skin.banner`, `notice` and `quick_action`. No change of
  behavior.

## 1.1.0

A pixel renderer, a kit of composed widgets, themes, links, shortcuts and more of the editor. Needs Yerux 3.5.0 or
newer.

- `textwork.Clipboard` and `memory_clipboard`; `Editor.select_all`, `copy_to`, `cut_to`, `paste_from` and
  `paste_line_from`; `textwork.line_view`, a single-line field with visible selection.
- `ui.wrap_aligned`: wrapping rows with their items placed or stretched across each line.
- `ui.table_sized`: a table with proportional column widths.
- Add `ui.flex_aligned` with `MainAxis` (Start, Center, End, Between, Around, Evenly) and `CrossAxis` (Start, Center, End,
  Stretch) for rows and columns; `row`, `column` and `flex` are unchanged.
- Add `kit`: `spacer`, `center`, `visibility`, `stack_aligned`, `divider`, `vertical_divider`, `separated`, `card`, `badge`,
  `avatar`, `list_tile`, `switch_tile`, `outlined_button`, `text_button`, `icon_button`, `segmented`, `slider_field` and
  `spinner`, with layout tests and a pixel golden (`tests/golden/kit.png`; set `YONDER_UPDATE_GOLDEN=1` to rewrite it).
- Add the pixel renderer, built on the Yolk drawing engine: `painting.pixels`, `painting.pixels_region` (dirty-region
  tiles), `painting.png` and `painting.compare_png` draw a display list into RGBA pixels (8 by 16 per cell) with fills,
  anti-aliased paths and strokes, linear and radial gradients, path clips, scaled PNG images, opacity groups as
  layers, and TrueType text measured and drawn in pixels. The text and SVG outputs are byte for byte unchanged.
- Add `typeface`: the embedded free font (a Liberation Sans subset under the SIL Open Font License 1.1), `font_from`
  for other TrueType files, a glyph cache capped at 4 MiB and `measure` / `line_height` in pixels.
- Depend on Yolk as a git dependency pinned to tag `v0.2.1` in `yerux.toml`; the embedded font text lives in
  `src/fontdata.yx` with its licence in `licenses/OFL.txt`.
- `vector.Trace.path` and `vector.Pigment.paint` adapt the public vector types to Yolk paths and shaders
  (`vector.mapping` places local pixels on the device). `raster.png` now validates headers with Yolk's PNG reader, which
  also checks the header checksum, and `raster.surface` decodes a PNG medium; `raster.unpack` decodes base64 within the
  4 MiB cap. Interlaced PNG files, which Yolk does not decode, are now refused.
- Add PNG goldens for the Gallery pages and the Notes screen, compared at tolerance 0, `bench/pixels.yx`, and the
  `galeria PAGE png OUT [dark]` and `ynotes --png OUT` commands.
- Add `themes`: named component styles with hovered, focused, selected, pressed and disabled looks, inherited through nested scopes.
- Add `links`: bounded deep-link patterns with path parameters and query pairs; hostile escapes, separators and encodings are refused.
- Add `focusgroups`: named groups of actions with Tab trapping that restores the opener.
- Add `Scroller.take_notifications` for scroll, edge and overscroll events.
- Bound example file reads to 4 MiB and make Ynotes report unreadable or corrupt files with exit status 1 instead of panicking.
- Add counted phrases (`Catalog.counted`), single-pass `locale.interpolate` and ordered fallback `locale.bundle`.
- Add `shortcuts`: parsed chords such as `Ctrl+Shift+S`, a conflict-checked table and `Shortcuts.press`.
- Add `scroll.Scroller`: a clamped first-row controller for virtual lists with paging and `reveal(index)`.
- Add `Scheduler.progress`, `completed` and `take_completed`, and `motion.blend` for integer tweens.
- Add `SceneTester.enter_text`, `focus`, `scroll`, `shortcut`, `shows` and `expect_shows`.
- Harden image loading: PNG headers and chunk lists are validated and padded or truncated files are refused; SVG
  entities, scripts, embedded markup and references outside the document are refused.
- Documentation website built from `docs/`.

### Experimental and limits

- Frames are rendered headless (text, SVG or pixels): windows, input methods and the gesture and animation clocks come from a host. The interactive hosts are adapters inside the examples.
- No Android, iOS, web, Windows or macOS host. Text uses one cell per Unicode scalar: no shaping or bidirectional text.
- `textwork.Clipboard` is an interface with an in-memory implementation; connecting the system clipboard is the host's work.

## 1.0.0

- Freeze the public Yerux API in CI. Document compatibility, the upgrade from 0.8 and current Flutter coverage.
- Add a complete Equipment Loan Desk example with deterministic captures and replayed JSON persistence.
- Add a keyed reconciliation benchmark and publish native measurements alongside the virtual-list benchmark.

- Add seeded properties for layout and keyed widget reconciliation.

## 0.8.0

- Add Ynotesync, an offline notes workspace with revision-checked JSON synchronization against a Yawl server.

- Add cross-field form validation, keyboard-driven autocomplete, editable ledgers, interval controls, horizontal steppers and a six-week month view.

- Add reproducible Linux desktop bundles and static web scene exports.

- Add a save-and-restart development watcher, searchable scene inspection and an FPS overlay.

## 0.7.0

- Verify the package and examples with Yerux 2.1.0.

- Add the Ycanvas drawing editor with GTK pointer input, undo/redo and SVG export.

- Add the Ytunes local music player with a virtual library, queue, playback controls and a headless audio test.

- Add SVG replacement tiles for dirty rectangles and profile full versus partial paint on the 10,000-row benchmark.

- Load and cache bounded PNG, JPEG and SVG assets with fit modes, accessible fallbacks and headless pixel coverage.

- Preserve GTK preedit until committed, add soft-wrapped text and expose SVG font stacks for sans, serif and emoji.

- Add host-selected Cupertino-style switches, pickers, action sheets and navigation bars, plus chips, search, tooltips, loading placeholders, expansion panels and a date range picker.

## 0.6.0

- Route distinct GTK touch contacts through the native Task Desk protocol and apply inertial panning to its list.
- Add explicit reorder handles and targets, directional swipe dismissal, and a lazy carousel with keyboard controls.

- Add Yfinance with validated transactions, exact cent calculations, two charts, budget tracking, private JSON storage, and five reproducible captures.
- Add a getting-started guide, notes tutorial, widget API reference, cookbook and Flutter migration map.

## 0.5.0

- Expose hierarchical semantics, focus by semantic ID, a dual-color SVG focus outline, and contrast and label audits. Task Desk provides native GTK screen-reader controls.
- Add scoped English, Spanish and Arabic catalogs with date and fixed-point number formatting, plus mirrored Arabic geometry.
- Add exact SVG and PNG golden APIs and a headless SVG-to-PNG adapter. Linux CI checks GTK labels and activation, raster pixels, and terminal and SVG example captures.
- Add sortable, selectable and paginated tables, expandable trees, step controls, tabbed content, bottom panels, tooltips and context menus.
- Benchmark building and exporting fixed-height windows over 10,000 logical rows.
- Add Inkpad Markdown editing and preview, File Cabinet directory browsing and folder creation, and the Lightbox PNG slideshow.

## 0.4.0

- Add anchored stack children, aligned wrapping, weighted widget tables, aspect and bounds constraints, fitted scaling, safe insets and width breakpoints.
- Add seekable and reversible timelines, two curves, target-driven container and opacity animation, and shared transitions by tag.
- Add typed environment scopes, provider builders, and change and value notifications.
- Extend forms with custom validators, controlled multiline text editing, reset, error focus and configurable tab order.
- Add `yonder.test` for deterministic pumps, semantic finders, taps, expectations and captures.
- Add Relay local chat and Beacon Survey with native interaction tests and ASCII/SVG captures.

- Add controlled dropdowns, sliders, checkboxes, radio groups, a Gregorian date picker and autocomplete.
- Add UTF-8 scalar-based selection, caret movement and a scrollable multiline editor model, plus styled SVG text runs.
- Add light/dark color, typography and spacing tokens with app bars, drawers, snackbars, cards and floating actions.
- Add focal two-contact zoom and inertial pan for hosts that report contact IDs and time. The GTK example still uses mouse and wheel input.
- Add a local JSON Feed reader and a bar/line dashboard with native interaction tests and reproducible captures.

## Previous changes

- Add SVG canvas paths, linear and radial gradients, strokes, callback painting and path clipping.
- Recognize single-pointer holds, double taps and group-matched drops. Support wheel input for bounded and pinned lazy lists.
- Animate named route pushes and pops with clipped directional slides.
- Add Task Desk, a GTK desktop example with persistent tasks, native text entry, and a protocol test that verifies editing across restart.

- Add width-aware flow layout, bounded vertical pointer scrolling and a keyboard-accessible on/off setting.
- Add multi-cue tick animations and the archive queue example with native interaction tests and reproducible ASCII/SVG frames.
- Track [Flutter reference coverage](README.md#flutter-reference-coverage), including pending platform and API capabilities.

- Add fixed grids, tables, virtual lists, tabs, modal dialogs and reusable form validation.
- Expose keyboard focus and accessibility semantics, and select light or dark for SVG output.
- Add Ycalc, Ynotes and Ysettings with interaction tests and reproducible SVG and ASCII captures.
  CI checks them on Yerux 2.0.0.

- Standalone widget package.
- Tick animations (`yonder.motion`), SVG palettes, `progress`, `press`/`locate`, `frame`.
- Examples `hola`, `lista` and `galeria`.
