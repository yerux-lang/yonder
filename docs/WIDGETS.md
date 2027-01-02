# Widget API

Widths, heights and offsets use integer cells. Owned children can be moved
into constructors. Controlled widgets emit actions, and the application
updates the value passed on the next build. See the [README](../README.md#reference)
for the tree, input, form, renderer and state APIs.

## `yonder`

- `semantic(role: Role, label: view String, child: Widget) -> Widget`
  Wrap a child with an accessible role and label.
- `right_to_left(child: Widget) -> Widget`
  Mirror child placement for a right-to-left region.
- `keyed(key: view String, child: Widget) -> Widget`
  Preserve sibling identity across rebuilds. Use unique keys in each sibling list.
- `text(caption: view String) -> Widget`
  Draw text with the on-surface ink. Text that does not fit the width takes more lines, broken between words, and
  `\n` starts a new line; in a box one cell high it is one line cut at the right edge. A `row` offers its children all
  the width they ask for, so wrap a long text in `expanded`, a `column` or a `sized_box` with a width.
- `colored_text(caption: view String, ink: Ink) -> Widget`
  Draw text with an explicit palette role.
- `styled_text(caption: view String, ink: Ink, face: Face) -> Widget`
  Set the pixel size, weight, style and underline of SVG text.
- `choice(theme: Theme, caption: view String, label: view String, action: view String, value: view String, role: Role, selected: Bool) -> Widget`
  Build a selectable button with an explicit semantic role and event value.
- `range_track(theme: Theme, label: view String, action: view String, width: Int, steps: Int, value: Int) -> Widget`
  Select an integer step from 0 through steps. A zero-step range disables input.
- `entry_pane(label: view String, action: view String, child: Widget) -> Widget`
  Give a custom text editor field focus and change/submit events.
- `modal_panel(background: Widget, panel: Widget, opened: Bool) -> Widget`
  Overlay the panel and block background input while open.
- `elevated_button(theme: Theme, caption: view String, action: view String) -> Widget`
  Emit Tap for the supplied action. An empty action disables activation.
- `setting_toggle(theme: Theme, label: view String, action: view String, on: Bool) -> Widget`
  Show the supplied boolean and emit an activation action so the model can toggle it.
- `text_field(theme: Theme, key: view String, caption: view String, action: view String) -> Widget`
  Display the supplied value. Handle Change and Submit to update the controlled value.
- `row(children: List<Widget>, gap: Int) -> Widget`
  Lay children out left to right with a gap between them.
- `column(children: List<Widget>, gap: Int) -> Widget`
  Lay children out from top to bottom.
- `flex_aligned(horizontal: Bool, children: List<Widget>, gap: Int, main: MainAxis, cross: CrossAxis) -> Widget`
  Choose how free space is shared along the main axis (Start, Center, End, Between, Around, Evenly; any value other
  than Start fills a bounded extent) and where children sit across it (Start, Center, End, Stretch).
- `flex(horizontal: Bool, children: List<Widget>, gap: Int) -> Widget`
  Choose the main axis at runtime and distribute surplus space to expanded children.
- `painted_board(width: Int, height: Int, paint: view fn(Size) -> vector.Picture) -> Widget`
  Clip the callback’s vector picture to the allotted board. Supply a semantic label separately.
- `image_board(image: view raster.Image, width: Int, height: Int, label: view String) -> Widget`
  Contain-fit a PNG image with a visible text fallback and an accessible label.
- `stack(children: List<Widget>) -> Widget`
  Place children in the same space. Later children paint on top.
- `flow(items: List<Widget>, column_gap: Int, line_gap: Int) -> Widget`
  Wrap children into new rows when they reach the width limit.
- `wrap_lines(items: List<Widget>, column_gap: Int, line_gap: Int, alignment: Alignment) -> Widget`
  Wrap children and align each resulting line.
- `scrolling_list(items: List<Widget>, offset: Int, action: view String) -> Widget`
  Emit Scroll with a bounded requested offset for the model to apply.
- `list_view(children: List<Widget>, offset: Int) -> Widget`
  Clip a prebuilt list at the supplied vertical cell offset.
- `labeled(label: view String, child: Widget) -> Widget`
  Replace a child’s accessible label without changing its caption.
- `grid(columns: Int, row_height: Int, gap: Int, children: List<Widget>) -> Widget`
  Place cells row-major with equal widths, fixed heights and gaps on both axes.
- `virtual_list(count: Int, first: Int, visible_rows: Int, row_height: Int, build: view fn(Int) -> Widget) -> Widget`
  Construct a visible fixed-height window beginning at a logical row index.
- `pinned_feed(header: Widget, count: Int, offset: Int, visible_rows: Int, row_height: Int, action: view String, build: view fn(Int) -> Widget) -> Widget`
  Keep a header above lazily built fixed-height rows. Offset is in cells.
- `tabs(theme: Theme, items: view List<Tab>, selected: view String) -> Widget`
  Render a tab group whose selected value is the selected tab’s action.
- `table(headers: view List<String>, rows: view List<List<String>>) -> Widget`
  Render static string headers and rows.
- `dialog(theme: Theme, background: Widget, title: view String, body: Widget, dismiss: view String, opened: Bool) -> Widget`
  Show a labeled modal with a dismiss action and restrict focus and input to its content.
- `anchored(edges: Edges, child: Widget) -> Widget`
  Position a stack child from the supplied edges. Use -1 for an unset edge.
- `ratio(columns: Int, rows: Int, child: Widget) -> Widget`
  Give the child an aspect ratio expressed as columns to rows.
- `bounded(bounds: BoxConstraints, child: Widget) -> Widget`
  Apply explicit minimum and maximum dimensions within the parent constraints.
- `inset_area(edges: Edges, child: Widget) -> Widget`
  Subtract host-supplied insets from the usable child area.
- `fit_box(mode: FitMode, horizontal: Alignment, vertical: Alignment, child: Widget) -> Widget`
  Scale and align a child with Contain, Down or Cover sizing.
- `by_width(breakpoint: Int, narrow: Widget, wide: Widget) -> Widget`
  Choose the wide branch when the maximum width reaches the breakpoint.
- `matrix(widths: List<Int>, gap: Int, cells: List<Widget>) -> Widget`
  Place widgets in weighted columns with content-sized rows.
- `fade(percent: Int, child: Widget) -> Widget`
  Clamp opacity to 0–100 percent and apply it across the subtree.
- `shared_mark(tag: view String, child: Widget) -> Widget`
  Name shared geometry for an explicit transition.
- `decoration(child: Widget) -> Widget`
  Paint an overlay that stays out of input hit testing.
- `padding(inset: Int, child: Widget) -> Widget`
  Apply the same inset on all four sides.
- `align(horizontal: Alignment, vertical: Alignment, child: Widget) -> Widget`
  Position a child independently on the horizontal and vertical axes.
- `sized_box(width: Int, height: Int, child: Widget) -> Widget`
  Request explicit dimensions within the incoming constraints.
- `expanded(weight: Int, child: Widget) -> Widget`
  Assign a relative share of the free space in a parent row or column.
- `container(fill: Ink, child: Widget) -> Widget`
  Paint a palette fill behind the child.
- `progress(theme: Theme, width: Int, percent: Int) -> Widget`
  Paint a determinate percentage with the supplied width.
- `app_bar(theme: Theme, title: view String) -> Widget`
  Render a titled bar with the theme’s primary ink roles.
- `scaffold(theme: Theme, bar: Widget, body: Widget) -> Widget`
  Lay out a bar above a body on a themed surface.
- `route_view(nav: view Navigator, screen: Widget) -> Widget`
  Wrap the current screen in the navigator’s transition region.
- `popover(background: Widget, anchor: view String, panel: Widget, dismiss: view String, opened: Bool) -> Widget`
  Float the panel next to the button or field with the anchor action, without moving the rest. A press outside taps
  dismiss. `Tree.dismiss()` returns the same event: `yonder.window` applies it for Escape and Back, before leaving the route.
- `decorated(fill: Ink, decor: Decor, child: Widget) -> Widget`
  A fill drawn as `decor` says: rounded corners, part cover, border, shadow or divider, in pixels and SVG. Start from
  `plain()` or `rounded(radius)`. Text output keeps the characters and leaves out what only covers in part.
- `split_pane(theme: Theme, first: Widget, second: Widget, position: Int, action: view String, horizontal: Bool, smallest: Int) -> Widget`
  Two panes and a divider. `position` is the share of the first in thousandths; dragging the divider, or the arrows once
  Tab reaches it, emits the action with the new one. `horizontal` puts them side by side; no pane gets smaller than
  `smallest` cells while there is room.
- `scroll_column(children: List<Widget>) -> Widget`
  A column that scrolls by itself when it does not fit, as long menus do.
- `on_context(child: Widget, action: view String) -> Widget`
  A right click on the child, or a finger held on it, emits the action with the value "x,y" in cells.
- `cascade(cards: List<Widget>) -> Widget`, `in_bar(popover_widget: Widget) -> Widget`
  What `menus` builds submenus and menu bars with.
- `tall(child: Widget) -> Widget`
  Two rows high, the height of the rows of menus and tables.
- `popover_at(background: Widget, x: Int, y: Int, panel: Widget, dismiss: view String, opened: Bool) -> Widget`
  The same at a cell of the background.

## `kit`

- `spacer(weight)`, `center(child)`, `visibility(visible, child)` and `stack_aligned(horizontal, vertical, children)`
  fill, center, hide or align children. A hidden child takes no space.
- `divider(theme, length)`, `vertical_divider(theme, length)` and `separated(theme, children, length)` draw outline rules.
- `card(theme, child)`, `badge(theme, child, count)` (shows `99+` above 99) and `avatar(theme, label)` (two initials).
- `list_tile(theme, title, subtitle, leading, trailing, action)` and `switch_tile(theme, title, subtitle, action, on)`.
- `outlined_button`, `text_button`, `icon_button(theme, glyph, label, action)` and `segmented(theme, items, selected)`.
- `slider_field(theme, label, action, width, steps, value)` writes the value beside a discrete track;
  `spinner(theme, label, tick)` advances with a host tick.
- `action_chip(theme, label, action)` and `input_chip(theme, label, action, remove)`: pill buttons; the cross of an
  input chip emits `remove`.
- `choice_chips(theme, action, items, current)` and `filter_chips(theme, action, items, selected)`: wrapping chips,
  one or several chosen. A press emits the action with the value of the item.
- `number_stepper(theme, label, action, value, lowest, highest, step)`: a number with `-` and `+` buttons that emit
  the new number, disabled at the bounds.
- `progress_bar(theme, label, width, percent, tick)`: a thin rounded bar; a negative `percent` travels with `tick`.
- `progress_ring(theme, label, percent, tick)`: a circular indicator in the theme colors, 6 by 3 cells. Text
  output shows the words only.
- `floating_button(theme, screen, glyph, label, action)`: a round button over the bottom right corner of the screen.

## `controls`

- `picker_menu(theme: ui.Theme, label: view String, action: view String, entries: view List<Item>, value: view String, open: Bool) -> ui.Widget`
  Toggle with `{action}:open`. Entries emit the base action and selected value.
- `check_mark(theme: ui.Theme, label: view String, action: view String, checked: Bool) -> ui.Widget`
  Expose a controlled checkbox and emit the proposed boolean as text.
- `pick_one(theme: ui.Theme, action: view String, entries: view List<Item>, current: view String) -> ui.Widget`
  Expose a controlled radio group. The action’s value identifies the selected item.
- `suggestions(theme: ui.Theme, label: view String, action: view String, query: view String, entries: view List<Item>, maximum: Int, expanded: Bool) -> ui.Widget`
  Filter local entries by a case-insensitive substring and emit `{action}:pick` on selection.
- `month_panel(theme: ui.Theme, year: Int, month: Int, selected: view String, action: view String) -> ui.Widget`
  Show the requested Gregorian month and emit a date selection.

## `components`

- `tree_view(theme: ui.Theme, name: view String, items: view List<Branch>, state: view Outline, action: view String) -> ui.Widget`
  Use outline state to display visible branches and selection.
- `tab_deck(theme: ui.Theme, tabs: view List<ui.Tab>, selected: view String, page: ui.Widget) -> ui.Widget`
  Place a controlled tab bar above the supplied page.
- `steps(theme: ui.Theme, labels: view List<String>, current: Int, body: ui.Widget, action: view String, valid: Bool) -> ui.Widget`
  Render step status with Back, Next and Finish actions. The valid flag enables advancing.
- `bottom_panel(theme: ui.Theme, background: ui.Widget, heading: view String, content: ui.Widget, close: view String, open: Bool) -> ui.Widget`
  Align a modal panel to the bottom with a close action.
- `hint(theme: ui.Theme, content: ui.Widget, label: view String, show: Bool) -> ui.Widget`
  Show an optional noninteractive inline tooltip below its content.
- `context_panel(theme: ui.Theme, background: ui.Widget, options: view List<MenuItem>, x: Int, y: Int, close: view String, open: Bool) -> ui.Widget`
  Position a modal menu at the supplied cell coordinates.
- `alert_dialog(theme: ui.Theme, background: ui.Widget, title: view String, message: view String, cancel_label: view String, cancel: view String, confirm_label: view String, confirm: view String, destructive: Bool, open: Bool) -> ui.Widget`
  A centred question with two answers; the background takes no input. A destructive confirm uses the error color.
- `navigation_rail(theme: ui.Theme, items: view List<Destination>, selected: view String, extended: Bool) -> ui.Widget`
  Sections in a side column, built with `destination(glyph, label, action)` or `icon_destination(icon, label, action)`.
  Compact rails show the glyph or icon only.
- `data_table(theme: ui.Theme, columns: view List<Column>, rows: view List<Record>, selected: view String, sorted: Int, descending: Bool, offset: Int, action: view String, menus: Bool) -> ui.Widget`
  Controlled table with fixed headers. Events are `{action}:sort`, `{action}:select` and `{action}:scroll`; with menus
  each row has a button `{action}:menu:{key}` to anchor a popup menu. Give it a bounded height.
- `expansion_tile(theme: ui.Theme, title: view String, action: view String, body: ui.Widget, open: Bool) -> ui.Widget`
  A header that shows or hides its section; it emits the action with the new state as text.
- `bottom_navigation(theme: ui.Theme, items: view List<Destination>, selected: view String) -> ui.Widget`
  The sections side by side at the bottom of the screen, built like those of `navigation_rail`.

## `menus`

- `popup_menu(theme: ui.Theme, screen: ui.Widget, anchor: view String, entries: view List<Entry>, close: view String, open: Bool) -> ui.Widget`
  A menu next to the button with the anchor action, such as one made with `menu_button`. Build the entries with
  `entry`, `value_entry`, `disabled`, `separator` and `hinted`. A menu taller than the window scrolls. With a menu open,
  Up, Down, Home and End walk its entries, Enter chooses and Escape closes.
- `submenu(label: view String, action: view String, entries: List<Entry>, open: Bool) -> Entry`
  An entry that opens its entries beside the menu. It emits `{action}:open`, and `{action}:close` while open; keep
  `open` in your state and clear it with the menu. Right opens it, Left and Escape close it.
- `context_menu(theme: ui.Theme, screen: ui.Widget, x: Int, y: Int, entries: view List<Entry>, close: view String, open: Bool) -> ui.Widget`
  The same menu at a cell of the screen.
- `context_area(child: ui.Widget, action: view String) -> ui.Widget`,
  `context_menu_at(theme: ui.Theme, screen: ui.Widget, place: view String, entries: view List<Entry>, close: view String) -> ui.Widget`
  The menu of a right click: keep the value that the action of the area comes with, pass it as `place`, and clear it on
  `close` or a choice.
- `dropdown_button(theme: ui.Theme, label: view String, action: view String, items: view List<controls.Item>, value: view String) -> ui.Widget`
  The chosen item, opening with `{action}:open`.
- `dropdown_menu(theme: ui.Theme, screen: ui.Widget, action: view String, items: view List<controls.Item>, value: view String, open: Bool) -> ui.Widget`
  Its list, floating over the screen. Choosing emits the action with the value; `{action}:close` dismisses it.
- `menu_bar(theme: ui.Theme, body: ui.Widget, list: view List<Menu>, action: view String, opened: view String) -> ui.Widget`
  Menu titles above the body. Build each with `menu(title, entries)`. A title emits `{action}:open:{title}`; pass the
  open title back, and clear it on `{action}:close` or a choice. Left and Right go to the next menu.

## `skin`

- `banner(tokens: view Tokens, title: view String, lead_label: view String, lead_action: view String, end_label: view String, end_action: view String) -> ui.Widget`
  Show a themed title with optional leading and trailing actions.
- `side_sheet(tokens: view Tokens, background: ui.Widget, width: Int, content: ui.Widget, open: Bool) -> ui.Widget`
  Overlay a controlled, fixed-width side panel.
- `tile(tokens: view Tokens, title: view String, content: ui.Widget) -> ui.Widget`
  Wrap titled content in a themed card.
- `notice(tokens: view Tokens, background: ui.Widget, state: view Message, label: view String, action: view String) -> ui.Widget`
  Layer a tick-controlled message and an optional action over the background.
- `quick_action(tokens: view Tokens, background: ui.Widget, label: view String, action: view String) -> ui.Widget`
  Anchor a floating action button above the scene.

## `interactions`

- `drag_handle(theme, label, action)` exposes a keyboard-focusable drag source.
- `reorder_row(theme, key, content, handle_label, handle, destination)` makes a keyed row with separate source and drop controls.
- `dismissible(theme, content, label, action)` adds an explicit remove control alongside host-directed swipe dismissal.
- `carousel(theme, state, action, build)` builds only the selected page and shows available page buttons.

## `textwork`

- `soft_lines(content, columns)` wraps words at spaces and retains explicit
  newlines. It avoids splitting common combining marks and emoji joiners
  during wrapping.
- `wrapped_text(content, columns, ink, face, family)` builds a line per row
  with an explicit SVG font stack. Use `ui.font_text` for a single line.
  Available stacks are Mono, Sans, Serif and Emoji. The renderer and installed
  fonts determine glyph appearance. Layout uses scalar cell widths.


- `styled_line(runs)` combines styled text runs in one line.
- `editor_view(state, theme, label, action, rows, columns, focused)` shows a clipped multiline editor with host-controlled editing and focus.

## Widget-producing methods

| Method | Use |
| --- | --- |
| `components.Ledger.build(theme, columns, action)` | Render the visible sorted and paginated table with selection controls. |
| `forms.Form.build(theme)`, `Form.scene(theme, focused)` | Render controlled fields and validation errors, optionally marking the focused editor. |
| `bindings.Scope.provide`, `bindings.Value.provide` | Build a child with a lexical provider scope. |
| `locale.Catalog.render` | Build using a locale catalog and mirror layout when required. |
| `motion.Morph.wrap`, `motion.Fade.wrap` | Apply the currently sampled shape or opacity to a child. |
| `motion.Flight.layer(screen, artwork)` | Paint shared transition artwork above the active screen. |

## Adaptive controls

| Constructor | Use |
| --- | --- |
| `adaptive.switch_control` | Material checkbox-style switch or Cupertino-style slider with the same controlled selected state. |
| `adaptive.picker` | Expand a menu or radio-style picker with `{action}:open`. Choices emit the base action and their value. |
| `adaptive.action_sheet` | Show a centered dialog or a bottom-aligned sheet. Cancel restores access to the background. |
| `adaptive.navigation_bar` | Render a title with optional Back and trailing actions in either style. |
| `adaptive.chip` | Render a controlled selectable chip. |
| `adaptive.search_bar` | Edit a query. The clear button emits `{action}:clear`. |
| `adaptive.tooltip` | Show a tooltip after host hover delay, or immediately when keyboard-focused. |
| `adaptive.expansion_panel` | Toggle access to expanded content using a labeled control. |
| `adaptive.loader`, `adaptive.skeleton` | Provide a labeled determinate or tick-driven loader and fixed-space placeholders. |
| `controls.date_range_picker` | Display the selected inclusive range. The base action selects a day, and `{action}:month` selects the visible month. |

## Pixels

- `painting.pixels(frame, palette, font, glyphs) -> Result<Pixels, String>` draws a display list into a Yolk surface
  of `frame.width * 8` by `frame.height * 16` pixels, transparent where nothing is drawn. `Pixels.skipped` counts
  steps (a shape, an image, a text run) that broke a Yolk cap; the rest of the frame is drawn. Frames must be
  1 to 1024 cells wide and 1 to 512 cells high.
- `painting.pixels_region(patch, palette, font, glyphs)` draws a `display_region` tile; blit it at
  `patch.bounds.x * 8, patch.bounds.y * 16`.
- `painting.png(frame, palette, font, glyphs)` returns the bytes of an RGBA PNG.
  `painting.compare_png(frame, palette, font, glyphs, path)` compares with a golden at tolerance 0: Ok carries the
  report of a match, Err the mismatch (size, differing pixels, first position) or the read error.
- `typeface.font()` is the embedded font (Liberation Sans Regular subset, SIL Open Font License 1.1; Latin-1 only),
  `typeface.font_from(path)` and `typeface.font_bytes(data)` read another TrueType file, `typeface.glyphs()` makes a
  glyph cache capped at 4 MiB to reuse across frames, and `typeface.measure(font, text, pixels)` and
  `typeface.line_height(font, pixels)` measure in pixels.
- Text uses the SVG size and baseline rules, is cut when wider than its cells, is right-aligned for RTL runs,
  bold is drawn twice a pixel apart and underline is a rule; italic and glyphs missing from the font are not drawn.
- `vector.mapping(left, top, scale_x, scale_y)`, `Trace.path(mapping)` and `Pigment.paint(mapping)` adapt vector
  artwork to Yolk paths and paints, with scales in 4096ths limited to 1 to 1,048,576.
- Pixel output draws PNG media only; JPEG and SVG media appear in the SVG output.

## Images

- `raster.load(path)` dispatches by .png, .jpg, .jpeg or .svg. Choose local,
  trusted assets. The loader bounds encoded files to 4 MiB and intrinsic
  dimensions to 4096 pixels. The SVG output embeds the file; `raster.surface` decodes a PNG medium with Yolk
  for the pixel output.
  SVG files need a root `svg` element and pixel dimensions or a viewBox.
- `raster.cache(capacity)` caches up to eight successful loads by path.
  Invalidate a path explicitly after replacing it. Oldest insertions are
  evicted first.
- `ui.media_board(media, width, height, label, fit)` embeds an image with
  Contain, Cover, Fill or Down sizing. Down avoids enlarging smaller assets.
  ASCII uses the label and SVG paints the image.
- `ui.image_placeholder(width, height, label)` keeps the image slot in
  the layout and exposes its fallback to accessibility tools.

### Advanced forms and selection

- `forms.validated_group(form, validate)` adds a whole-form rule. Return named
  issues with `forms.field_error`. A field's own validation takes precedence.
  After the first explicit `Form.validate()`, changes recheck the whole form.
  `dirty()` compares values with their starting values and `errors()` returns
  field issues in display order.
- `controls.autocomplete()` tracks the query, open state, visible highlight and
  selected item value. Forward change, submit and pick events to `handle`. The
  host can call `navigate(entries, maximum, delta)` for arrow input and `close()`
  for Escape. Matching uses enabled entries and the same visible result limit
  for keyboard and pointer selection.
- `Ledger.editable(theme, columns, action)` renders text cells with unique
  focus actions. Give submit events to `Ledger.edit(event, action)`; it commits
  to the original row, reapplies sorting and leaves the current page selected.
- `controls.range(steps, low, high)` builds separately focusable lower and upper
  tracks. Forward both change actions to `Range.handle`. Crossing either bound
  clamps it to the other bound.
- `components.horizontal_stepper` uses a horizontal strip. Completed steps
  issue `ACTION:goto` with the zero-based target in the event value. The app
  gates `ACTION:next` and `ACTION:finish` with its validity flag.
- `controls.full_month` reserves all six calendar weeks. It shares selection
  and previous/next actions with `month_panel`.

### Shortcuts, scrolling, animation status and test input

- `shortcuts.table()` maps chords to actions. `bind("Ctrl+Shift+S", "save")` returns an error for a malformed
  chord, an empty action or a chord that is already bound, so conflicts surface at startup. Modifiers are `Ctrl`,
  `Alt` and `Shift`; the key goes last, and `Plus` and `Space` name those keys. A table holds 256 chords.
  The host reports the chord it saw to `press(state, nav, screen, spec)`, which presses the bound widget and
  returns false when the chord is unbound or the widget is not on screen.
- `scroll.scroller(count, visible)` keeps the first visible row valid. `jump_to`, `scroll_by` and `page` clamp,
  `reveal(index)` moves the least that shows a row, `resize` follows a changed count, and `list(row_height, build)`
  builds the `virtual_list` at the current offset. `permille()` reports the position for a scrollbar.
- `Scheduler.progress(name)` is 0 to 1000 across all cues (-1 when never started). `completed(name)` tells whether
  an animation arrived; `take_completed()` returns each finished name once, so call it after `tick` to chain work.
  `motion.blend(from, to, permille, curve)` tweens any integer property.
- `SceneTester` accepts input: `enter_text(value, submit)` for the focused field, `focus(finder)`,
  `scroll(finder, rows)` and `shortcut(table, spec)`. `shows(text)` and `expect_shows(text)` check the frame.

### Themes, deep links, focus groups, scroll notifications and localization

- `themes.standard()` holds component styles by name. A `StateStyle` gives a `Look` (fill ink, text ink, face) for
  the base state and optional overrides added with `when_hovered`, `when_focused`, `when_selected`, `when_pressed`
  and `when_disabled`. Precedence is disabled, pressed, selected, focused, hovered, base. `with(name, style)` returns a
  child scope that shadows its parent, so a screen can restyle one component without touching the rest.
  `Themes.button(caption, action, states)` draws a button from the "button" style; a disabled button keeps its
  caption but loses its action, so it cannot be focused or pressed.
- `links.router()` maps patterns such as `/notes/:id` to route names. `add` rejects repeated or malformed parameter
  names and patterns with the same shape. `resolve(link)` accepts a path or `app://host/path?x=1#part`, prefers literal
  segments over parameters and returns the route, `param(name)` and `query_value(name)`. `open(nav, link)` pushes the
  route when the navigator knows it. Links are untrusted: more than 2048 bytes, 16 segments, 32 query pairs or a
  256-byte value is refused, as are malformed or truncated `%XX` escapes, control bytes, invalid UTF-8 (overlong
  forms and surrogates included), `.` and `..` segments and encoded `/` or `\`. A matched value is data, never a path:
  join it to a directory only after your own check.
- `focusgroups.focus()` names lists of actions. `enter(screen, "dialog")` traps Tab inside the group and focuses its
  first control that is on screen; `next(screen, reverse)` wraps within the group (outside a trap it is the normal
  scene order); `release(screen)` returns focus to the control that opened the group. A group holds up to 256 actions and
  a table up to 32 groups.
- `Scroller.take_notifications()` returns what happened since the last call: `scroll`, `start`, `end`,
  `overscroll-start` and `overscroll-end`. Sixteen are kept and a repeat of the newest is dropped. Use them to
  load more rows at the end or to show a "back to top" button.
- `Catalog.counted("items", n, fallback)` picks `items.one`, `items.other` (and for Arabic `zero`, `two`, `few`,
  `many`) and fills `{count}` with the localized number. `locale.interpolate(template, names, values)` fills `{name}`
  in one pass, so a value containing braces is never expanded again; output is cut at 4096 bytes.
  `locale.bundle()` orders catalogs from specific to general (`es-MX`, `es`, `en`) and reads each key from the first
  catalog that has it.

### Safe image loading

`raster.png` has Yolk validate the signature, the header and its checksum, the color type, bit depth and method fields (interlaced files are refused), then walks every chunk: lengths must fit the file, image
data must exist and the end chunk must close the file exactly. `raster.svg` refuses entities, scripts, `foreignObject`
and any `href` or `url()` that is not an in-document id or an embedded image. All loaders cap files at 4 MiB and
dimensions at 4096 pixels, and the cache holds at most eight images.
