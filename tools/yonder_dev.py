#!/usr/bin/env python3
"""Rebuild a Yonder executable on save and restart it with a stable state path."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def log(event, message):
    print(f"[yonder:{event}] {message}", file=sys.stderr, flush=True)


def snapshot(roots):
    stamp = {}
    for root in roots:
        candidates = root.rglob("*") if root.is_dir() else (root,)
        for path in candidates:
            if path.suffix not in {".yx", ".toml", ".lock", ".py", ".svg", ".png"}:
                continue
            if any(part in {".git", ".yerux", "target", "__pycache__"} for part in path.relative_to(root.parent).parts):
                continue
            try:
                if path.is_file():
                    stat = path.stat()
                    stamp[path] = (stat.st_mtime_ns, stat.st_size, stat.st_ino)
            except FileNotFoundError:
                pass
    return stamp


def stop(child):
    if child is None or child.poll() is not None:
        return
    child.terminate()
    try:
        child.wait(timeout=2)
    except subprocess.TimeoutExpired:
        child.kill()
        child.wait()


def watch(ns):
    entry = ns.entry.resolve()
    cwd = next((p for p in entry.parents if (p / "yerux.toml").is_file()), entry.parent)
    state = ns.state.resolve()
    state.parent.mkdir(parents=True, exist_ok=True)
    roots = [entry.parent, cwd / "yerux.toml", cwd / "yerux.lock", *ns.watch]
    env = {**os.environ, "YONDER_STATE": str(state)}
    with tempfile.TemporaryDirectory(prefix="yonder-dev-") as tmp:
        binary = Path(tmp) / "app"
        candidate = Path(tmp) / "candidate"
        child = None
        seen = None
        try:
            while True:
                if child is not None and child.poll() is not None:
                    log("exit", str(child.returncode))
                    child = None
                stamp = snapshot(roots)
                if stamp != seen:
                    time.sleep(0.12)
                    seen = snapshot(roots)
                    log("build", str(entry))
                    started = time.monotonic()
                    try:
                        result = subprocess.run(
                            [ns.yerux, "build", "--native", str(entry), "-o", str(candidate)],
                            cwd=cwd, check=False, timeout=120,
                        )
                    except subprocess.TimeoutExpired:
                        log("error", "build timed out")
                    else:
                        if result.returncode == 0:
                            candidate.replace(binary)
                            stop(child)
                            args = [str(binary), *ns.arguments]
                            child = subprocess.Popen(args, cwd=cwd, env=env)
                            log("run", f"pid {child.pid} after {(time.monotonic() - started) * 1000:.0f} ms")
                        else:
                            log("error", f"build exited {result.returncode}")
                time.sleep(0.15)
        finally:
            stop(child)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=Path(".yonder/state.json"))
    parser.add_argument("--watch", type=Path, action="append", default=[], help="extra path to watch")
    parser.add_argument("--yerux", default=os.environ.get("YERUX_BIN", "yerux"))
    parser.add_argument("entry", type=Path)
    parser.add_argument("arguments", nargs=argparse.REMAINDER, help="arguments passed to the application")
    ns = parser.parse_args()
    ns.watch = [p.resolve() for p in ns.watch]
    if not ns.entry.is_file():
        parser.error(f"no source file at {ns.entry}")
    try:
        watch(ns)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
