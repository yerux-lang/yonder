"""Run the native notebook server and two independent native clients."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import http.client
import json
from pathlib import Path
import select
import subprocess
import sys
import tempfile


@contextmanager
def serve(binary, data):
    with subprocess.Popen(
        [binary, "0", data], text=True, stdout=subprocess.PIPE,
    ) as server:
        try:
            ready, _, _ = select.select([server.stdout], [], [], 10)
            assert ready, "server did not announce a listening port"
            announcement = server.stdout.readline().strip()
            assert announcement.startswith("listening "), announcement
            yield int(announcement.split()[1])
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()


def request(port, method="GET", payload="", content_type="application/json"):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        conn.request(method, "/notebook", payload, {"Content-Type": content_type})
        response = conn.getresponse()
        return response.status, json.loads(response.read())
    finally:
        conn.close()


def client(binary, cache, port, commands):
    return subprocess.run(
        [binary, "--cache", cache, "--port", str(port), "--interactive"],
        input=commands, text=True, capture_output=True, check=True, timeout=10,
    )


def main(app, server):
    with tempfile.TemporaryDirectory(prefix="ynotesync-test-") as directory:
        root = Path(directory)
        local = root / "local.json"
        peer = root / "peer.json"
        data = root / "remote.json"
        with serve(server, data) as port:
            first = client(app, local, port, 'new Trip\nbody "Café\u2009🎵\\nTrain at 7"\nsync\nquit\n')
            assert "revision 1" in first.stdout and not first.stderr, first
            assert local.stat().st_mode & 0o777 == 0o600
            pulled = client(app, peer, port, "sync\nquit\n")
            assert "Train at 7" in pulled.stdout and not pulled.stderr
            assert request(port, "PUT", "{}", "text/plain")[0] == 415
            assert request(port, "PUT", "{}")[0] == 400

            offline = client(app, local, port, "rename Offline edit\nquit\n")
            assert "Unsynced" in offline.stdout
            competing = client(app, peer, port, "rename Remote edit\nsync\nquit\n")
            assert "revision 2" in competing.stdout and not competing.stderr
            before = local.read_bytes()
            conflict = client(app, local, port, "sync\nquit\n")
            assert "Conflict: local edits kept" in conflict.stderr and local.read_bytes() == before
            assert json.loads(before)["notes"][0]["title"] == "Offline edit"

            recovered = client(app, local, port, "use-remote\nquit\n")
            assert "Remote edit" in recovered.stdout and not recovered.stderr
            assert not json.loads(local.read_bytes())["pending"]

            status, current = request(port)
            assert status == 200 and current["revision"] == 2 and "pending" not in current
            with ThreadPoolExecutor(max_workers=2) as threads:
                tasks = [threads.submit(request, port, "PUT", json.dumps(current)) for _ in range(2)]
                assert sorted(task.result()[0] for task in tasks) == [200, 409]

        with serve(server, data) as port:
            status, saved = request(port)
            assert status == 200 and saved["revision"] == 3
            assert saved["notes"][0] == {"id": 1, "title": "Remote edit", "body": "Café\u2009🎵\nTrain at 7"}


if __name__ == "__main__":
    main(*sys.argv[1:])
