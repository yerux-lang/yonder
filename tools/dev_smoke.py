"""Exercise save/rebuild/failure/relaunch with the real Yerux compiler."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

WATCHER = Path(__file__).resolve().with_name("yonder_dev.py")


def wait_for(predicate, log):
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.05)
    raise AssertionError(log.read_text())


def source(marker):
    return f'''import std.env
import std.fs
import std.time
fn main() {{
  let path = env.get("YONDER_STATE").unwrap_or("")
  var count = 0
  let previous = fs.read_to_string(path).unwrap_or("")
  let _ = previous.parse_int(count)
  let _ = fs.write(path, "{{count + 1}}")
  print("{marker}")
  while true {{ time.sleep_ms(100) }}
}}
'''


def main():
    with tempfile.TemporaryDirectory(prefix="yonder-watch-test-") as directory:
        root = Path(directory)
        entry = root / "main.yx"
        state = root / "state"
        log = root / "log"
        entry.write_text(source("initial"))
        with log.open("w") as output:
            child = subprocess.Popen(
                [sys.executable, WATCHER, "--state", state, entry],
                stdout=output, stderr=output,
            )
            try:
                wait_for(lambda: "initial" in log.read_text(), log)
                assert state.read_text() == "1"
                entry.write_text("fn main( ???\n")
                wait_for(lambda: "[yonder:error]" in log.read_text(), log)
                assert state.read_text() == "1"
                assert "[yonder:exit]" not in log.read_text()
                entry.write_text(source("reloaded"))
                wait_for(lambda: "reloaded" in log.read_text(), log)
                assert state.read_text() == "2"
            finally:
                child.send_signal(signal.SIGINT)
                child.wait(timeout=10)
        assert child.returncode == 0, log.read_text()


if __name__ == "__main__":
    main()
