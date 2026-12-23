# Painting dirty regions

Build and run the benchmark with Yerux 2.1.2 from the package root.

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
| Full 80 × 49-cell viewport | 45 ms | 37 ms | 6,243,939 bytes |
| Replacement tile of 80 × 3 cells | 43 ms | 6 ms | 875,448 bytes |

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

## Pixel frames

`bench/pixels.yx` draws a mixed 80 by 24 cell screen (24 rows of text, with buttons and a fade) with Yolk. On Linux
x86-64 (AMD Ryzen 5 4600H), Yerux 3.2.7 native backend, three runs agreed within 2 ms:

| Work | Time |
| --- | ---: |
| Full frame, 640 by 384 pixels (first and warm) | 54 ms |
| Replacement tile of 80 by 3 cells (`pixels_region`) | 3 ms |
| PNG encoding of the full frame (131,077 bytes) | 145 ms |
| Glyph cache after the frame | 15,420 bytes (cap 4,194,304) |

The dirty-region tile is the cheap path: `display_region` followed by `pixels_region` stays well under the 16 ms
budget, and the full frame is under 100 ms. Drawing cost grows with the number of covered pixels and text runs;
every Yolk cap still applies (see the Yolk package's limits), and a draw step that exceeds one is skipped and counted.

## 1.0.0 measurements

On Linux x86-64 (AMD Ryzen 5 4600H), using Yerux 2.1.2 with the native backend, the table reports medians
of three invocations of each executable. Timings exclude compilation and are informational in CI.

| Workload | Median | Work checked |
| --- | ---: | --- |
| Scroll a 10,000-item virtual list and render 200 frames | 11.68 ms | 4,899 rows built |
| 1,500 full paints | 44 ms layout + 35 ms paint | 6,243,939 SVG bytes |
| 1,500 dirty-tile paints | 44 ms layout + 6 ms paint | 875,448 SVG bytes |
| 1,000 alternating reversals of 120 keyed siblings | 142 ms | element identity retained across each rebuild |

The reversal includes reconciliation and layout. It reuses both widget descriptions and does no painting,
so it isolates rebuild cost from widget construction and SVG encoding.

```sh
yerux build --native bench/list.yx -o /tmp/yonder-list
yerux build --native bench/reconcile.yx -o /tmp/yonder-reconcile
for run in 1 2 3; do /tmp/yonder-list; /tmp/yonder-reconcile; done
```
