# Ycanvas

Draw with three inks, undo or redo strokes, clear the page and export SVG.
Yerux owns the document and renders the paths. The GTK 3 adapter supplies the
pointer events, toolbar, and save dialog.

```sh
yerux build --native src/main.yx -o /tmp/ycanvas
/usr/bin/python3 desktop.py /tmp/ycanvas
```

The adapter requires PyGObject, GTK 3 and a GdkPixbuf SVG loader. On Debian or
Ubuntu install `python3-gi gir1.2-gtk-3.0 librsvg2-common`. Drag on the canvas
with the primary button. Select an ink from the toolbar, and use **Save SVG**
to export the canvas without the toolbar.

The same editor works without GTK. The ASCII view reports the pen and stroke
counts, and the SVG export includes the paths.

```sh
printf 'ink 1\ndown 20 20\nmove 80 20\nup 80 60\nquit\n' |
  /tmp/ycanvas --empty --interactive --write drawing.svg
/tmp/ycanvas --svg > demo.svg
```

Other commands are `undo`, `redo`, `clear` and `cancel`. From the repository
root, `bash check.sh` reproduces the captures and verifies the CLI export.
With `YONDER_GTK_SMOKE=1` it also tests pointer signals and rendered pixels.
