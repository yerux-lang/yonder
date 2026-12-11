# Ycalc

Run `yerux run src/main.yx --native` for a keypad demo that computes 7 × 6. Use
`yerux run src/main.yx --native -- --svg` to print the SVG frame. The [ASCII](golden/demo.ascii) and
[SVG](golden/demo.svg) captures show the same state.

The keypad uses four equal-width grid columns. The test presses real buttons and checks
division by zero, reset, and left-to-right evaluation.
