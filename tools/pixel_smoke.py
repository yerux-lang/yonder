#!/usr/bin/python3
"""Verify the headless SVG rasterizer and the Lightbox PNG embedding."""

from base64 import b64decode
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from svg_png import GdkPixbuf, convert


def rgba(pixbuf, x, y):
    start = pixbuf.get_rowstride() * y + pixbuf.get_n_channels() * x
    return pixbuf.get_pixels()[start:start + 3]


def main():
    root = Path(__file__).resolve().parents[1]
    with TemporaryDirectory() as directory:
        output = Path(directory) / "frame.png"
        fixture = root / "tests" / "fixtures"
        convert(fixture / "raster.svg", output)
        actual = GdkPixbuf.Pixbuf.new_from_file(str(output))
        expected = GdkPixbuf.Pixbuf.new_from_file(str(fixture / "raster.png"))
        assert actual.get_width() == actual.get_height() == 16
        assert actual.get_pixels() == expected.get_pixels()

        example = root / "examples" / "lightbox"
        svg = example / "golden" / "demo.svg"
        image = ElementTree.parse(svg).find(".//{http://www.w3.org/2000/svg}image")
        data = image.attrib["{http://www.w3.org/1999/xlink}href"]
        assert b64decode(data.split(",", 1)[1], validate=True) == (example / "fixtures" / "dawn.png").read_bytes()
        convert(svg, output)
        viewer = GdkPixbuf.Pixbuf.new_from_file(str(output))
        assert viewer.get_width() == 448 and viewer.get_height() == 368
        assert rgba(viewer, 160, 120) == bytes.fromhex("ffc184")

        convert(Path(sys.argv[1]), output)
        media = GdkPixbuf.Pixbuf.new_from_file(str(output))
        assert (media.get_width(), media.get_height()) == (80, 32)
        jpeg_pixel = rgba(media, 20, 16)
        assert all(abs(actual - expected) <= 4 for actual, expected in zip(jpeg_pixel, (8, 120, 85)))
        assert rgba(media, 68, 16) == bytes.fromhex("087855")

        convert(Path(sys.argv[2]), output)
        full = GdkPixbuf.Pixbuf.new_from_file(str(output))
        convert(Path(sys.argv[3]), output)
        patch = GdkPixbuf.Pixbuf.new_from_file(str(output))
        assert (patch.get_width(), patch.get_height()) == (56, 16)
        for y in range(16):
            for x in range(56):
                assert rgba(patch, x, y) == rgba(full, x + 16, y + 16), (x, y)


if __name__ == "__main__":
    main()
