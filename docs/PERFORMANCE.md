# Painting dirty regions

Build and run the benchmark with Yerux 2.0.0 from the package root.

```sh
yerux build --native bench/list.yx -o /tmp/yonder-list
/tmp/yonder-list
```

The viewport visits 10,000 logical rows while building a window of up to 25.
In 200 scrolling frames the builder was called 4,899 times. On a local Linux
x86-64 run, 1,500 iterations on the same workload gave the results below.
Wall times vary. Output byte totals are checked in CI.

| Work | Layout | Paint and SVG serialization | Output |
| --- | ---: | ---: | ---: |
| Full 80 × 49-cell viewport | 50 ms | 37 ms | 6,243,939 bytes |
| Replacement tile of 80 × 3 cells | 50 ms | 7 ms | 875,448 bytes |

After rebuilding the frame, pass a dirty rectangle to
`painting.display_region(tree.render, rectangle)`. The rectangle is clipped
to the viewport, and the result is empty when they do not intersect. Pass
the resulting patch to `painting.svg_region(patch, palette)`. The SVG
viewport is the tile, in pixels, with the original scene coordinates.

Replace the destination pixels at `patch.bounds.x * 8, patch.bounds.y * 16`
on the retained surface, including transparent pixels. Dirty bounds must
cover both old and new paint, including strokes or other overdraw. The
renderer keeps paint order, opacity groups, and the scene's clip on each
included subtree. CI rasterizes a full frame and its patch and compares the
corresponding pixels.

The host supplies the rectangle. Layout and reconciliation still run for the
whole visible tree. Repaint the whole viewport when scrolling, resizing or
switching palette unless the host can compute correct damage for the change.
