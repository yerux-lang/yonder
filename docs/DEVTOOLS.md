# Development tools

Use the repository's Python 3 watcher from your package directory.

```sh
python3 /path/to/yonder/tools/yonder_dev.py --state .yonder/notes.json src/main.yx
```

The watcher builds a native executable, watches the entry directory and package
metadata, and restarts the executable after a successful rebuild. Add
`--watch PATH` before the entry point to watch extra modules or assets, including
a sibling Yonder checkout. Arguments after the entry point go to the app. A
failed build keeps the running process. Output from the app and compiler goes
to the terminal, alongside timestamp-independent watcher events tagged
`build`, `run`, `exit` or `error`.

The watcher exports the same absolute `YONDER_STATE` path to every launch.
Have the app load that file on start and save simple state after accepted
changes. Restarts replace runtime objects, so an unsaved edit or an open
connection needs its own restoration strategy.

Import `yonder.devtools` and call `devtools.inspect(tree, query)` to dump
rendered kinds, stable element IDs, bounds relative to each parent, actions,
semantic labels and captions. An empty query dumps the tree. A case-insensitive
query prints matching nodes with their original indentation. Use this output
locally when a scene includes private labels or captions.

Create `devtools.frames()` in a host and call `record(presented_at_ns, work_ns)`
after presenting a frame. Pass each timestamp from the same monotonic clock.
`stats.overlay(content)` adds a read-only FPS and last-frame work indicator
to a scene. The sample window covers at most one second and 120 presentations.
Only the host knows when it presents a frame, so an application with no
continuous presentation loop will report its measured update rate.

## Package an app

Build your app normally and provide an SVG icon or a 256 × 256 PNG.

```sh
yerux build --native src/main.yx -o /tmp/mynotes
python3 /path/to/yonder/tools/yonder_bundle.py linux \
  --id mynotes --title "My Notes" --terminal --icon icon.svg /tmp/mynotes -o mynotes.tar.gz
tar -tzf mynotes.tar.gz
tar -xzf mynotes.tar.gz -C "$HOME/.local"
```

The bundle uses the usual `bin` and `share` directories. Desktop launchers
look up the executable by name, so the desktop session must have
`$HOME/.local/bin` on its PATH. Use `--terminal` for command-line apps and
supply an executable launcher for graphical apps. The tarball contains the
input executable and desktop files. Include external runtime dependencies with
your app's own distribution instructions.

Export a static web preview by passing a generated SVG frame.

```sh
/tmp/mynotes --svg > scene.svg
python3 /path/to/yonder/tools/yonder_bundle.py web --title "My Notes" scene.svg -o site.tar.gz
```

Extract the web bundle and serve the two files from any static server. The
page shows the frame, with no server runtime or interactive widget handlers.
Both formats fix archive order, permissions and timestamps for reproducibility.
