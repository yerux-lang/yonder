# Feed reader

Open a local JSON Feed file with Yerux 3.11.0.

```sh
yerux build --native src/main.yx -o ./feedreader
./feedreader
./feedreader --open fixtures/dispatch.json --search market
./feedreader --open fixtures/dispatch.json --item garden --svg > feed.svg
```

The reader displays the feed title, a pinned list of headlines and a scrollable
reading pane. A host can use the scene to search with autocomplete, browse with
the pointer, mark an article as read and filter for unread articles. Read state
lasts for the session. The loader reads `content_text` or falls back to
`summary`. It accepts local files and displays article links as plain text.
