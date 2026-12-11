# Build a notes app

Start in [examples/ynotes](../examples/ynotes/). The
[model and widget tree](../examples/ynotes/src/ynotes.yx), [CLI](../examples/ynotes/src/main.yx)
and [tests](../examples/ynotes/tests/) are the complete working project.

## 1. Separate the draft from saved notes

Give each note a title and body. Keep the collection, selected index and draft
strings in an `Editor`. The example uses `-1` to mark a new note. Copy the
saved strings into the draft when selecting a row so editing has no effect
until Save is pressed.

## 2. Display a small window over the collection

Use `ui.virtual_list(saved.len(), first, 5, 1, builder)` for the sidebar.
The callback receives an absolute index. Return a button with action
`"note:{i}"`. Advance `first` by five on Next and bound it to the available
notes. Give the editor more room with `ui.expanded(2, pane)` in the same row
as the sidebar.

## 3. Let the user edit and validate before saving

Build fields with `ui.text_field(theme, "title", self.title, "title")`
and `ui.text_field(theme, "body", self.body, "body")`. Keep their keys
constant across rebuilds. On a field event, clone `event.value` into the
draft. On Save, trim the title and show an error when it is empty. Push a
new note or replace the selected note on success.

## 4. Add persistence

Encode each saved note as a JSON record with `title` and `body`. Decode
into a fresh collection and reject malformed records. Keep loading and
writing at the CLI boundary, so editing tests can use an in-memory model.

```sh
yerux run src/main.yx --native -- --write notes.json
yerux run src/main.yx --native -- --open notes.json
yerux run src/main.yx --native -- --svg > notes.svg
```

## 5. Test a realistic edit

With a new tree, press New, focus the title, type into it with `ui.edit`,
do the same for the body, then press Save. Assert that the saved object is
present and that the rendered or semantic output exposes it after scrolling.
Round-trip the encoded notes and compare both strings.

```sh
yerux test --native tests
```
