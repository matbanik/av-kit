"""Session 107 rows 6 and 9 on DELL-7020: run-check.py under the D-1685 host-parity rule (D-1633).

Usage: ``dell-parity.py CONSOLE --baseline SUMMARY -- RUN-CHECK-OPTIONS...`` or ``--selftest``.

DELL-7020 fails rows that the mini-air passes, in files this plan does not touch (Session 108
D-1685: no .NET 8 Desktop Runtime for the capture picker stub). This script accepts such a row
only when all of these hold:

* it is a main-stage ``new`` row of this run's ``summary.json``;
* the baseline ``summary.json`` (Session 108's DELL-7020 Green run, which held this plan's specs)
  lists a ``new`` row with the same file, title and status;
* its file is not one of this plan's spec files (``OWN_FILES``).

It then copies the run's ``summary.json`` without the accepted rows, and the main and gated
reports unchanged, into a temporary folder, and runs ``run-check.py``'s own ``check`` on a
console line naming that folder. With ``--expect-green`` the one problem it may forgive is the
run's ``new-failures exit=40``, and only when no row is left in the main or the gated ``new``
after the accepted rows are removed. Every other problem fails. It names no test.
"""

from __future__ import annotations

import importlib.util
import json
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
OWN_FILES = ("settings.test.ts", "copy-system-clipboard.test.ts", "app-menu.test.ts")
LABEL = "dell-7020"


def _run_check():
    spec = importlib.util.spec_from_file_location("run_check", HERE / "run-check.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _key(row: dict) -> tuple[str, str, str]:
    return (
        pathlib.PurePath(str(row.get("file", ""))).name,
        str(row.get("title")),
        str(row.get("status")),
    )


def parity(console: pathlib.Path, baseline: pathlib.Path, argv: list[str]) -> list[str]:
    rc = _run_check()
    m = rc.last_line(console)
    if m is None:
        return [f"dell-parity: no e2e-remote line in {console}"]
    folder = pathlib.Path(m["dir"])
    if not (folder / "summary.json").is_file():
        return [
            f"dell-parity: no summary.json for {m['reason']} exit={m['exit']} (receipts={m['dir']})"
        ]
    summary = json.loads((folder / "summary.json").read_text(encoding="utf-8-sig"))
    base = json.loads(baseline.read_text(encoding="utf-8-sig"))
    problems: list[str] = []
    if str(summary.get("label", LABEL)) != LABEL or str(base.get("label", LABEL)) != LABEL:
        problems.append(f"dell-parity: run or baseline is not on label {LABEL}")
    base_keys = {_key(r) for r in base.get("new") or []}
    kept: list[dict] = []
    for row in summary.get("new") or []:
        k = _key(row)
        if k in base_keys and k[0] not in OWN_FILES:
            print(f"dell-parity accepted host row: {k[0]} [{k[2]}] {k[1]}")
        else:
            kept.append(row)
    accepted = len(summary.get("new") or []) - len(kept)
    print(f"dell-parity: {accepted} host row(s) accepted, {len(kept)} main new row(s) left")
    filtered = dict(summary)
    filtered["new"] = kept
    gated_new = (summary.get("gated") or {}).get("new") or []
    _, opts = rc.parse([str(console), *argv])
    with tempfile.TemporaryDirectory() as td:
        t = pathlib.Path(td)
        (t / "host").mkdir()
        (t / "summary.json").write_text(json.dumps(filtered), encoding="utf-8")
        if (folder / "host" / "report.json").is_file():
            shutil.copyfile(folder / "host" / "report.json", t / "host" / "report.json")
        if (folder / "host" / "gated" / "report.json").is_file():
            (t / "host" / "gated").mkdir()
            shutil.copyfile(
                folder / "host" / "gated" / "report.json", t / "host" / "gated" / "report.json"
            )
        tc = t / "console.txt"
        tc.write_text(
            f"e2e-remote: {m['reason']} exit={m['exit']} run={m['run']} receipts={t}\n",
            encoding="utf-8",
        )
        for p in rc.check(tc, opts):
            forgivable = (
                opts["green"]
                and p == f"run-check: expected ok exit=0, got {m['reason']} exit={m['exit']}"
                and (m["reason"], m["exit"]) == ("new-failures", "40")
                and not kept
                and not gated_new
                and accepted > 0
            )
            if forgivable:
                print(f"dell-parity forgiven: {p} (only accepted host rows are new)")
            else:
                problems.append(p)
    return problems


def _fixture(
    root: pathlib.Path, name: str, new: list[dict], reason: str, code: int, rows: list[dict]
) -> pathlib.Path:
    d = root / name
    (d / "host").mkdir(parents=True)
    summary = {"label": LABEL, "run_id": name, "result": reason, "exit": code, "new": new}
    summary["gated"] = {"outcome": "run", "reason": "no-remote-session", "files": [], "new": []}
    (d / "summary.json").write_text(json.dumps(summary), encoding="utf-8")
    report = {
        "suites": [
            {
                "file": r["file"],
                "specs": [
                    {
                        "title": r["title"],
                        "tests": [
                            {
                                "status": r["status"],
                                "results": [
                                    {
                                        "status": "failed"
                                        if r["status"] == "unexpected"
                                        else "passed",
                                        "error": {"message": r.get("message", "")},
                                    }
                                ],
                            }
                        ],
                    }
                ],
            }
            for r in rows
        ]
    }
    (d / "host" / "report.json").write_text(json.dumps(report), encoding="utf-8")
    (d / "host" / "gated").mkdir()
    gated = {
        "suites": [
            {
                "file": "copy-system-clipboard.test.ts",
                "specs": [
                    {
                        "title": "AC-176.5 Copy link",
                        "tests": [{"status": "expected", "results": [{"status": "passed"}]}],
                    }
                ],
            }
        ]
    }
    (d / "host" / "gated" / "report.json").write_text(json.dumps(gated), encoding="utf-8")
    c = root / f"{name}.txt"
    c.write_text(f"e2e-remote: {reason} exit={code} run={name} receipts={d}\n", encoding="utf-8")
    return c


def selftest() -> int:
    host = {
        "file": "capture-picker.test.ts",
        "title": "region picker confirm",
        "status": "unexpected",
    }
    menu = {"file": "app-menu.test.ts", "title": "AC-179.8 the menu", "status": "expected"}
    failures = 0
    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        base = root / "base.json"
        base.write_text(
            json.dumps(
                {
                    "label": LABEL,
                    "new": [host, {**host, "file": "app-menu.test.ts", "title": "AC-179.8 x"}],
                }
            ),
            encoding="utf-8",
        )
        cases = [
            (
                "green-host-only",
                [host],
                "new-failures",
                40,
                [host, menu],
                ["--expect-green", "--require-main", "AC-179.8"],
                True,
            ),
            (
                "green-ok",
                [],
                "ok",
                0,
                [menu],
                ["--expect-green", "--require-main", "AC-179.8"],
                True,
            ),
            (
                "green-status-differs",
                [{**host, "status": "flaky"}],
                "new-failures",
                40,
                [menu],
                ["--expect-green"],
                False,
            ),
            (
                "green-unknown-row",
                [{**host, "title": "other"}],
                "new-failures",
                40,
                [menu],
                ["--expect-green"],
                False,
            ),
            (
                "green-own-file",
                [{**host, "file": "app-menu.test.ts", "title": "AC-179.8 x"}],
                "new-failures",
                40,
                [menu],
                ["--expect-green"],
                False,
            ),
            (
                "green-main-failed",
                [host],
                "new-failures",
                40,
                [host, {**menu, "status": "unexpected"}],
                ["--expect-green", "--require-main", "AC-179.8"],
                False,
            ),
            (
                "red-host-and-mine",
                [
                    host,
                    {
                        "file": "app-menu.test.ts",
                        "title": "AC-179.8 the menu",
                        "status": "unexpected",
                        "ac": "AC-179.8",
                    },
                ],
                "new-failures",
                40,
                [host, {**menu, "status": "unexpected", "message": "expect(received)"}],
                ["--expect-red", "AC-179.8"],
                True,
            ),
        ]
        rc = _run_check()
        for name, new, reason, code, rows, args, want in cases:
            for r in new:
                r.setdefault(
                    "ac", rc.AC.match(r["title"].split(" ")[0]) and r["title"].split(" ")[0]
                )
            c = _fixture(root, name, new, reason, code, rows)
            got = not parity(c, base, args)
            ok = got == want
            failures += 0 if ok else 1
            print(f"selftest {name}: {'ok' if ok else 'WRONG'} (pass={got}, want {want})")
    print(f"selftest: {failures} wrong")
    return 1 if failures else 0


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        return selftest()
    if len(argv) < 4 or argv[1] != "--baseline" or argv[3] != "--":
        print(__doc__)
        return 2
    problems = parity(pathlib.Path(argv[0]), pathlib.Path(argv[2]), argv[4:])
    for p in problems:
        print("PROBLEM:", p)
    print(f"dell-parity: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
