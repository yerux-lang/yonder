# Ynotes

Run `yerux run src/main.yx --native` for the [ASCII demo](golden/demo.ascii), or
`yerux run src/main.yx --native -- --svg` for [SVG](golden/demo.svg). The scripted interaction adds a
note and scrolls the five-row viewport. Only the visible rows are constructed.

Run `yerux run src/main.yx --native -- --write notes.json` to export the scripted edits and
`yerux run src/main.yx --native -- --open notes.json` to load that file. The package test checks
editing, saving, scrolling and a JSON round trip.
