# Inkpad

Edit a UTF-8 Markdown document in the terminal and render a preview in ASCII
or SVG. Run these commands from this directory with Yerux 3.11.0.

```sh
yerux build --native src/main.yx -o /tmp/inkpad
/tmp/inkpad
/tmp/inkpad --open fixtures/welcome.md --svg > /tmp/inkpad.svg
printf '# Notes\nA **short** preview.\n' | /tmp/inkpad --edit --write /tmp/notes.md
```

`--edit` replaces the source with the lines entered on standard input until
EOF. `--write` saves the source to the named file. The editor is limited to 64
KiB. The preview supports first- and second-level headings, emphasis, bullets,
quotes and fenced code. Markdown links, HTML and the full CommonMark grammar
are outside the supported subset.
