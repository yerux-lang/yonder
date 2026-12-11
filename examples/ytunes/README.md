# Ytunes

Browse a local directory of WAV, FLAC and Ogg files, queue tracks, and use
previous, play/pause, stop and next. The Yonder view uses a virtual list and a
Cupertino-style navigation bar.

```sh
yerux build --native src/main.yx -o /tmp/ytunes
/tmp/ytunes --svg > ytunes.svg
/tmp/ytunes --library "$HOME/Music" --interactive
```

In interactive mode, type `show` for the current view, `press play:0` to play the
first track, `press queue:1` to enqueue the second, and `press view` to switch
between the library and queue. `press transport` toggles playback, and
`press prev`, `press next` and `press stop` control it. Use `press up` and
`press down` to page when those buttons are visible. Track completion is checked
on each command, including `tick`. Type `quit` to stop and exit. Use `--play`
instead of `--interactive` to play the directory through without commands.

Playback uses Linux `pw-play` from PipeWire. Set `YONDER_PLAYER` to an alternative
executable that accepts `-- FILE`. The library scan covers UTF-8 filenames in
one directory. Without a directory, the program renders a built-in demo.

`yerux test --native tests` exercises the queue and controls. From the repository
root, `bash check.sh` also compares the SVG/ASCII captures and runs the playback
protocol against generated PCM files and a test sink.
