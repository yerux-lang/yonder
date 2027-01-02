# yonder

**Documentation:** <https://yerux-lang.github.io/yonder/>

Widgets and layout in [Yerux](https://github.com/yerux-lang/yerux), with or without a window:
you build a tree of widgets from your state, feed it taps and text, and get a frame as text or SVG.

Current package version is **1.20.0**. See the [API stability policy](docs/STABILITY.md) and the
[upgrade guide from 0.8](docs/MIGRATION.md).

## Install

```sh
curl -fsSL https://raw.githubusercontent.com/yerux-lang/yerux/v3.11.0/install.sh | YERUX_VERSION=3.11.0 sh
```

Then depend on this repository from your `yerux.toml`:

```toml
[dependencies]
yonder = { git = "https://github.com/yerux-lang/yonder.git", tag = "v1.20.0" }
```

## A window

On Linux, `yonder.window` shows a `StatefulWidget` in a real window, drawn by Yolk (on Windows, `yonder.window_win32`; on Android, `yonder.window_android`; on macOS, [experimental](docs/MACOS.md), `yonder.window_macos`; in a web page, [experimental](docs/WINDOW.md#in-a-web-page-experimental), `yonder.window_web`):

```yerux
import yonder.window

match window.run(state, window.options("Counter", 320, 240)) {
  Ok(frames) => {}
  Err(reason) => { print(reason) }
}
```

It talks to the X server (or XWayland) over its local socket, with no system library. Programs that do not
import it are unchanged. The windows of Windows, Android and macOS need Yerux 3.17.0, and the
web page Yerux 3.18.0. See
[the window guide](docs/WINDOW.md).

## Guides

- [Windows on the desktop](docs/WINDOW.md)
- [A window on macOS (experimental)](docs/MACOS.md)

- [Getting started](docs/GETTING_STARTED.md)
- [Build a notes app](docs/NOTES_TUTORIAL.md)
- [Widget guide](docs/WIDGETS.md) and [public API snapshot](docs/API.txt)
- [Performance benchmarks](docs/PERFORMANCE.md)
- [Cookbook](docs/COOKBOOK.md)
- [Development tools and packaging](docs/DEVTOOLS.md)
- [Moving a Flutter app to Yonder](docs/FLUTTER_MIGRATION.md)

## Five minutes

```yerux
import yonder as ui
import yonder.painting

struct Counter { count: Int }

fn initial() -> Counter { return Counter { count: 0 } }

impl ui.StatefulWidget for Counter {
  fn build(view self, nav: view ui.Navigator) -> ui.Widget {
    let theme = ui.material()
    var children = List<ui.Widget>.new()
    children.push(ui.text("Count: {self.count}"))
    children.push(ui.elevated_button(theme, "+1", "add"))
    return ui.column(move children, 1)
  }

  fn set_state(mut self, event: view ui.Event, nav: mut ui.Navigator) {
    if event.action.eq("add") { self.count = self.count + 1 }
  }
}

fn main() {
  var state = initial()
  var nav = ui.navigator("home")
  var frame = ui.tree(state.build(nav), 20, 3)
  let tapped = ui.press(state, nav, frame, "add")
  print(painting.ascii(painting.display(frame.render)))
}
```

It prints the frame, one character a cell. From here: keep what the application knows in the struct, build the
scene from it in `build`, and change it in `set_state`, which gets the `action` of what was tapped or typed in.
`ui.press` taps a button by its action; a window host would call `pointer_down` and `pointer_up` with
coordinates instead.

For movement, keep a `motion.Scheduler` in the state, start an animation (`start("load", 0, 100, 10,
motion.Curve.EaseInOut)`), return `self.motion.tick()` from `tick`, read `value("load", 0)` in `build`, and call
`ui.frame(state, nav, tree)` as often as you want a step.

## Examples

Start with the [Equipment Loan Desk](examples/loan-desk/README.md) for a complete local workflow with
validated checkout, a virtual inventory, local JSON storage and reproducible ASCII/SVG captures.

| Directory | What it shows |
| --- | --- |
| [examples/hola](examples/hola/) | one screen, one button |
| [examples/lista](examples/lista/) | two screens, reusable components, a form, a scrolling list |
| [examples/galeria](examples/galeria/) | counter, to-dos, form, navigation, animation, palettes, SVG |
| [examples/ycalc](examples/ycalc/) | calculator using a four-column grid |
| [examples/ynotes](examples/ynotes/) | JSON-backed note editor with a virtual list |
| [examples/yfinance](examples/yfinance/) | personal finances with category and cash-flow charts, validated entries, two themes and a persistent ledger |
| [examples/ytunes](examples/ytunes/) | Local music library, queue and PipeWire playback |
| [examples/ycanvas](examples/ycanvas/) | Drawing editor with GTK pointer input, undo/redo and SVG export |
| [examples/ynotesync](examples/ynotesync/) | Local-first notes with search and revision-checked HTTP sync to Yawl |
| [examples/ysettings](examples/ysettings/) | settings tabs, validation, modal navigation, table and light/dark captures |
| [examples/yqueue](examples/yqueue/) | wrapping controls, keyboard toggle, a dragged viewport and a staged upload |
| [examples/taskdesk](examples/taskdesk/) | GTK task manager with vector artwork, timed input, sliding screens, a pinned list and JSON persistence |
| [examples/feedreader](examples/feedreader/) | local JSON Feed reader with autocomplete, a pinned list, unread filtering and a scrollable article pane |
| [examples/metrics](examples/metrics/) | dashboard with bar and line charts, series selection, zoom, a date picker and a touch replay |
| [examples/relay](examples/relay/) | local chat with rooms, two identities, validation and message previews |
| [examples/beacon](examples/beacon/) | playable minesweeping puzzle with a responsive grid and a protected first move |
| [examples/inkpad](examples/inkpad/) | Markdown source editing, file save and styled preview |
| [examples/filecab](examples/filecab/) | directory navigation, file metadata, folder creation and a sortable, paginated table |
| [examples/lightbox](examples/lightbox/) | embedded PNG/JPEG/SVG assets, image navigation and tick-driven slideshow playback |

Run `bash check.sh` with Yerux 3.11.0 to verify lockfiles, run tests and reproduce the SVG and
ASCII captures. The Task Desk protocol test uses Python 3 and the GNU `timeout` command. CI uploads the captures as `yonder-captures`.

## Reference

The [adaptive controls](docs/WIDGETS.md#adaptive-controls) support a
host-selected Material or Cupertino style, search, expandable panels and
date range selection.

| `yonder` | |
| --- | --- |
| `text`, `colored_text`, `elevated_button`, `text_field` | leaves; the last two carry an `action` |
| `styled_text(text, ink, face)`, `entry_pane(label, action, child)` | styled text and focusable custom text views |
| `range_track(theme, label, action, width, steps, value)` | discrete slider from zero to `steps` |
| `row`, `column`, `flex`, `stack`, `list_view(children, offset)` | many children |
| `flow`, `wrap_lines`, `wrap_aligned` | horizontal wrapping at the available width, with per-line alignment and placement across the line |
| `anchored`, `ratio`, `bounded`, `fit_box`, `inset_area`, `by_width` | stack edge positioning, proportional and constrained boxes, scaling, host insets and responsive branches |
| `matrix(widths, gap, cells)` | weighted columns, widget cells and content-sized rows |
| `scrolling_list(items, offset, action)` | vertical viewport with a bounded offset controlled by the application |
| `pinned_feed(header, count, offset, visible_rows, row_height, action, build)` | lazy fixed-height rows below a pinned header |
| `painted_board(width, height, paint)` | callback-built vector artwork for an SVG frame |
| `image_board`, `media_board`, `image_placeholder` | embedded image with fit, a text fallback and a semantic label |
| `setting_toggle(theme, label, action, on)` | controlled two-state setting, disabled when the action is empty |
| `grid(columns, row_height, gap, children)`, `table(headers, rows)`, `table_sized(headers, rows, widths)` | equal or proportional columns |
| `virtual_list(count, first, visible_rows, row_height, builder)` | builds just the clamped row window; the app supplies scroll position |
| `tabs(theme, items, selected)`, `dialog(theme, background, title, body, dismiss, opened)` | controlled tabs and an input-blocking modal |
| `semantic(role, label, child)`, `Tree.semantics()` | inspect parent IDs, roles, clipped bounds, actions, selection and focus |
| `Tree.focus_next(reverse)`, `activate(state, nav, tree)` | keyboard traversal and activation |
| `padding`, `align`, `sized_box`, `expanded`, `container` | one child |
| `app_bar`, `scaffold`, `progress(theme, width, percent)` | composed |
| `keyed(key, widget)` | identity (and focus) kept across rebuilds |
| `material()`, `Theme`, `Ink` | the roles widgets are painted with |
| `StatelessWidget.build`, `StatefulWidget.build/set_state/tick` | your widgets |
| `navigator(home)`; `register`, `push`, `pop`, `current`, `depth`; `slide_routes`, `route_view`, `screen_frame` | named routes on a stack with optional slide transitions |
| `tree(widget, width, height)`; `rebuild`, `pointer_down/slide/up/cancel`, `edit`, `locate`, `target_at`, `wheel` | the mounted scene |
| `press`, `tap`, `edit`, `dispatch`, `frame` | input and ticks, applied to your state |

| module | |
| --- | --- |
| `yonder.motion` | named cues with `scheduler`, manual playback with `timeline`, target-driven `morph` and `fading`, tagged `flight` |
| `yonder.bindings` | typed environments and providers, revision callbacks through `signal` and `value` |
| `yonder.test` | scene pumps, semantic finders, taps, expectations, SVG `golden_test` and PNG `golden_png` |
| `yonder.a11y` | WCAG sRGB contrast calculation and audit for unlabeled actions |
| `yonder.locale` | scoped translation catalogs, fixed-point numbers, Gregorian date patterns and RTL scenes |
| `yonder.components` | `ledger`, `data_table`, `tree_view`, `steps`, `tab_deck`, `navigation_rail`, `bottom_navigation`, `alert_dialog`, `expansion_tile`, `bottom_panel`, `hint` and `context_panel` |
| `yonder.menus` | `popup_menu`, `context_menu`, `dropdown_menu` and `menu_bar`, floating over the screen |
| `yonder.raster` | size-bounded PNG, JPEG and SVG loading for `image_board` and `media_board`; PNG headers are checked by Yolk and `raster.surface` decodes a PNG medium into pixels |
| `yonder.vector` | build paths and pictures with solid fills, linear ramps, radial gradients, strokes and a path clip; `Trace.path` and `Pigment.paint` adapt them to Yolk paths and shaders |
| `yonder.gestures` | route pointer events with configurable hold and double-tap intervals and group-matched drag and drop |
| `yonder.touch` | `surface()` for two-contact focal pinch, pan and inertial motion |
| `yonder.controls` | `picker_menu`, `check_mark`, `pick_one`, `month_panel` and `suggestions` |
| `yonder.textwork` | `editor`, `editor_view`, `run` and `styled_line` |
| `yonder.skin` | `standard` tokens, `banner`, `side_sheet`, `tile`, `message`/`notice` and `quick_action` |
| `yonder.painting` | `display(tree.render)`, `ascii`, `svg`, `svg_with(frame, palette)`, `svg_scheme(frame, ColorScheme.Light/Dark)`, and the Yolk consumers `pixels`, `pixels_region`, `png` and `compare_png` |
| `yonder.typeface` | the embedded free font, `font_from(path)` for another TrueType file, a capped glyph cache and `measure(font, text, pixels)` |
| `yonder.forms` | controlled forms and fields with built-in rules, custom validators, multiline editors, event handling, reset and error focus |

## How layout works

Constraints go down and sizes come up, in whole cells. A cell is 8 x 16 pixels in SVG. `Expanded` children share
what the others leave. `ListView` clips painting and input to its viewport. For large data, size
a virtual list's viewport and pass how many whole rows to build. A grid uses the incoming width
and shares available columns evenly. Tables use that same layout, treating their first row as
column headers. `matrix` accepts actual widgets in row-major order and uses
column weights and the tallest cell per row. `wrap_lines` can center or end-align
each line. In a `stack`, `anchored(Edges, child)` uses nonnegative edge offsets,
with `-1` leaving an edge free. Opposite edges stretch the child.

`bounded` intersects the requested extents with the parent's available space.
`ratio` measures proportions in cells. `fit_box` supports contain, down-only and
cover, with clipping and pointer bounds in the fitted coordinates. `inset_area`
takes the host's remaining safe insets in cells. `by_width` chooses between two
built branches using the incoming maximum width. A host can call
`Tree.resize(widget, width, height)` to re-layout the existing scene.

`Tree.accessibility()` returns semantics in tree order. A host can map Tab and Shift+Tab to
`focus_next`, Enter or Space to `activate` for buttons and tabs, and text input to `edit`.
Compose `dialog` at the screen root and keep the same background position as it opens and
closes. While open the dialog restricts pointer targets, keyboard traversal and semantics to
the panel. A toggle exposes its setting value as `Role.Toggle` with `selected`.
Pointer and keyboard activation both emit `EventKind.Tap`. The state handler changes the setting and rebuilds.

Give `scrolling_list` a finite height, for example with `sized_box` or `expanded`.
A host calls `pointer_down(x, y)`, `pointer_slide(y)` on movement, and
`pointer_up(x, y)` or `pointer_cancel()`. Dispatch each returned `Scroll` event before
sending the next move. Its action identifies the list and its value is the new offset
in vertical cells, encoded as a decimal string. The offset stops at each end of
the content and is capped at 4096 cells for `scrolling_list`. A vertical slide cancels
a pending tap. For large lists, `pinned_feed` builds the requested whole rows plus
a partial row when needed, using a fixed height per row. Give its requested rows
and header enough height in the parent. Its offset can exceed 4096 cells.
`Tree.wheel(x, y, rows)` supports scrolling both viewport types.

Use `motion.Cue { destination, ticks, curve }` with `start_cues(name, initial, cues)`
to move through several values in one animation. Each cue lasts at least one tick.
Repeat a destination to hold it for a cue. An empty sequence holds the initial value.

For gesture bindings, register exact action names with `Pointer.bind` or row
families with `bind_prefix`. Forward pointer down, movement and release to
`down`, `move_to` and `up`, dispatch the returned events, and call `advance`
with monotonic milliseconds while idle. A bound double tap delays a single tap
until the interval expires. A drop emits the receiver action and the source action
as its value when both bindings share a group. A custom gesture binding takes
precedence over dragging an enclosing viewport. Wheel input remains available.
Use `cancel` when pointer capture is lost.

For sliding routes, call `nav.slide_routes(ticks)`, wrap the current screen with
`route_view(nav, screen)` and use `screen_frame` to advance the transition
alongside application animation. The incoming screen slides from opposite sides
for push and pop, with painting and pointer hit testing clipped to the viewport.

`painted_board` calls your painter at build time with the requested size in
cells. Build a `vector.Picture` using paths with line and cubic segments and
optional clipping. Coordinates, stroke widths and gradient radii are local SVG
pixels. The SVG backend clips artwork to its layout bounds. Text-mode frames
display the surrounding widgets.

## Controls, text and theme

Controls keep their values in application state. The dropdown emits a tap as
`{action}:open` and the chosen option as a `Change` on the base action. Checkboxes
emit `"true"` or `"false"`, and radios emit the option value. The calendar emits a
date as `YYYY-MM-DD` and reports the first day of a browsed month via
`{action}:month`. Autocomplete reports field edits on its base action and
chosen suggestions via `{action}:pick`. A host can use the semantic node's
`selected` and `value` fields to identify options. Send captured pointer moves
through `pointer_drag(x, y)` and slider arrow keys through
`adjust_range(delta)`. Dispatch the returned events to rebuild the slider.

A multiline `Editor` keeps its content, caret, selection anchor and scroll
offsets in the model. Map host input to `place(row, column, extend)` or
`navigate(direction, extend)`, use `replace`, `backspace` and `delete_forward`
for edits, and pass the viewport size to `reveal` after moving the caret.
`select` takes byte offsets and snaps them to UTF-8 scalar boundaries.
`editor_view` draws the visible selection and takes the focused state from the
host. Horizontal and vertical scrolling use cell offsets. `styled_line`
combines runs with ink, size, bold, italic and underline in SVG.

`skin.standard(dark)` gives you semantic ink roles, a palette for `svg_with`,
and reusable typography and spacing. Its widgets provide an app bar, a modal
drawer, cards, snackbars and a floating action button. A `Message` expires after
the requested number of `step` calls and can be dismissed explicitly.

## Playback, shared elements and scoped state

A `motion.Timeline` exposes playback status and supports seek, pause, resume,
repeat and reverse in caller-supplied ticks. Sample any integer interval with
Linear, EaseIn, EaseOut, EaseInOut, SmoothStep or StepEnd. `morph.target`
animates size and opacity and switches the semantic ink at the midpoint.
`fading.target` changes opacity alone. A new target starts from the current
value. SVG composites fades as a group. ASCII shows the group at 50% or above.

Give each end of a shared transition a tag via `shared_mark`. Construct
`motion.flight` from the laid-out source and destination, supply the shared
artwork to `layer`, and advance the flight in the app's frame callback. During
the flight, the caller suppresses the destination artwork. Its bounds must
remain mounted for measurement, for example with `fade(0, artwork)`.
Use unique tags within each scene.

`bindings.environment<T>()` creates a typed, lexical scope. `provide` builds a
subtree with a binding that can shadow an outer value. `signal` offers
subscribe/remove callbacks with revision numbers. `value` sends callbacks only
on unequal updates and can provide the current value to a subtree. The host
still controls when to rebuild the scene.

## Form and test hosts

Use `forms.checked` to return a custom error string and `forms.multiline`
to attach a controlled multiline editor to a field. `Form.handle` routes
change and submit events. `Form.edit_with` applies a selection or editing
operation, and `Form.scene(theme, focused_action)` paints the active editor.
Use `forms.Form.focus_first_error` after validation to focus the first visible
invalid input and `Tree.set_tab_order` to configure action order. Remaining
visible controls follow their tree order. `textwork.editing` also provides a
standalone text controller with `set_text`, navigation and selection.

In a test, import `yonder.test as harness`, call `harness.tester(width, height)`
and `pump_widget(widget)`, then use `find` or `expect` with a label, action,
role or value finder. `tap` requires a unique hit-tested target and returns its
event. Dispatch it to your model and call `pump(state, nav, ticks)` for
deterministic animations. Use `ascii()` or `svg()` to inspect the frame.

## Touch hosts

Forward at most two contact IDs and their local coordinates to
`touch.Surface.down`, `move_to` and `up` with monotonic milliseconds. Consume
each returned delta as translation, focal point and relative scale, then call
`advance` from the host clock to integrate decaying pan after release. Call
`cancel` on lost capture. Task Desk's GTK adapter forwards mouse and wheel
events. The metrics example replays touch input without a physical device.

## Accessibility and localization

`Tree.semantics()` includes nearest semantic parent IDs, actions, clipped bounds,
and focus and selection. Call `focus_id` and the keyboard APIs from an adapter.
`painting.svg_focused` draws a dual dark and light focus outline. Use
`a11y.unnamed_controls` to detect missing labels and `a11y.contrast` to audit
specific opaque foreground/background pairs. Tests cover palette pairs,
semantic parentage, activation and focus painting.

Task Desk's **Screen reader view** switch exposes semantic labels as
native GTK accessibility objects. Interactive items can be activated from
the native view and text editing uses the native entry. Its smoke test verifies
names, activation, text entry and focus return through GTK. Spoken output with Orca and a reusable
AT-SPI adapter for all widget roles remain pending.

Create a `locale.catalog("es-CO")`, register phrases with `put`, and call
`message(key, fallback)`. `Catalog.render` supplies the catalog to its
subtree builder and mirrors leading/trailing geometry for Arabic while
keeping semantic traversal in source order. `number(amount, decimals)`
takes an integer count of the smallest unit. `date` formats a valid Gregorian
date. English, Spanish and Arabic have fixed patterns. Plural rules, currencies,
a full locale dataset, text shaping and mixed-script layout in the cell
renderer remain pending. SVG text shaping uses the host renderer.

## Advanced components

Supply unique record and branch keys. `Ledger.handle` consumes the events from
`Ledger.build`. Click a column header to toggle lexical sort, use the row
checkboxes for selection, and use Previous and Next to page. The selection
persists across sort and page changes. Pass `Outline` to `tree_view` and route
events through `Outline.handle` to expand branches and select leaves.

`steps` and `tab_deck` read the active step or tab from the application.
`bottom_panel` and `context_panel` restrict input and semantics to the open
modal. The context menu takes an anchor in cells, so the host chooses a
position that fits its viewport. `hint` displays a tooltip below the control
when its host receives focus or hover and requests the hint.

## Architecture

Yonder builds a widget tree from your state, lays it out in cells, and turns the result into a display list of
fills, text runs, vector pictures, images and opacity groups. Three consumers read that one list:

```
widgets -> layout (cells) -> RenderObject -> DisplayList -> painting.ascii   text, for terminals and tests
                                                         -> painting.svg     static SVG, for hosts and web export
                                                         -> painting.pixels  RGBA pixels drawn by Yolk, PNG on demand
```

The display list, the dirty region (`display_region`) and the two text outputs belong to Yonder and did not change.
The pixel consumer draws with [Yolk](https://github.com/yerux-lang/yolk), the drawing engine of the Yerux
ecosystem: a CPU rasterizer in integer arithmetic, so the same frame gives the same bytes on every machine.

| Yonder | Yolk |
| --- | --- |
| `vector.Trace`, `vector.Pigment` (public API unchanged) | `Path` and `Shader`, through `Trace.path(mapping)` and `Pigment.paint(mapping)` |
| `raster.png`, `raster.Media`, `Fit`, cache and 4 MiB / 4096 px limits (unchanged) | PNG header validation and decoding (`raster.surface`) |
| `painting.pixels(frame, palette, font, glyphs)` | `Surface`, `Canvas`: fills, anti-aliased paths and strokes, gradients, path clips, scaled images, layers for opacity, TrueType text |
| `typeface.measure(font, text, pixels)` | text layout and glyph cache |

A cell is 8 by 16 device pixels, as in the SVG output, so `pixels` gives a surface of `width * 8` by `height * 16`
pixels, and `pixels_region` draws a `display_region` tile to blit at `bounds.x * 8, bounds.y * 16`. Text is drawn
in the embedded font (see below), on the same baseline and size rules as the SVG text; a run wider than its cells is
cut where its cells end, bold is drawn twice a pixel apart, underline is a rule, and italic is not drawn because the font has
one upright weight. JPEG and SVG media stay in the SVG output only (Yolk decodes PNG), and Yolk never gets a draw
call that exceeds its caps: a shape, image or text that Yolk refuses is skipped and counted in `Pixels.skipped`
while the rest of the frame is drawn. Frames larger than 1024 by 512 cells are refused.

```yerux
import yonder as ui
import yonder.painting
import yonder.typeface
import std.fs

fn main() {
  let frame = painting.display(ui.tree(ui.text("Hello"), 20, 2).render)
  let font = typeface.font().unwrap()
  var glyphs = typeface.glyphs().unwrap()
  let bytes = painting.png(frame, painting.light(), font, glyphs).unwrap()
  let _ = fs.write_bytes("hello.png", bytes)
}
```

Yolk is a git dependency pinned to a tag: `yerux.toml` declares
`yolk = { git = "https://github.com/yerux-lang/yolk.git", tag = "v0.2.3" }` and `yerux.lock` records the resolved
revision (`yerux lock --locked` in `check.sh` fails if they disagree). To update Yolk, run
`yerux add yolk --git https://github.com/yerux-lang/yolk.git --tag <new tag>` and commit both files.

The embedded font is a subset of Liberation Sans Regular (ASCII, Latin-1 and common punctuation) under the SIL Open
Font License 1.1; its licence text is in `licenses/OFL.txt` and `src/fontdata.yx` holds it as base64. Characters it
lacks are left blank; use `typeface.font_from(path)` for another TrueType file.

On the benchmark machine a full 80 by 24 cell frame (640 by 384 pixels, mixed text, buttons and a fade) takes about
54 ms to draw, an 80 by 3 cell tile about 3 ms, and PNG encoding of the full frame about 145 ms
(`bench/pixels.yx`; see [docs/PERFORMANCE.md](docs/PERFORMANCE.md)).

## Platforms and golden tests

| Target | Verified behavior | Limits |
| --- | --- | --- |
| Linux GTK 3 | Task Desk gets SVG frames and native text entry. Tests cover the subprocess protocol, persistence, GTK drawing and accessibility names and activation. | The GTK adapter lives in Task Desk. |
| Web and SVG | Example SVG documents include clipping, styled text, vector artwork and embedded PNGs. The scene API supplies semantic labels to hosts. CI checks SVG captures and rasterizes Lightbox. | Exported SVG is static. Browser input, DOM accessibility and browser automation remain pending. |
| Terminal | Native examples print ASCII frames and can accept terminal input. CI checks exact text captures. | A terminal host supplies keyboard input and any terminal accessibility integration. |
| Headless PNG | `painting.png` draws a frame with Yolk with no window, display server or system library, and the Gallery and Notes screens are checked against PNG goldens at tolerance 0. GdkPixbuf and librsvg still rasterize SVG on Linux for the older font-free fixtures. | The Yolk output is exact for the embedded font only; the librsvg path depends on the host fonts and renderer version. |

```sh
/usr/bin/python3 tools/svg_png.py scene.svg scene.png
YONDER_GTK_SMOKE=1 xvfb-run -a bash check.sh
```

The optional platform checks use `python3-gi`, `gir1.2-gtk-3.0`,
`librsvg2-common`, and a display for GTK itself. Without Xvfb, run the second
command on an active graphical session without the `xvfb-run -a` prefix.
`golden_test(scene, path)` compares SVG exactly. `golden_png(actual, expected)`
compares the bytes of two already rasterized PNGs. Both report file I/O errors. `painting.compare_png(frame, palette, font, glyphs, path)`
draws a frame with Yolk and compares it pixel for pixel with a golden PNG; `examples/galeria` and `examples/ynotes`
hold such goldens (`galeria PAGE png OUT.png [dark]` and `ynotes --png OUT.png` regenerate them).

## Lazy list benchmark

```sh
yerux build --native bench/list.yx -o /tmp/yonder-list
/tmp/yonder-list
```

The benchmark builds and exports 200 SVG frames across 10,000 logical items,
checks that no more than 25 rows are constructed per frame on average and
checks that the last row is reachable. One local run constructed 4,899 rows
and finished in about 12 ms. Timings depend on the host and are informational
in CI. Rows have fixed heights. The application still owns and stores its
data, and the benchmark excludes input, image decoding and native compositing.

Use [dirty-region painting](docs/PERFORMANCE.md) when a host retains the
previous frame and knows which part changed.

## Flutter reference coverage

Source snapshot `flutter_multiplataforma` at `c9a30373097`. The inventory uses
`packages/flutter/lib/src`, the public libraries in `packages/flutter/lib`,
`packages/flutter/test`, `packages/flutter/examples/api`, `packages/flutter_test/lib`, and the root `examples`
and `docs` directories. The framework, tools and examples at that revision were used as a read-only reference. Coverage below is by capability.

| Reference area | Covered (cubierto) | Pending (pendiente) |
| --- | --- | --- |
| Widgets | Declarative tree, keys, explicit application state and typed lexical providers, named route stack with tick-based push/pop slides, modal panels, configurable focus traversal, hierarchical semantics, chord shortcuts with conflict checks, a clamped scroll controller with reveal and edge/overscroll notifications, bounded deep-link patterns with path parameters and query pairs, trapped focus groups that restore the opener, single-line and multiline selection with copy, cut and paste through a `Clipboard` trait, cross-field validation and controlled form editing, UTF-8 scalar selection and editing in a scrollable multiline view, styled spans, rows/columns with main-axis distribution and cross-axis placement, flow/grid/table with proportional columns, dividers, cards, badges, list tiles, segmented buttons, controlled and virtual lists, fixed-height lazy rows with one pinned header. | Lifecycle-integrated dependency tracking and notifications, automatic route transition matching, restoration, overlays and multiwindow, system-wide shortcuts, inline widget spans, wrapped/rich editing, a system clipboard and IME outside GTK, async builders, platform views and textures, reusable system accessibility bridge, composable sliver geometry, variable-height lazy rows and bidirectional viewports. |
| Rendering | Constraints, cell measurements, positioned stacks, aligned horizontal wrapping, weighted widget tables, aspect and bounds constraints, fitted scaling, host safe insets, responsive branches, clipping, hit testing, display lists, ASCII and SVG, palette-based fills, soft-wrapped SVG text and font stacks, RTL placement, cached PNG/JPEG/SVG embedding with validated PNG chunks and sandboxed SVG references, image fitting and fallbacks, dirty-region SVG tiles, headless PNG export through librsvg, pixel frames and PNG export drawn by Yolk with an embedded free font (text, fills, paths, gradients, clips, PNG images, opacity groups and dirty-region tiles), custom SVG painting with line/cubic paths, solid fills and strokes, linear/radial gradients and path clipping. | Vertical flow, intrinsic sizing and baselines, independent layout/paint invalidation, composited layers in the cell tree, arbitrary transforms, layout-aware painting callbacks, JPEG and SVG images and italic or bold weights in the pixel output, text shaping in the cell renderer, mixed-direction layout, grapheme metrics, animated image formats and filters, accelerated output, and general-purpose sliver geometry. |
| Animation | Integer animations with named cues, six curves, progress and one-shot completion reports, integer blending, controller playback with pause/reverse/seek/repeat, retargetable size and opacity, and explicit shared transitions by tag. | Host clock/vsync, value listeners, cancellation futures, typed interpolation and composition, physics, continuous color transitions and automatic route observers. |
| Gestures | Coordinate hit tests, single-pointer tap/hold/double tap, cancellation, drop targets matched by group, vertical drag and wheel scrolling, modal input blocking, two-contact focal zoom/pan with GDK touch sequences, touch-drag list scrolling with post-release inertia, reorder handles, swipe dismissal and a controlled carousel. | Recognizer arbitration and teams, pointer routing and device signals, hover and pointer signal arbitration, device-specific slop and velocity estimation, overscroll and trackpad phase integration, device testing for native touch, rotation and larger contact groups, and drag previews and enter/leave notifications. |
| Material | Color/type/spacing tokens, named component themes inherited through scopes with hovered, focused, selected, pressed and disabled looks, light/dark SVG palettes, app bars, scaffold, buttons, fields, progress, dialogs, tabs, tables, toggles, dropdowns, discrete sliders and interval controls, checkboxes/radios, full month selection and keyboard-controlled autocomplete, modal drawers, cards, snackbars, floating actions, editable, sortable and paginated tables with selection, expandable trees, horizontal steps, paired tabs and content, bottom panels, tooltips, context menus, chips, search bars, date ranges, skeleton loaders and expansion panels. | Automatic component localization, floating hover overlays, other sheet/navigation variants and visual effects. |
| Platform and adjacent libraries | Host-neutral scene and event API, Linux GTK examples with native accessibility controls and entry IME, terminal ASCII, embeddable SVG, headless PNG, Cupertino-style switches, pickers, action sheets and navigation bars, localized number/date patterns, counted phrases with plural categories, ordered fallback catalogs and Arabic RTL. | Reusable desktop/mobile/web hosts and services, device channels, browser accessibility and Orca speech verification, ICU/CLDR formats, schedulers and engine integration, system semantics and physics, native UIKit rendering, internationalization parity, preview tooling and native view embedding. |
| Repository examples | Minimal scene, layered interaction and rendering, gallery, calculator, notes, settings, archive queue, a GTK task manager with JSON persistence, a local JSON Feed reader, a bar/line dashboard, a local chat, a playable minesweeping puzzle, a Markdown editor/preview, a file manager, an image slideshow, a personal-finance ledger, a local music player, a vector drawing editor, a notes workspace with HTTP sync, and an equipment checkout desk with versioned JSON. | Native channels and Swift integration, embedded views and textures, splash screens and multiwindow, plus the rest of the API example catalog. |
| Tooling | Watch and restart with a stable application state path, searchable scene dumps, an FPS overlay, reproducible Linux bundles and static SVG web export. | In-process code reload, interactive browser builds, live remote inspection, engine tracing and mobile packaging. |
| Tests and docs | Getting-started guide, notes tutorial, widget API, cookbook, Flutter migration map and runnable examples, native unit and interaction tests, a scene tester with pumps, finders, taps, text entry, focus, scrolling, shortcuts and assertions, hostile-file loader tests, example smoke builds, desktop process protocol and restart coverage, deterministic text/SVG snapshots, GTK accessibility smoke, headless pixel goldens, a public API snapshot, and viewport and keyed reconciliation benchmarks in CI. | Full per-component API examples, device and browser integration, text raster goldens, broader performance and accessibility coverage, profiling and more migration walkthroughs. |

## Limits

Yonder renders headless frames as text, SVG or pixels, and `yonder.window` shows them on an X11 display, on Windows or on Android. IME is provided by the
host, as in Task Desk. Text uses one cell per Unicode scalar, more for a wide run in the
font of Yonder, and can be soft-wrapped. SVG supports
renderer font stacks and emoji. The GTK entry keeps IME preedit local until commit. The host
supplies the gesture clock, keyboard and contact events, and animation ticks.

## License

MIT or Apache-2.0, at your choice.
