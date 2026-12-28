# Lightbox

Display PNG files and replay a slideshow. The SVG embeds the current image
and preserves its aspect ratio. The terminal shows the image name and
dimensions. Build and run from this directory with Yerux 3.11.0.

```sh
yerux build --native src/main.yx -o /tmp/lightbox
/tmp/lightbox --svg > /tmp/dawn.svg
/tmp/lightbox --play 3 --svg > /tmp/night.svg
/tmp/lightbox --open fixtures/dawn.png --open fixtures/night.png --play 6
```

Supply up to eight images. Each PNG may be up to 4 MiB and 4096 pixels on
either side. The application advances every three playback ticks. A host can
drive playback with its own clock and dispatch the previous, play/pause
and next actions.

PNG, JPEG and trusted local SVG paths can be mixed. The bundled PNG slides
remain the reproducible default.
