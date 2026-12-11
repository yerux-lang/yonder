"""Verify executable, icon, reproducible bytes, and portable static export."""
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

BUNDLER = Path(__file__).resolve().with_name("yonder_bundle.py")


def main():
    with tempfile.TemporaryDirectory(prefix="yonder-bundle-test-") as directory:
        root = Path(directory)
        scene = root / "scene.svg"
        scene.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8"/>')
        elf = root / "hello"
        source = root / "hello.yx"
        source.write_text('fn main() { print("hello from the bundle") }\n')
        subprocess.run(["yerux", "build", "--native", source, "-o", elf], check=True)
        linux = ["linux", "--id", "yhello", "--terminal", "--title", "Yhello", "--icon", scene, elf]
        linux_tar = root / "hello.tar.gz"
        for name in (linux_tar, root / "copy.tar.gz"):
            subprocess.run([sys.executable, BUNDLER, *linux, "-o", name], check=True)
        assert linux_tar.read_bytes() == (root / "copy.tar.gz").read_bytes()
        with tarfile.open(linux_tar) as bundle:
            assert set(bundle.getnames()) == {
                "bin/yhello", "share/applications/yhello.desktop",
                "share/icons/hicolor/scalable/apps/yhello.svg",
            }
            binary = bundle.getmember("bin/yhello")
            assert binary.mode == 0o755 and binary.mtime == 0.0
            packed = root / "packed"
            packed.write_bytes(bundle.extractfile(binary).read())
            packed.chmod(0o755)
            assert subprocess.check_output([packed], text=True) == "hello from the bundle\n"
            desktop = bundle.extractfile("share/applications/yhello.desktop").read()
            assert b"Exec=yhello\nIcon=yhello\nTerminal=true\n" in desktop
        web = root / "site.tar.gz"
        subprocess.run([sys.executable, BUNDLER, "web", "--title", "Y < Hello", scene, "-o", web], check=True)
        with tarfile.open(web) as bundle:
            assert bundle.extractfile("scene.svg").read() == scene.read_bytes()
            index = bundle.extractfile("index.html").read()
            assert b'img src="scene.svg" alt="Y &lt; Hello"' in index
        rejected = subprocess.run(
            [sys.executable, BUNDLER, "linux", "--id", "../oops", "--icon", scene,
             "--title", "Bad", elf, "-o", web], capture_output=True,
        )
        assert rejected.returncode and b"id must" in rejected.stderr
        assert os.path.isfile(web)


if __name__ == "__main__":
    main()
