# Getting started

Install Yerux 3.11.0, clone Yonder and run the smallest example.

```sh
curl -fsSL https://raw.githubusercontent.com/yerux-lang/yerux/v3.11.0/install.sh | YERUX_VERSION=3.11.0 sh
export PATH="$HOME/.local/bin:$PATH"
git clone https://github.com/yerux-lang/yonder.git
cd yonder/examples/hola
yerux lock --locked
yerux run src/main.yx --native
yerux test --native tests
```

In a sibling project, add this to your `yerux.toml` and run `yerux lock`.

```toml
[dependencies]
yonder = { path = "../yonder" }
```

1. Put application data in a struct and implement `ui.StatefulWidget`. In
   `build`, return a widget tree constructed from that data. Start with
   `ui.column`, `ui.text` and `ui.elevated_button`.
2. Give each control an action string. Handle it in `set_state`. An action
   identifies intent and stays useful when a button's label or position changes.
3. Mount the first frame with `ui.tree(state.build(nav), width, height)`. Use
   `ui.press` and `ui.edit` in tests. Call `painting.display(tree.render)`
   and choose `painting.ascii` or `painting.svg` for output.
4. Add a stable `ui.keyed` identifier to siblings whose positions can change.
   Use `tree.semantics()` to inspect the action and accessible label.

In a native window, the host converts input coordinates to Yonder cells,
advances animation ticks, and presents the rendered image. See
[Task Desk](../examples/taskdesk/) for a GTK integration and
[the notes tutorial](NOTES_TUTORIAL.md) for the app structure.
