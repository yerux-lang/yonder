#!/usr/bin/env python3
"""Package a Linux executable or static SVG scene as a reproducible tar.gz."""
import argparse
import gzip
import html
import io
import os
from pathlib import Path
import re
import tarfile
import tempfile
import xml.etree.ElementTree as ET


def archive(output, files):
    with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as temporary:
        staged = Path(temporary.name)
        try:
            with gzip.GzipFile(filename="", mode="wb", fileobj=temporary, mtime=0) as compressed:
                with tarfile.open(fileobj=compressed, mode="w", format=tarfile.PAX_FORMAT) as bundle:
                    for name, (data, mode) in sorted(files.items()):
                        info = tarfile.TarInfo(name)
                        info.size, info.mode = len(data), mode
                        bundle.addfile(info, io.BytesIO(data))
            temporary.close()
            os.replace(staged, output)
        finally:
            staged.unlink(missing_ok=True)


def linux(ns):
    program = ns.binary.read_bytes()
    if program[:4] != b"\x7fELF":
        raise ValueError("bundle requires a Linux ELF executable")
    suffix = ns.icon.suffix.lower()
    if suffix not in (".png", ".svg"):
        raise ValueError("icon must be PNG or SVG")
    if not re.fullmatch(r"[a-z][a-z0-9.-]{0,62}", ns.id):
        raise ValueError("id must start with a lowercase letter and use lowercase letters, digits, dots or hyphens")
    if any(ord(c) < 32 or c in "\\" for c in ns.title):
        raise ValueError("title must be a single line without control characters or backslashes")
    desktop = (
        f"[Desktop Entry]\nType=Application\nName={ns.title}\nExec={ns.id}\n"
        f"Icon={ns.id}\nTerminal={'true' if ns.terminal else 'false'}\n"
    )
    icons = "scalable" if suffix == ".svg" else "256x256"
    return {
        f"bin/{ns.id}": (program, 0o755),
        f"share/applications/{ns.id}.desktop": (desktop.encode(), 0o644),
        f"share/icons/hicolor/{icons}/apps/{ns.id}{suffix}": (ns.icon.read_bytes(), 0o644),
    }


def web(ns):
    svg = ns.scene.read_bytes()
    if ET.fromstring(svg).tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("scene must be an SVG document")
    title = html.escape(ns.title, quote=True)
    index = (
        '<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{title}</title>\n"
        "<style>body{margin:0}img{display:block;max-width:100%;height:auto}</style>\n"
        f'<main><img src="scene.svg" alt="{title}"></main>\n'
    )
    return {"index.html": (index.encode(), 0o644), "scene.svg": (svg, 0o644)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="format", required=True)
    desktop = commands.add_parser("linux", help="ELF executable, desktop entry and icon")
    desktop.add_argument("--id", required=True)
    desktop.add_argument("--icon", type=Path, required=True)
    desktop.add_argument("--terminal", action="store_true")
    desktop.add_argument("binary", type=Path)
    static = commands.add_parser("web", help="SVG scene and static HTML")
    static.add_argument("scene", type=Path)
    for command in (desktop, static):
        command.add_argument("--title", required=True)
        command.add_argument("-o", "--output", type=Path, required=True)
    ns = parser.parse_args()
    try:
        files = linux(ns) if ns.format == "linux" else web(ns)
        archive(ns.output, files)
    except (ValueError, OSError, ET.ParseError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
