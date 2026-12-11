# yonder

Widgets and layout in [Yerux](https://github.com/yerux-lang/yerux) without a window:
you build a tree of widgets from your state, feed it taps and text, and get a frame as text or SVG.

## Install

```sh
curl -fsSL https://raw.githubusercontent.com/yerux-lang/yerux/v2.0.0/install.sh | YERUX_VERSION=2.0.0 sh
```

Then depend on this repository from your `yerux.toml`:

```toml
[dependencies]
yonder = { path = "../yonder" }
```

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

| Directory | What it shows |
| --- | --- |
| [examples/hola](examples/hola/) | one screen, one button |
| [examples/lista](examples/lista/) | two screens, reusable components, a form, a scrolling list |
| [examples/galeria](examples/galeria/) | counter, to-dos, form, navigation, animation, palettes, SVG |
| [examples/ycalc](examples/ycalc/) | calculator using a four-column grid |
| [examples/ynotes](examples/ynotes/) | JSON-backed note editor with a virtual list |
| [examples/ysettings](examples/ysettings/) | settings tabs, validation, modal navigation, table and light/dark captures |
| [examples/yqueue](examples/yqueue/) | wrapping controls, keyboard toggle, a dragged viewport and a staged upload |

Run `bash check.sh` with Yerux 2.0.0 to verify lockfiles, run tests and reproduce the SVG and
ASCII captures. CI uploads those captures as `yonder-captures`.

## Reference

| `yonder` | |
| --- | --- |
| `text`, `colored_text`, `elevated_button`, `text_field` | leaves; the last two carry an `action` |
| `row`, `column`, `flex`, `stack`, `list_view(children, offset)` | many children |
| `flow(items, column_gap, line_gap)` | horizontal layout with line breaks at the available width |
| `scrolling_list(items, offset, action)` | vertical viewport with a bounded offset controlled by the application |
| `setting_toggle(theme, label, action, on)` | controlled two-state setting, disabled when the action is empty |
| `grid(columns, row_height, gap, children)`, `table(headers, rows)` | equal-width columns and fixed-height rows |
| `virtual_list(count, first, visible_rows, row_height, builder)` | builds just the clamped row window; the app supplies scroll position |
| `tabs(theme, items, selected)`, `dialog(theme, background, title, body, dismiss, opened)` | controlled tabs and an input-blocking modal |
| `labeled(label, child)`, `Tree.accessibility()` | expose roles, labels, clipped bounds, selection and focus |
| `Tree.focus_next(reverse)`, `activate(state, nav, tree)` | keyboard traversal and activation |
| `padding`, `align`, `sized_box`, `expanded`, `container` | one child |
| `app_bar`, `scaffold`, `progress(theme, width, percent)` | composed |
| `keyed(key, widget)` | identity (and focus) kept across rebuilds |
| `material()`, `Theme`, `Ink` | the roles widgets are painted with |
| `StatelessWidget.build`, `StatefulWidget.build/set_state/tick` | your widgets |
| `navigator(home)`; `register`, `push`, `pop`, `current` | named routes on a stack |
| `tree(widget, width, height)`; `rebuild`, `pointer_down/slide/up/cancel`, `edit`, `locate` | the mounted scene |
| `press`, `tap`, `edit`, `dispatch`, `frame` | input and ticks, applied to your state |

| module | |
| --- | --- |
| `yonder.motion` | `scheduler()`; `start`, `start_cues`, `repeat`, `stop`, `tick`, `value`, `running`; `Curve.Linear/EaseIn/EaseOut/EaseInOut` |
| `yonder.painting` | `display(tree.render)`, `ascii`, `svg`, `svg_with(frame, palette)`, `svg_scheme(frame, ColorScheme.Light/Dark)` |
| `yonder.forms` | build a form with `input` and `form`, then `set`, `value`, `validate`, `build`; rules `Optional`, `Required`, `IntegerRange(low, high)` |

## How layout works

Constraints go down and sizes come up, in whole cells. A cell is 8 x 16 pixels in SVG. `Expanded` children share
what the others leave. `ListView` clips painting and input to its viewport. For large data, size
a virtual list's viewport and pass how many whole rows to build. A grid uses the incoming width
and shares available columns evenly. Tables use that same layout, treating their first row as
column headers.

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
in whole rows of cells, encoded as a decimal string. The offset stops at each end of
the content and is capped at 4096 cells. A vertical slide cancels a pending tap.

Use `motion.Cue { destination, ticks, curve }` with `start_cues(name, initial, cues)`
to move through several values in one animation. Each cue lasts at least one tick.
Repeat a destination to hold it for a cue. An empty sequence holds the initial value.

## Flutter reference coverage

Source snapshot `flutter_multiplataforma` at `c9a30373097`. The inventory uses
`packages/flutter/lib/src`, the public libraries in `packages/flutter/lib`,
`packages/flutter/test`, `packages/flutter/examples/api`, and the root `examples`
and `docs` directories. Coverage below is by capability.

| Reference area | Covered (cubierto) | Pending (pendiente) |
| --- | --- | --- |
| Widgets | Declarative tree, keyed reconciliation, explicit application state, route stack, modal panels, focus traversal, basic semantics, text input and validation, rows/columns/flow/grid/table, controlled and virtual lists. | Lifecycle and inherited context, notifications, deep links and transitions, restoration, overlays and multiwindow, configurable focus/actions/shortcuts, rich text and selection, editing and IME, async builders, images, platform views and textures, accessibility bridge, scroll controllers and notifications, slivers and bidirectional viewports. |
| Rendering | Constraints, cell measurements, positioned boxes, row/column/flow/grid/stack placement, clipping, hit testing, display lists, ASCII and SVG, palette-based fills. | Vertical flow, alignment within and between lines, intrinsic sizing and baselines, independent layout/paint invalidation, composited layers, transforms, custom paint, text shaping, images and filters, accelerated output, sliver geometry and virtualized viewport pipeline. |
| Animation | Named, deterministic integer animations with four easing curves, terminal values, repeat, and multi-cue paths with timed holds. Explicit frame integration. | Host clock/vsync, status and value listeners, cancellation futures, pause/reverse/seek, typed interpolation and composition, richer curves and physics, implicit animations and animated transitions. |
| Gestures | Coordinate hit tests, single-pointer taps, cancellation, vertical drag capture, bounded scroll requests and modal input blocking. | Recognizer arbitration and teams, pointer routing and device signals, hover/wheel, slop and velocity tracking, momentum and overscroll, multi-pointer interactions, scale/rotation, long press, double tap, drag-and-drop. |
| Material | Semantic colors, light/dark SVG palettes, app bars, scaffold, buttons, fields, progress, dialogs, tabs, tables and the controlled on/off setting. | Component themes and interactive state styles, adaptive controls, sliders and selection groups, menus and pickers, sheets and snackbars, drawers and other navigation variants, visual effects, localization and typography. |
| Platform and adjacent libraries | Host-neutral scene and event API, structured semantics and an SVG output backend. | Platform hosts and services, device channels, native accessibility, schedulers and engine integration, system semantics and physics, Cupertino components, preview tooling and native view embedding. |
| Repository examples | Minimal scene, layered interaction and rendering, gallery, calculator, notes, settings, and archive queue. | Asset-backed lists, native channels and Swift integration, embedded views and textures, splash screens and multiwindow, plus the rest of the API example catalog. |
| Tests and docs | API reference and runnable examples in the README, native unit and interaction tests, example smoke builds and deterministic text/SVG snapshots in CI. | Full per-component API examples, device and browser integration, engine/pixel goldens, performance and accessibility platform coverage, profiling and migration guides. |

## Limits

No window, platform accessibility bridge, IME or text cursor. One cell per character: no wrapping or text shaping. Time is whatever your ticks
are.

## License

MIT or Apache-2.0, at your choice.
