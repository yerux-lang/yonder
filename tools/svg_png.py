#!/usr/bin/python3
"""Rasterize an SVG to PNG without a GTK window or display server."""

import argparse
from pathlib import Path

import gi

gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf


def convert(source, destination):
    loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
    with source.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            loader.write(chunk)
    loader.close()
    pixbuf = loader.get_pixbuf()
    pixbuf.savev(str(destination), "png", [], [])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    convert(args.source, args.destination)
