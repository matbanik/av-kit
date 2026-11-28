"""Row 3 (AC-175.7): a source-run backend finds the repo's Deno and downloads through it.

`dev-backend-check.py --out R` starts `uv run python -m avkit_api` with random tokens, `--port 0`
and a fresh `R/dev-app-data`, waits for `AVKIT_READY port=…`, records `GET /health/dependencies`
to `R/ram-row3-health.json`, points `downloader.path` at `R/dev-download`, adds a 19 s public
video as 360p audio only, starts the queue and polls the job for at most 180 s, recording it to
`R/ram-row3-job.json`. It never sets or reads a cookie mode. It stops only the process tree of the
pid it started.

Last line and exit code:
- `dev-backend: ok source=bundled path=<…> status=completed` (0)
- `dev-backend: FAIL <reason>` (1): the runtime reading is wrong, or the backend misbehaves
- `dev-backend: INCOMPLETE VERIFICATION <reason>` (3): the network, DNS or YouTube refused the
  download (the job's `error_message` or terminal status), or no answer within the bound (S6)

`--selftest` runs the same code against a fake backend for each outcome.
"""

from __future__ import annotations

import argparse
import json
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from collections import deque
from collections.abc import Sequence
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

VIDEO_URL = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
READY_RE = re.compile(r"AVKIT_READY port=(\d+)")
DENO_SUFFIX = "packaging\\deno-win64\\deno.exe"
READY_TIMEOUT_S = 120.0
JOB_TIMEOUT_S = 180.0
POLL_S = 2.0
TERMINAL = {"Done", "Failed", "Skipped", "QualityBlocked", "AgeRestricted", "Cancelled"}


class Outcome(Exception):
    def __init__(self, code: int, line: str) -> None:
        super().__init__(line)
        self.code = code
        self.line = line


def fail(reason: str) -> Outcome:
    return Outcome(1, f"dev-backend: FAIL {reason}")


def incomplete(reason: str) -> Outcome:
    return Outcome(3, f"dev-backend: INCOMPLETE VERIFICATION {reason}")


class Backend:
    def __init__(self, command: Sequence[str], app_data: Path, cwd: Path) -> None:
        self.token = secrets.token_hex(16)
        self.log: deque[str] = deque(maxlen=200)
        argv = [
            *command,
            "--token",
            self.token,
            "--mcp-token",
            secrets.token_hex(16),
            "--port",
            "0",
            "--app-data",
            str(app_data),
        ]
        self.proc = subprocess.Popen(
            argv,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.port = self._wait_ready()
        threading.Thread(target=self._drain, daemon=True).start()
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _wait_ready(self) -> int:
        assert self.proc.stdout is not None
        deadline = time.monotonic() + READY_TIMEOUT_S
        while time.monotonic() < deadline:
            line = self.proc.stdout.readline()
            if not line:
                break
            self.log.append(line.rstrip())
            match = READY_RE.search(line)
            if match:
                return int(match.group(1))
        self.stop()
        raise fail(f"no AVKIT_READY line; tail {list(self.log)[-10:]}")

    def _drain(self) -> None:
        assert self.proc.stdout is not None
        for line in self.proc.stdout:
            self.log.append(line.rstrip())

    def call(self, method: str, path: str, body: Any = None) -> Any:
        data = None if body is None else json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/v1{path}",
            data=data,
            method=method,
            headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"},
        )
        try:
            with self.opener.open(req, timeout=60) as resp:
                raw = resp.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as exc:
            raise fail(f"{method} {path} -> {exc.code}: {exc.read()[:300]!r}") from exc

    def stop(self) -> None:
        """Stop the started pid and its own children only (`taskkill /T` on that pid)."""
        if self.proc.poll() is not None:
            return
        if sys.platform == "win32":
            subprocess.run(
                ["taskkill", "/PID", str(self.proc.pid), "/T", "/F"],
                capture_output=True,
                check=False,
            )
        else:
            self.proc.terminate()
        try:
            self.proc.wait(timeout=20)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait(timeout=20)


def fresh_dir(out: Path, name: str) -> Path:
    path = (out / name).resolve()
    if path.parent != out.resolve():
        raise fail(f"{path} is outside {out}")
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    return path


def check(
    out: Path,
    command: Sequence[str],
    cwd: Path,
    job_timeout_s: float = JOB_TIMEOUT_S,
    poll_s: float = POLL_S,
) -> str:
    out.mkdir(parents=True, exist_ok=True)
    app_data = fresh_dir(out, "dev-app-data")
    download_dir = fresh_dir(out, "dev-download")
    backend = Backend(command, app_data, cwd)
    try:
        health = backend.call("GET", "/health/dependencies")
        (out / "ram-row3-health.json").write_text(json.dumps(health, indent=2), encoding="utf-8")
        runtime = (health or {}).get("js_runtime") or {}
        path = str(runtime.get("path") or "")
        if runtime.get("available") is not True:
            raise fail(f"js_runtime not available: {runtime}")
        if runtime.get("source") != "bundled":
            raise fail(f"js_runtime source {runtime.get('source')!r}, want 'bundled'")
        if not path.replace("/", "\\").lower().endswith(DENO_SUFFIX.lower()):
            raise fail(f"js_runtime path {path!r} does not end {DENO_SUFFIX}")

        backend.call("PUT", "/settings/downloader", {"path": str(download_dir)})
        created = backend.call(
            "POST", "/downloads", {"url": VIDEO_URL, "quality": "360p", "audio_only": True}
        )
        items = (created or {}).get("items") or []
        if len(items) != 1:
            raise fail(f"POST /downloads gave {len(items)} items")
        job_id = items[0]["id"]
        backend.call("POST", "/downloads/start")

        job: dict[str, Any] = items[0]
        deadline = time.monotonic() + job_timeout_s
        while time.monotonic() < deadline:
            job = backend.call("GET", f"/downloads/{job_id}")
            if job.get("status") in TERMINAL:
                break
            time.sleep(poll_s)
        (out / "ram-row3-job.json").write_text(json.dumps(job, indent=2), encoding="utf-8")
        status = job.get("status")
        if status == "Done":
            return f"dev-backend: ok source=bundled path={path} status=completed"
        if status in TERMINAL:
            raise incomplete(f"status={status} error_message={job.get('error_message')!r}")
        raise incomplete(f"no terminal status within {job_timeout_s:g} s (last {status!r})")
    finally:
        backend.stop()


# --- selftest: a fake backend --------------------------------------------------------------


def fake_server(scenario: str, argv: list[str]) -> None:
    token = argv[argv.index("--token") + 1]
    polls = {"n": 0}
    runtime = {
        "available": True,
        "name": "deno",
        "path": "C:\\repo\\packaging\\deno-win64\\deno.exe",
        "version": "2.9.8",
        "source": "bundled",
        "solver": True,
    }
    if scenario == "wrong-source":
        runtime = {**runtime, "source": "path", "path": "C:\\bin\\deno.exe"}
    job = {"id": "j1", "status": "Pending", "error_message": None}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args: object) -> None:
            return

        def _send(self, payload: Any, code: int = 200) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _route(self) -> None:
            if self.headers.get("Authorization") != f"Bearer {token}":
                self._send({"error": "auth"}, 401)
                return
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(length) or b"null")
            path = self.path
            if self.command == "GET" and path == "/api/v1/health/dependencies":
                self._send({"yt_dlp": {"available": True}, "js_runtime": runtime})
            elif self.command == "PUT" and path == "/api/v1/settings/downloader":
                self._send({} if set(body) == {"path"} else {"error": "leaf"}, 200)
            elif self.command == "POST" and path == "/api/v1/downloads":
                ok = body == {"url": VIDEO_URL, "quality": "360p", "audio_only": True}
                self._send({"items": [job]} if ok else {"error": "body"}, 201 if ok else 422)
            elif self.command == "POST" and path == "/api/v1/downloads/start":
                self._send({}, 202)
            elif self.command == "GET" and path == "/api/v1/downloads/j1":
                polls["n"] += 1
                if polls["n"] >= 2 and scenario == "ok":
                    job["status"] = "Done"
                elif polls["n"] >= 2 and scenario == "refused":
                    job["status"] = "Failed"
                    job["error_message"] = "Unable to download webpage: getaddrinfo failed"
                elif polls["n"] >= 2:
                    job["status"] = "Downloading"
                self._send(job)
            else:
                self._send({"error": "route"}, 404)

        do_GET = do_PUT = do_POST = _route

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    print(f"AVKIT_READY port={server.server_address[1]} instance=fake", flush=True)
    server.serve_forever()


def selftest() -> int:
    want = {
        "ok": (0, "dev-backend: ok source=bundled path="),
        "wrong-source": (1, "dev-backend: FAIL js_runtime source 'path'"),
        "refused": (3, "dev-backend: INCOMPLETE VERIFICATION status=Failed"),
        "stuck": (3, "dev-backend: INCOMPLETE VERIFICATION no terminal status"),
    }
    wrong: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        for scenario, (code, prefix) in want.items():
            out = Path(tmp) / scenario
            command = [sys.executable, str(Path(__file__).resolve()), "--fake-server", scenario]
            try:
                line, got = check(out, command, Path(tmp), job_timeout_s=1.5, poll_s=0.1), 0
            except Outcome as exc:
                line, got = exc.line, exc.code
            recorded = (out / "ram-row3-health.json").is_file()
            ok = got == code and line.startswith(prefix) and recorded
            print(f"selftest {scenario}: exit {got} {line!r} health_recorded={recorded}")
            if not ok:
                wrong.append(scenario)
    print(f"dev-backend selftest: {len(want)} case(s), {len(wrong)} wrong: {wrong}")
    return 1 if wrong else 0


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "--fake-server":
        fake_server(argv[1], argv)
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--selftest", action="store_true")
    group.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    repo = Path(__file__).resolve().parents[4]
    try:
        line, code = check(args.out, ["uv", "run", "python", "-m", "avkit_api"], repo), 0
    except Outcome as exc:
        line, code = exc.line, exc.code
    print(line)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
