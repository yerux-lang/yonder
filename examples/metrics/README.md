# Traffic dashboard

```sh
yerux build --native src/main.yx -o ./metrics
./metrics --svg > dashboard.svg
./metrics --touch --svg > touch.svg
```

The charts render seven days of sample visits or orders as bars and a line.
The screen has a series selector, a discrete zoom slider and a calendar that
sets the displayed reference date. Text frames include the underlying values.
The `--touch` replay feeds contact IDs, chart-local coordinates and timestamps
to Yonder and redraws after both a pinch and an inertial pan.
