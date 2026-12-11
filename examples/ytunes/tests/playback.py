"""Exercise the native player with two generated PCM files and a fake audio sink."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave


def test_player(binary: str) -> None:
    with tempfile.TemporaryDirectory(prefix="ytunes-") as tmp:
        root = Path(tmp)
        library = root / "local library"
        library.mkdir()
        names = ["01 Dawn.wav", "02 Orbit.wav"]
        for name in names:
            with wave.open(str(library / name), "wb") as track:
                track.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                track.writeframes(b"\0\0" * 400)
        (library / "ignore.txt").write_text("not audio")
        sink = root / "audio sink"
        sink.write_text(
            "#!/usr/bin/env python3\n"
            "import os, pathlib, sys, wave\n"
            "assert len(sys.argv) == 3 and sys.argv[1] == '--'\n"
            "with wave.open(sys.argv[2]) as track:\n"
            "    assert track.getnframes() == 400\n"
            "with open(os.environ['PLAY_LOG'], 'a') as log:\n"
            "    print(pathlib.Path(sys.argv[2]).name, file=log)\n"
        )
        sink.chmod(0o700)
        log = root / "played"
        env = {**os.environ, "YONDER_PLAYER": str(sink), "PLAY_LOG": str(log)}
        played = subprocess.run(
            [binary, "--library", str(library), "--play"],
            capture_output=True, check=True, text=True, env=env, timeout=10,
        )
        assert sorted(log.read_text().splitlines()) == names
        assert all(name in played.stdout for name in names)
        assert "Stopped" in played.stdout and "ignore.txt" not in played.stdout
        live = subprocess.run(
            [binary, "--library", str(library), "--interactive"],
            input="press queue:1\npress view\nshow\npress remove:0\nquit\n",
            capture_output=True, check=True, text=True, env=env, timeout=10,
        )
        assert "Up next (1)" in live.stderr and "Up next (0)" in live.stdout


if __name__ == "__main__":
    test_player(sys.argv[1])
