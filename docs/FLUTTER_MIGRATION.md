# Moving a Flutter app to Yonder

Begin with one screen. Port its data and actions, rebuild its widget tree,
then choose an output host. The same state and tests can run headlessly.

| Flutter concept | Yonder concept | Porting change |
| --- | --- | --- |
| `Widget`, `StatelessWidget` | `Widget`, `ui.StatelessWidget` or a builder function | Compose owned widget children with functions. |
| `StatefulWidget`, `State`, `setState` | App struct implementing `ui.StatefulWidget` | Receive typed event kinds and named actions in `set_state`; let dispatch rebuild the frame. |
| `BuildContext`, inherited values | `bindings`, explicit parameters and typed scopes | Pass host services and data into the application. |
| `Key`, `Element` | `ui.keyed`, `ui.Element`, `ui.Tree` | Keep keys unique among siblings and stable across rebuilds. |
| `Row`, `Column`, `Flex`, `Expanded`, `Stack` | `row`, `column`, `flex`, `expanded`, `stack` | Sizes use integer cells. Constraints go down and sizes come back up. |
| `LayoutBuilder`, `SafeArea`, `GridView` | `by_width`, `inset_area`, `grid` or `matrix` | Supply breakpoints and safe insets from your app or host. |
| `ListView.builder`, pinned header, `ScrollController` | `virtual_list`, `pinned_feed`, `scroll.Scroller` | Keep a controlled offset and fixed row height. Use `reveal` where Flutter uses `ensureVisible`. |
| `ThemeData`, `WidgetState`, `Theme.of` | `themes`: `StateStyle`, `States`, `Themes.with` | Name each component style, override only the states that differ and shadow it in a child scope. |
| `onGenerateRoute`, deep links | `links.router`, `Router.open` | Register patterns such as `/notes/:id`; the application reads the validated parameters. |
| `FocusScope`, `FocusTraversalGroup` | `focusgroups` | Trap Tab inside a dialog with `enter` and restore the opener with `release`. |
| `ScrollNotification`, `OverscrollNotification` | `Scroller.take_notifications` | Poll after each scroll to load more rows or show a back-to-top button. |
| `Intl.plural`, `Localizations` fallback | `Catalog.counted`, `locale.bundle` | Put `key.one` and `key.other` in each catalog and list catalogs from specific to general. |
| `Shortcuts`, `Actions` | `shortcuts.table`, `Shortcuts.press` | Bind chords to widget actions; the host reports the chord. |
| `ReorderableListView`, `Dismissible`, `PageView` | `interactions` | Bind reorder handles, forward captured swipe events and keep the selected page in state. |
| `CupertinoSwitch`, `CupertinoPicker`, `CupertinoActionSheet`, `CupertinoNavigationBar` | `adaptive` | Choose Cupertino or Material style when building the widget. Keep selection and visibility in app state. |
| `Image.file`, `BoxFit` | `raster.load`, `raster.cache`, `ui.media_board` | Load local assets, choose a fit, and provide accessible fallback text. |
| `TextEditingController`, `Form` | Controlled fields, `forms`, `textwork` | Route host text edits explicitly, including composition when needed. |
| `Navigator`, `ModalRoute` | `Navigator`, `route_view`, `dialog` | Model route names and restoration data in the app. |
| `CustomPainter`, `Canvas` | `painted_board`, `vector.Picture` | Emit portable drawing commands and render SVG through `painting`. |
| Partial repaint | `painting.display_region`, `painting.svg_region` | Have the host track damage and replace those pixels on its retained surface. |
| `AnimationController`, `Ticker`, `AnimationStatus` | `motion` timelines and host ticks | Pass time from the host or pump ticks deterministically in tests. Poll `take_completed` for status changes. |
| `Semantics`, keyboard focus | `semantic`, `Tree.semantics()`, `focus_next` | Expose semantic nodes through the host accessibility bridge. |
| Development run and inspector | `yonder_dev.py`, `devtools.inspect`, `devtools.frames` | Save simple state, restart after a successful native build, and have the host report frame timing. |
| Linux bundle and web build | `yonder_bundle.py` | Package the Linux executable with desktop metadata or export a rendered SVG preview. |
| `WidgetTester`, golden files | `yonder.test`, ASCII/SVG/PNG captures | Test by action or role, use `enter_text`, `focus`, `scroll` and `shortcut`, and pin renderer settings for captures. |

Native windows, plugin/device APIs, IME outside the GTK entry, raster compositing and
deployment are host responsibilities. Use the [coverage table](../README.md#flutter-reference-coverage)
to scope screens before porting.
