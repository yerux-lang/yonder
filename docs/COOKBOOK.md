# Cookbook

| Recipe | Pattern | Working example |
| --- | --- | --- |
| Resize a two-pane screen | Use `expanded` to distribute space among `row` children. Use `by_width` when the whole composition changes. | [Ynotes](../examples/ynotes/), [Beacon](../examples/beacon/) |
| Render thousands of rows | Keep count and first row in state. Build fixed-height visible rows with `virtual_list`; use `pinned_feed` for wheel events and a header. | [Feed Reader](../examples/feedreader/) |
| Edit a field across rebuilds | Use a stable key, a controlled value and a distinct action. Copy the change into state. Use `forms.Form` for field diagnostics and first-invalid focus. | [Ysettings](../examples/ysettings/) |
| Switch palette | Keep one dark flag in state, use `skin.standard(dark)`, and render with the tokens' palette through `painting.svg_scheme`. | [Ysettings](../examples/ysettings/) |
| Open a modal | Keep an open flag, wrap the underlying tree in `ui.dialog`, and reset the flag on its dismiss action. | [Ysettings](../examples/ysettings/) |
| Draw a chart | Use `painted_board` with a `vector.Picture` sized for the chart. Expose a label or numerical summary in the regular tree. | [Metrics](../examples/metrics/) |
| Preserve keyboard focus | Give dynamic siblings stable keys and retain a semantic action when rebuilding. Inspect `Tree.semantics()` and test focus with `focus_next`. | [Task Desk](../examples/taskdesk/) |
| Test output without a desktop | Drive actions with `ui.press` and real field events with `ui.edit`. Compare captures with `yonder.test` or reproduce the example goldens with `bash check.sh`. | [Ynotes](../examples/ynotes/), [Lightbox](../examples/lightbox/) |
