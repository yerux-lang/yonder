# Ynotesync

A local-first notes client with a Yonder search view, a wrapped note preview and
revision-checked JSON synchronization against a Yawl server. Each client keeps
its own private JSON cache. The server runs as a separate Yerux process.

```sh
yerux lock --locked
yerux build --locked --native src/serve.yx -o /tmp/ynotesync-server
yerux build --locked --native src/main.yx -o /tmp/ynotesync
/tmp/ynotesync-server 7832 ./remote.json
```

Open another terminal from this directory.

```sh
/tmp/ynotesync --cache ./draft.json --port 7832 --interactive
```

Type `new Trip`, then `body "Buy tickets\nPack the map"`. Use `show` to see the
workspace, `search ticket` to search titles and notes, `open 1` to select a note,
`rename New title` to rename, or `delete` to remove the selection. Use
`scroll list ROWS` or `scroll body ROWS` for longer views and
`export` for a portable JSON copy. Save and read work offline. Use `sync` to
publish pending changes or fetch the current notebook and `quit` to exit.

A push includes the last synchronized revision. If another client has written
since then, Yawl responds with HTTP 409 and the local cache retains the draft.
Use `export` before resolving it manually. The explicit `use-remote` command
replaces the local draft with the server's state. Each client needs its own
cache path. The example serves one notebook on loopback without authentication
or TLS, and resolves conflicts at notebook granularity.

Run the app without arguments for the sample workspace. Add `--svg` for a
shareable snapshot or `--inspect Title` for the matching widget information.
The development watcher can supply the cache path via `YONDER_STATE`.

From the repository root, `bash check.sh` verifies ASCII and SVG captures and
drives two native clients against a native server over loopback. It also
checks that concurrent writers cannot overwrite each other's revisions and that
server persistence survives a restart.
