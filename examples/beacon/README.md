# Beacon Survey

Survey a 6 × 6 grid and find all 30 safe signals. A number shows how many
of the eight neighboring sites contain interference. A dot marks a clear
neighborhood. The first landing and its neighbors are safe. Turn on flag
mode to mark a suspected hazard, or start a new grid to play another seed.

```sh
yerux build --native src/main.yx -o ./beacon
./beacon --svg > beacon.svg
./beacon --play
```

In play mode, enter a row and column from 1 to 6, such as `3 3`. Use
`flag` to toggle marking, `new` for a fresh grid, or `quit` to exit.
