# Archive queue

This example builds a compact upload queue. Its controls flow onto a second line,
a simulated pointer drag reveals the final steps, and a scheduled upload reaches
60%, holds during a receipt check, then finishes. The demo enables quiet mode
using the same focus and activation API a keyboard host would call.

Run `yerux run --native src/main.yx` from this directory to print the final frame.
Build the executable and pass `--svg` to emit the SVG. The checked-in captures
are reproduced by the root `check.sh`.
