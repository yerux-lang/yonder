"""Exercise the desktop protocol with real input and restart the Yerux process."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory


@contextmanager
def connect(executable, store):
    with subprocess.Popen(
        ["timeout", "--kill-after=2s", "20s", executable, "--desk", str(store)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8",
        start_new_session=True,
    ) as process:
        def send(op, **payload):
            process.stdin.write(json.dumps({"op": op, **payload}) + "\n")
            process.stdin.flush()
            reply = json.loads(process.stdout.readline())
            assert "error" not in reply, reply
            return reply

        try:
            yield send
        finally:
            process.stdin.close()
            try:
                assert process.wait(timeout=5) == 0
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=2)
                raise


def coordinates(frame, action):
    hit = next(item for item in frame["targets"] if item["action"] == action)
    return {"x": hit["x"], "y": hit["y"]}


def tap(send, frame, action, when):
    where = coordinates(frame, action)
    send("down", ms=when, **where)
    return send("up", ms=when + 10, **where)


def settle(send, now):
    for tick in range(7):
        send("tick", ms=now + tick * 24)
    return send("frame", ms=now + 7 * 24)


def main(executable):
    with TemporaryDirectory() as directory:
        store = Path(directory) / "tasks.json"
        with connect(executable, store) as send:
            frame = send("frame")
            assert "Task Desk" in frame["svg"]
            assert any(node["label"] == "Task Desk" for node in frame["semantics"])
            action = next(node for node in frame["semantics"] if node["action"] == "new")
            assert action["role"] == "button"
            frame = send("semantic", id=action["id"], ms=200)
            assert frame["route"] == "editor"
            frame = settle(send, 300)
            frame = tap(send, frame, "title", 500)
            assert frame["editing"]
            send("text", value="First & second")
            send("submit", value="First & second")
            frame = settle(send, 700)
            assert "First &amp; second" in frame["svg"]

            card = coordinates(frame, "task:1")
            destination = coordinates(frame, "complete-drop")
            send("down", ms=900, **card)
            send("move", ms=935, **destination)
            frame = send("up", ms=960, **destination)
            assert "[x] First &amp; second" in frame["svg"]

        assert json.loads(store.read_text())["tasks"] == [
            {"id": 1, "title": "First & second", "done": True}
        ]
        with connect(executable, store) as send:
            frame = send("frame")
            assert "[x] First &amp; second" in frame["svg"]
            frame = tap(send, frame, "task:1", 100)
            assert frame["route"] == "tasks"
            frame = send("tick", ms=411)
            assert frame["route"] == "editor"
            frame = settle(send, 450)
            tap(send, frame, "delete", 640)
            frame = settle(send, 720)
            assert "First &amp; second" not in frame["svg"]
        assert json.loads(store.read_text())["tasks"] == []


        store.write_text(json.dumps({"version": 1, "tasks": [
            {"id": i, "title": f"Touch row {i:02}", "done": False}
            for i in range(1, 25)
        ]}))
        with connect(executable, store) as send:
            frame = send("frame")
            pos = coordinates(frame, "task:4")
            coords = {"x": pos["x"], "y": pos["y"], "px": pos["x"] * 8}
            y = pos["y"] * 16
            send("touch-down", id=11, first=True, py=y, ms=100, **coords)
            send("touch-down", id=22, py=y + 20, ms=101, **coords)
            assert send("touch-move", id=11, py=y - 32, ms=121, **coords)["svg"] != frame["svg"]
            send("touch-up", id=22, ms=122)
            moved = send("touch-move", id=11, py=y - 64, ms=140, **coords)
            send("touch-up", id=11, ms=150)
            coast = send("tick", ms=198)
            assert coast["svg"] != moved["svg"], coast
            send("cancel", ms=200)
            assert send("tick", ms=250) == {}


if __name__ == "__main__":
    main(sys.argv[1])
