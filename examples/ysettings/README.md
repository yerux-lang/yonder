# Ysettings

Run `yerux run src/main.yx --native` for the [ASCII demo](golden/demo.ascii) or
`yerux run src/main.yx --native -- --svg --dark` for the [dark SVG](golden/dark.svg). Use
`--svg` by itself for the [light SVG](golden/demo.svg).

The General tab validates a required name and a bounded integer. Appearance renders the active
theme in a table and opens an About dialog. Tests edit a field, submit, navigate by keyboard
and verify that a dialog blocks interaction with the underlying tab strip.
