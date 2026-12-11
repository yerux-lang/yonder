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
