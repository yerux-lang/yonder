# Widget API

Widths, heights and offsets use integer cells. Owned children can be moved
into constructors. Controlled widgets emit actions, and the application
updates the value passed on the next build. See the [README](../README.md#reference)
for the tree, input, form, renderer and state APIs.

## `yonder`

- `semantic(role: Role, label: view String, child: Widget) -> Widget`
- `right_to_left(child: Widget) -> Widget`
- `keyed(key: view String, child: Widget) -> Widget`
- `text(caption: view String) -> Widget`
- `colored_text(caption: view String, ink: Ink) -> Widget`
- `styled_text(caption: view String, ink: Ink, face: Face) -> Widget`
- `choice(theme: Theme, caption: view String, label: view String, action: view String, value: view String, role: Role, selected: Bool) -> Widget`
- `range_track(theme: Theme, label: view String, action: view String, width: Int, steps: Int, value: Int) -> Widget`
- `entry_pane(label: view String, action: view String, child: Widget) -> Widget`
- `modal_panel(background: Widget, panel: Widget, opened: Bool) -> Widget`
- `elevated_button(theme: Theme, caption: view String, action: view String) -> Widget`
- `setting_toggle(theme: Theme, label: view String, action: view String, on: Bool) -> Widget`
- `text_field(theme: Theme, key: view String, caption: view String, action: view String) -> Widget`
- `row(children: List<Widget>, gap: Int) -> Widget`
- `column(children: List<Widget>, gap: Int) -> Widget`
- `flex(horizontal: Bool, children: List<Widget>, gap: Int) -> Widget`
- `painted_board(width: Int, height: Int, paint: view fn(Size) -> vector.Picture) -> Widget`
- `image_board(image: view raster.Image, width: Int, height: Int, label: view String) -> Widget`
- `stack(children: List<Widget>) -> Widget`
- `flow(items: List<Widget>, column_gap: Int, line_gap: Int) -> Widget`
- `wrap_lines(items: List<Widget>, column_gap: Int, line_gap: Int, alignment: Alignment) -> Widget`
- `scrolling_list(items: List<Widget>, offset: Int, action: view String) -> Widget`
- `list_view(children: List<Widget>, offset: Int) -> Widget`
- `labeled(label: view String, child: Widget) -> Widget`
- `grid(columns: Int, row_height: Int, gap: Int, children: List<Widget>) -> Widget`
- `virtual_list(count: Int, first: Int, visible_rows: Int, row_height: Int, build: view fn(Int) -> Widget) -> Widget`
- `pinned_feed(header: Widget, count: Int, offset: Int, visible_rows: Int, row_height: Int, action: view String, build: view fn(Int) -> Widget) -> Widget`
- `tabs(theme: Theme, items: view List<Tab>, selected: view String) -> Widget`
- `table(headers: view List<String>, rows: view List<List<String>>) -> Widget`
- `dialog(theme: Theme, background: Widget, title: view String, body: Widget, dismiss: view String, opened: Bool) -> Widget`
- `anchored(edges: Edges, child: Widget) -> Widget`
- `ratio(columns: Int, rows: Int, child: Widget) -> Widget`
- `bounded(bounds: BoxConstraints, child: Widget) -> Widget`
- `inset_area(edges: Edges, child: Widget) -> Widget`
- `fit_box(mode: FitMode, horizontal: Alignment, vertical: Alignment, child: Widget) -> Widget`
- `by_width(breakpoint: Int, narrow: Widget, wide: Widget) -> Widget`
- `matrix(widths: List<Int>, gap: Int, cells: List<Widget>) -> Widget`
- `fade(percent: Int, child: Widget) -> Widget`
- `shared_mark(tag: view String, child: Widget) -> Widget`
- `decoration(child: Widget) -> Widget`
- `padding(inset: Int, child: Widget) -> Widget`
- `align(horizontal: Alignment, vertical: Alignment, child: Widget) -> Widget`
- `sized_box(width: Int, height: Int, child: Widget) -> Widget`
- `expanded(weight: Int, child: Widget) -> Widget`
- `container(fill: Ink, child: Widget) -> Widget`
- `progress(theme: Theme, width: Int, percent: Int) -> Widget`
- `app_bar(theme: Theme, title: view String) -> Widget`
- `scaffold(theme: Theme, bar: Widget, body: Widget) -> Widget`
- `route_view(nav: view Navigator, screen: Widget) -> Widget`

## `controls`

- `picker_menu(theme: ui.Theme, label: view String, action: view String, entries: view List<Item>, value: view String, open: Bool) -> ui.Widget`
- `check_mark(theme: ui.Theme, label: view String, action: view String, checked: Bool) -> ui.Widget`
- `pick_one(theme: ui.Theme, action: view String, entries: view List<Item>, current: view String) -> ui.Widget`
- `suggestions(theme: ui.Theme, label: view String, action: view String, query: view String, entries: view List<Item>, maximum: Int, expanded: Bool) -> ui.Widget`
- `month_panel(theme: ui.Theme, year: Int, month: Int, selected: view String, action: view String) -> ui.Widget`

## `components`

- `tree_view(theme: ui.Theme, name: view String, items: view List<Branch>, state: view Outline, action: view String) -> ui.Widget`
- `tab_deck(theme: ui.Theme, tabs: view List<ui.Tab>, selected: view String, page: ui.Widget) -> ui.Widget`
- `steps(theme: ui.Theme, labels: view List<String>, current: Int, body: ui.Widget, action: view String, valid: Bool) -> ui.Widget`
- `bottom_panel(theme: ui.Theme, background: ui.Widget, heading: view String, content: ui.Widget, close: view String, open: Bool) -> ui.Widget`
- `hint(theme: ui.Theme, content: ui.Widget, label: view String, show: Bool) -> ui.Widget`
- `context_panel(theme: ui.Theme, background: ui.Widget, options: view List<MenuItem>, x: Int, y: Int, close: view String, open: Bool) -> ui.Widget`

## `skin`

- `banner(tokens: view Tokens, title: view String, lead_label: view String, lead_action: view String, end_label: view String, end_action: view String) -> ui.Widget`
- `side_sheet(tokens: view Tokens, background: ui.Widget, width: Int, content: ui.Widget, open: Bool) -> ui.Widget`
- `tile(tokens: view Tokens, title: view String, content: ui.Widget) -> ui.Widget`
- `notice(tokens: view Tokens, background: ui.Widget, state: view Message, label: view String, action: view String) -> ui.Widget`
- `quick_action(tokens: view Tokens, background: ui.Widget, label: view String, action: view String) -> ui.Widget`

## `interactions`

- `drag_handle(theme, label, action)` exposes a keyboard-focusable drag source.
- `reorder_row(theme, key, content, handle_label, handle, destination)` makes a keyed row with separate source and drop controls.
- `dismissible(theme, content, label, action)` adds an explicit remove control alongside host-directed swipe dismissal.
- `carousel(theme, state, action, build)` builds only the selected page and shows available page buttons.
