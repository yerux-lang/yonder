# Task Desk

Task Desk is a Linux GTK desktop task manager. Yonder builds and renders the
screens, handles input and route animations, and maintains the task list. The GTK
window displays the SVG frame and provides a native entry for typing task titles.

Build and launch from this directory with Yerux 3.11.0 and Python 3. Use a Python
installation with GTK 3 introspection and the GdkPixbuf SVG loader. On Debian
and Ubuntu these are provided by `python3-gi`, `gir1.2-gtk-3.0`, and
`librsvg2-common`.

```sh
yerux build --native src/main.yx -o ./taskdesk
/usr/bin/python3 desktop.py ./taskdesk
```

- Choose **New task** or press Ctrl+N. Focus the title field, type a title, and
  press Enter or choose **Save**.
- Click or hold a task to edit it. Double-click to toggle completion, or drag it
  to **Drop here to complete**. The editor also lets you toggle or delete a task.
- Use **All**, **Open**, and **Done** to filter. Scroll the rows under the pinned
  heading with the wheel or trackpad. Tab and Shift+Tab move focus, Space or
  Enter activate the focused button, and Escape returns from the editor.

Turn on **Screen reader view** to use GTK's accessible controls with
action labels from the Yonder semantics tree. In the canvas view, keyboard
focus has a high-contrast outline. Set `YONDER_GTK_SMOKE=1` when running
`check.sh` in a graphical session to verify native labels and activation.

Changes are written to `$XDG_DATA_HOME/yonder-taskdesk/tasks.json`, with
`~/.local/share/yonder-taskdesk/tasks.json` as the fallback. Pass
`--data /path/to/tasks.json` to choose a different file. The host locks the file
for the session, and the app replaces it atomically after each successful change.

Run the compiled executable without arguments to print the demo or pass
`--svg` for its SVG frame. The root `check.sh` verifies both captures and
replays desktop input across a process restart.

GTK forwards distinct GDK touch sequences to the Yerux process. Drag inside the
task list and release to coast; a fresh touch, wheel movement or focus loss
stops the coast. A stationary single contact taps. Two-contact movement pans
by the contact midpoint. The recognizer supplies focal zoom to hosts that
implement it; Task Desk uses the pan. The GTK smoke exercises synthetic
sequences and the process test verifies motion without touchscreen hardware.

The GTK entry handles preedit and committed text using the desktop input
method. Yonder keeps uncommitted composition in GTK, suppresses application
shortcuts and submission during preedit, and receives the committed UTF-8.
The desktop smoke exercises the preedit and commit signals and verifies
Japanese text and emoji survive saving.
