"""Session 107 remote run check (task rows 6 and 9; implementation-plan.md §Verification Plan 4).

A copy of Session 106's (2026-11-26-app-auto-update/run-check.py) with its install-stage options
dropped (this plan sends no payload), ``--expect-red`` taking an AC id with an optional title
prefix, and ``--gated-record FILE``.

Usage: ``run-check.py CONSOLE (--expect-red 'ID [TITLE PREFIX]' ... | --expect-green)
[--require-main ID ...] [--gated-record FILE]`` or ``--selftest``.

``CONSOLE`` is the console receipt of ``tools/e2e_remote.py run``. Its last
``e2e-remote: <reason> exit=<n> run=<id> receipts=<dir>`` line names the receipts folder, which
holds ``summary.json`` and the main stage's ``host/report.json``. Exit 22 (``host-busy``) and 23
(``host-locked``) are never accepted: they mean wait and run the cell again.

* ``--expect-red 'ID [PREFIX]'``: the reason is ``new-failures`` (exit 40); every main-stage new
  failure (``summary.json`` ``new``) matches one entry, and every entry matches at least one. An
  entry matches a test whose AC id is ID and, when a prefix is given, whose title starts with the
  whole entry (``AC-176.4 the missing runtime row`` matches that test and not ``AC-176.4 an
  available runtime row shows neither``). Each matching test of the main report fails with an
  assertion message (``expect``), or is skipped in a serial file after such a failure in the same
  file (D-1574).
* ``--expect-green``: the reason is ``ok`` and the exit 0.
* ``--require-main ID``: the main stage's report holds a test with that AC id, and every such
  test passed.
* ``--gated-record FILE``: writes the summary's ``gated`` object to FILE as JSON: outcome,
  reason, files, counts, ``new``, ``voided_failures``, the primer result (``PRIMER_FILE``'s tests
  passed of listed, and the D-1301 verdict: a run counts only with outcome ``run`` and 2 of 2
  primer tests passed), the other file's tests, and ``GATED_AC``'s result. ``GATED_AC``
  (AC-176.5) is ``passed`` only when the outcome is ``run`` and each of its tests in
  ``host/gated/report.json`` passed; a ``skipped-*`` or ``voided-*`` outcome records it as
  ``incomplete`` (S8), never as passed, and ``gated_ac_pass`` is then false. A summary without a
  ``gated`` object, an outcome outside the five, or a ``run`` outcome without a readable gated
  report is a problem. With ``--expect-green`` and outcome ``run``, a ``GATED_AC`` that did not
  pass is a problem; with ``--expect-red`` it is recorded (expected ``failed``) and printed.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
import tempfile

LINE = re.compile(
    r"^e2e-remote: (?P<reason>[a-z-]+) exit=(?P<exit>\d+) run=(?P<run>\S+)"
    r" receipts=(?P<dir>.+?)\s*$"
)
AC = re.compile(r"^AC-\d+\.\d+$")
WAIT = {22: "host-busy", 23: "host-locked"}
GATED_AC = "AC-176.5"
PRIMER_FILE = "capture-system-clipboard.test.ts"
PRIMER_TESTS = 2
OTHER_FILE = "copy-system-clipboard.test.ts"
OUTCOMES = (
    "run",
    "skipped-connected",
    "skipped-undecided",
    "voided-connected-during",
    "voided-undecided-during",
)


def last_line(console: pathlib.Path) -> re.Match[str] | None:
    text = console.read_bytes().decode("utf-8", "replace").lstrip("﻿")
    found = None
    for line in text.splitlines():
        m = LINE.match(line.strip())
        if m:
            found = m
    return found


def report_rows(report: pathlib.Path) -> list[dict]:
    rows: list[dict] = []

    def walk(suites: list, file: str = "") -> None:
        for s in suites:
            here = str(s.get("file") or file)
            for spec in s.get("specs") or []:
                title = str(spec.get("title", ""))
                first = title.split(maxsplit=1)[0] if title.split() else ""
                for t in spec.get("tests") or []:
                    msgs = [
                        str((r.get("error") or {}).get("message", ""))
                        for r in t.get("results") or []
                    ]
                    rows.append(
                        {
                            "ac": first if AC.fullmatch(first) else None,
                            "title": title,
                            "status": t.get("status"),
                            "message": next((m for m in msgs if m), ""),
                            "file": str(spec.get("file") or here),
                        }
                    )
            walk(s.get("suites") or [], here)

    data = json.loads(report.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("suites"), list):
        raise ValueError(f"{report}: no suites")
    walk(data["suites"])
    return rows


def matches(entry: str, ac: object, title: object) -> bool:
    """An ``--expect-red`` entry: the AC id, and the whole entry as a title prefix if longer."""
    want_ac, _, prefix = entry.partition(" ")
    return ac == want_ac and (not prefix.strip() or str(title).startswith(entry))


def gated_record(summary: dict, folder: pathlib.Path, red: bool) -> tuple[dict, list[str]]:
    """The ``--gated-record`` object and its problems; never a pass from skipped or voided."""
    problems: list[str] = []
    g = summary.get("gated")
    if not isinstance(g, dict):
        rec = {"run_id": summary.get("run_id"), "outcome": None, "gated_ac": GATED_AC}
        rec.update({"gated_ac_result": "incomplete", "gated_ac_pass": False})
        return rec, ["run-check: summary.json has no gated object"]
    outcome = g.get("outcome")
    rec: dict = {
        "run_id": summary.get("run_id"),
        "commit": summary.get("commit"),
        "outcome": outcome,
        "reason": g.get("reason"),
        "files": g.get("files"),
        "counts": g.get("counts"),
        "new": g.get("new") or [],
        "voided_failures": g.get("voided_failures") or [],
        "gated_ac": GATED_AC,
    }
    primer = other = (0, 0)
    stray: list[str] = []
    result = "incomplete"
    if outcome not in OUTCOMES:
        problems.append(f"run-check: gated outcome {outcome!r} is not one of the five")
    elif outcome == "run":
        report_p = folder / "host" / "gated" / "report.json"
        try:
            rows = report_rows(report_p)
        except (OSError, ValueError) as exc:
            rows = []
            problems.append(f"run-check: gated outcome run but its report is unreadable: {exc}")
        names = [pathlib.PurePath(r["file"]).name for r in rows]
        p = [r["status"] for r, n in zip(rows, names, strict=True) if n == PRIMER_FILE]
        o = [r["status"] for r, n in zip(rows, names, strict=True) if n == OTHER_FILE]
        stray = sorted({n for n in names if n not in (PRIMER_FILE, OTHER_FILE)})
        primer = (sum(1 for s in p if s == "expected"), len(p))
        other = (sum(1 for s in o if s == "expected"), len(o))
        mine = [r["status"] for r in rows if r["ac"] == GATED_AC]
        if not mine:
            result = "absent"
        elif all(s == "expected" for s in mine):
            result = "passed"
        elif any(s == "unexpected" for s in mine):
            result = "failed"
        else:
            result = "/".join(str(s) for s in mine)
    if outcome != "run":
        d1301 = f"does-not-count (outcome {outcome})"
    elif primer != (PRIMER_TESTS, PRIMER_TESTS):
        d1301 = f"does-not-count ({PRIMER_FILE} {primer[0]} of {primer[1]} expected)"
    else:
        d1301 = "counts"
    rec.update(
        {
            "primer": {"file": PRIMER_FILE, "passed": primer[0], "listed": primer[1]},
            "other": {"file": OTHER_FILE, "passed": other[0], "listed": other[1]},
            "stray_files": stray,
            "d1301": d1301,
            "gated_ac_result": result,
            # Only a run outcome with the test passed is a pass of the gated AC (S8).
            "gated_ac_pass": outcome == "run" and result == "passed",
        }
    )
    print(
        f"run-check gated: outcome={outcome} reason={g.get('reason')} "
        f"primer={primer[0]}/{primer[1]} other={other[0]}/{other[1]} {GATED_AC}={result} "
        f"d1301={d1301}"
    )
    if outcome == "run" and not red and result != "passed":
        problems.append(f"run-check: gated stage ran and {GATED_AC} is {result}, not passed")
    if outcome == "run" and red and result != "failed":
        print(f"run-check gated note: {GATED_AC} is {result} at Red (expected failed)")
    if outcome in OUTCOMES and outcome != "run":
        print(f"run-check gated note: {GATED_AC} INCOMPLETE (outcome {outcome}; S8)")
    return rec, problems


def check(console: pathlib.Path, opts: dict) -> list[str]:
    m = last_line(console)
    if m is None:
        return [f"run-check: no e2e-remote line in {console}"]
    reason, code, folder = m["reason"], int(m["exit"]), pathlib.Path(m["dir"])
    print(f"run-check: reason={reason} exit={code} run={m['run']} receipts={folder}")
    if code in WAIT:
        return [
            f"run-check: exit {code} ({WAIT[code]}) is never a pass; wait and run the cell again"
        ]
    summary_p = folder / "summary.json"
    if not summary_p.is_file():
        return [f"run-check: {summary_p} missing"]
    summary = json.loads(summary_p.read_text(encoding="utf-8-sig"))
    problems: list[str] = []
    if summary.get("exit") != code or summary.get("result", reason) != reason:
        said = f"{summary.get('result')} exit={summary.get('exit')}"
        problems.append(f"run-check: summary says {said}, console says {reason} exit={code}")
    report_p = folder / "host" / "report.json"
    rows = report_rows(report_p) if report_p.is_file() else []
    red = opts["red"]
    if red:
        if (reason, code) != ("new-failures", 40):
            problems.append(f"run-check: expected new-failures exit=40, got {reason} exit={code}")
        new = summary.get("new") or []
        for n in new:
            if not any(matches(e, n.get("ac"), n.get("title", "")) for e in red):
                problems.append(
                    f"run-check: new failure outside --expect-red: {n.get('ac')} "
                    f"{str(n.get('title', ''))[:90]!r}"
                )
        for e in red:
            if not any(matches(e, n.get("ac"), n.get("title", "")) for n in new):
                problems.append(f"run-check: no main-stage new failure matches {e!r}")
        asserted = {
            r["file"]
            for r in rows
            if r["status"] == "unexpected" and re.search(r"expect", r["message"], re.IGNORECASE)
        }
        for e in red:
            mine = [r for r in rows if matches(e, r["ac"], r["title"])]
            if not mine:
                problems.append(f"run-check: {e!r} has no test in {report_p}")
            for r in mine:
                if r["status"] == "unexpected":
                    if not re.search(r"expect", r["message"], re.IGNORECASE):
                        msg = r["message"][:120]
                        problems.append(
                            f"run-check: {r['title'][:60]!r} failed without an assertion "
                            f"message: {msg!r}"
                        )
                    else:
                        first = r["message"].splitlines()[0][:120] if r["message"] else ""
                        print(f"run-check red {r['title'][:70]}: {first}")
                elif r["status"] == "skipped" and r["file"] in asserted:
                    print(f"run-check red {r['title'][:70]}: not run (serial, after a failure)")
                else:
                    problems.append(f"run-check: {r['title'][:90]!r} is {r['status']}")
    if opts["green"] and (reason, code) != ("ok", 0):
        problems.append(f"run-check: expected ok exit=0, got {reason} exit={code}")
    for ac in opts["main"]:
        hits = [r for r in rows if r["ac"] == ac]
        if not hits or any(r["status"] != "expected" for r in hits):
            problems.append(
                f"run-check: main stage {ac} is {[r['status'] for r in hits] or 'absent'}"
            )
        else:
            print(f"run-check main {ac}: passed ({len(hits)})")
    if opts["gated"] is not None:
        rec, probs = gated_record(summary, folder, bool(red))
        problems += probs
        out = pathlib.Path(opts["gated"])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes((json.dumps(rec, indent=2) + "\n").encode("utf-8"))
        print(f"run-check gated record: {out}")
    return problems


def parse(argv: list[str]) -> tuple[pathlib.Path, dict]:
    if not argv or argv[0].startswith("--"):
        raise ValueError("CONSOLE first")
    opts: dict = {"red": [], "green": False, "main": [], "gated": None}
    i = 1
    while i < len(argv):
        a = argv[i]
        if a == "--expect-green":
            opts["green"] = True
            i += 1
            continue
        if i + 1 >= len(argv):
            raise ValueError(f"{a} needs a value")
        v = argv[i + 1]
        if a == "--expect-red":
            if not AC.fullmatch(v.split(" ", 1)[0]):
                raise ValueError(f"{a} {v}: does not start with an AC id")
            opts["red"].append(v)
        elif a == "--require-main":
            if not AC.fullmatch(v):
                raise ValueError(f"{a} {v}: not an AC id")
            opts["main"].append(v)
        elif a == "--gated-record" and opts["gated"] is None and not v.startswith("--"):
            opts["gated"] = v
        else:
            raise ValueError(f"unknown option {a} {v}")
        i += 2
    if bool(opts["red"]) == opts["green"]:
        raise ValueError("exactly one of --expect-red and --expect-green")
    return pathlib.Path(argv[0]), opts


def _spec(title: str, status: str, message: str = "", file: str = "a.test.ts") -> dict:
    res = [{"error": {"message": message}}] if message else [{}]
    return {"title": title, "file": file, "tests": [{"status": status, "results": res}]}


MISSING = "AC-176.4 the missing runtime row shows the Deno URL and Copy link"
AVAILABLE = "AC-176.4 an available runtime row shows neither"
MENU = (
    "AC-179.8 the menu has the four roles and the two Help items",
    "AC-179.8 Check for updates opens Settings at a disabled Updates card",
    "AC-179.8 About records av-kit and its version",
)
ASSERT = "Error: expect(locator).toBeVisible() failed"
RED_ARGS = ["--expect-red", "AC-176.4 the missing runtime row", "--expect-red", "AC-179.8"]
GREEN_ARGS = ["--expect-green", "--require-main", "AC-176.4", "--require-main", "AC-179.8"]
PRIMER_SPECS = [
    _spec("AC-88.12 a primer test", "expected", file=PRIMER_FILE),
    _spec("AC-88.13 another primer test", "expected", file=PRIMER_FILE),
]


def _gated(outcome: str, specs: list[dict]) -> dict:
    """A summary ``gated`` object in tools/e2e_remote.py's shape, with its report specs."""
    ran = outcome == "run"
    failing = [
        {"file": s["file"], "ac": s["title"].split()[0], "title": s["title"], "status": st}
        for s in specs
        for st in (t["status"] for t in s["tests"])
        if st != "expected"
    ]
    return {
        "outcome": outcome,
        "reason": "no-remote-session" if ran else "remote-session",
        "files": [OTHER_FILE, PRIMER_FILE],
        "counts": {"tests": len(specs)} if ran else None,
        "new": failing if ran else [],
        "voided_failures": failing if outcome.startswith("voided-") else [],
        "_specs": specs if outcome == "run" or outcome.startswith("voided-") else None,
    }


def selftest() -> int:
    def fixture(
        tmp: pathlib.Path,
        tag: str,
        reason: str,
        code: int,
        specs: list[dict],
        new: list[str],
        gated: dict | None,
    ) -> pathlib.Path:
        folder = tmp / tag
        (folder / "host" / "gated").mkdir(parents=True)
        summary: dict = {
            "result": reason,
            "exit": code,
            "run_id": "r1",
            "new": [{"ac": t.split()[0], "title": t, "file": "x", "status": "u"} for t in new],
        }
        if gated is not None:
            gated = dict(gated)
            gspecs = gated.pop("_specs")
            if gspecs is not None:
                (folder / "host" / "gated" / "report.json").write_text(
                    json.dumps({"suites": [{"specs": gspecs}]}), encoding="utf-8"
                )
            summary["gated"] = gated
        (folder / "summary.json").write_text(json.dumps(summary), encoding="utf-8")
        (folder / "host" / "report.json").write_text(
            json.dumps({"suites": [{"specs": specs}]}), encoding="utf-8"
        )
        console = tmp / f"{tag}.txt"
        console.write_text(
            f"noise\ne2e-remote: {reason} exit={code} run=r1 receipts={folder}\n", encoding="utf-8"
        )
        return console

    red_specs = [
        _spec(MISSING, "unexpected", ASSERT),
        _spec(AVAILABLE, "expected"),
        *(_spec(t, "unexpected", ASSERT, file="app-menu.test.ts") for t in MENU),
        _spec("AC-1.1 other", "expected"),
    ]
    red_new = [MISSING, *MENU]
    green_specs = [
        _spec(MISSING, "expected"),
        _spec(AVAILABLE, "expected"),
        *(_spec(t, "expected", file="app-menu.test.ts") for t in MENU),
    ]
    gac_fail = _spec(f"{GATED_AC} Copy link puts the Deno URL", "unexpected", ASSERT, OTHER_FILE)
    gac_pass = _spec(f"{GATED_AC} Copy link puts the Deno URL", "expected", file=OTHER_FILE)
    run_red = _gated("run", [*PRIMER_SPECS, gac_fail])
    run_green = _gated("run", [*PRIMER_SPECS, gac_pass])
    #: (name, reason, exit, main specs, main new titles, gated, args, want pass, want record).
    cases: list[tuple] = [
        (
            "red: exactly the named titles",
            "new-failures",
            40,
            red_specs,
            red_new,
            run_red,
            RED_ARGS,
            True,
            {"gated_ac_result": "failed", "gated_ac_pass": False},
        ),
        (
            "red: the available-row title among the new failures fails",
            "new-failures",
            40,
            [*red_specs[:1], _spec(AVAILABLE, "unexpected", ASSERT), *red_specs[2:]],
            [*red_new, AVAILABLE],
            run_red,
            RED_ARGS,
            False,
            None,
        ),
        (
            "red: a missing AC-179.8 failure fails",
            "new-failures",
            40,
            red_specs[:2],
            [MISSING],
            run_red,
            RED_ARGS,
            False,
            None,
        ),
        (
            "red: an extra new failure fails",
            "new-failures",
            40,
            red_specs,
            [*red_new, "AC-1.1 other"],
            run_red,
            RED_ARGS,
            False,
            None,
        ),
        (
            "red: a setup failure fails",
            "new-failures",
            40,
            [_spec(MISSING, "unexpected", "Error: launch timed out"), *red_specs[1:]],
            red_new,
            run_red,
            RED_ARGS,
            False,
            None,
        ),
        (
            "red: host-busy is never a pass",
            "host-busy",
            22,
            red_specs,
            red_new,
            run_red,
            RED_ARGS,
            False,
            None,
        ),
        (
            "red: the gated AC passing at Red is recorded, not refused",
            "new-failures",
            40,
            red_specs,
            red_new,
            run_green,
            RED_ARGS,
            True,
            {"gated_ac_result": "passed", "gated_ac_pass": True},
        ),
        (
            "green: main passed, gated run and passed",
            "ok",
            0,
            green_specs,
            [],
            run_green,
            GREEN_ARGS,
            True,
            {
                "gated_ac_result": "passed",
                "gated_ac_pass": True,
                "d1301": "counts",
                "primer": {"file": PRIMER_FILE, "passed": 2, "listed": 2},
            },
        ),
        (
            "green: skipped-connected is recorded incomplete, never a pass",
            "ok",
            0,
            green_specs,
            [],
            _gated("skipped-connected", []),
            GREEN_ARGS,
            True,
            {
                "gated_ac_result": "incomplete",
                "gated_ac_pass": False,
                "d1301": "does-not-count (outcome skipped-connected)",
            },
        ),
        (
            "green: skipped-undecided is recorded incomplete",
            "ok",
            0,
            green_specs,
            [],
            _gated("skipped-undecided", []),
            GREEN_ARGS,
            True,
            {"gated_ac_result": "incomplete", "gated_ac_pass": False},
        ),
        (
            "green: voided-connected-during with a passed test is incomplete, never a pass",
            "ok",
            0,
            green_specs,
            [],
            _gated("voided-connected-during", [*PRIMER_SPECS, gac_pass]),
            GREEN_ARGS,
            True,
            {"gated_ac_result": "incomplete", "gated_ac_pass": False},
        ),
        (
            "green: voided-undecided-during is incomplete",
            "ok",
            0,
            green_specs,
            [],
            _gated("voided-undecided-during", [*PRIMER_SPECS, gac_fail]),
            GREEN_ARGS,
            True,
            {"gated_ac_result": "incomplete", "gated_ac_pass": False},
        ),
        (
            "green: gated run without the gated AC fails",
            "ok",
            0,
            green_specs,
            [],
            _gated("run", PRIMER_SPECS),
            GREEN_ARGS,
            False,
            {"gated_ac_result": "absent", "gated_ac_pass": False},
        ),
        (
            "green: gated run with a primer failure is new-failures and fails",
            "new-failures",
            40,
            green_specs,
            [],
            _gated(
                "run",
                [PRIMER_SPECS[0], _spec("AC-88.13 p", "unexpected", ASSERT, PRIMER_FILE), gac_pass],
            ),
            GREEN_ARGS,
            False,
            {"d1301": f"does-not-count ({PRIMER_FILE} 1 of 2 expected)"},
        ),
        (
            "green: no gated object fails",
            "ok",
            0,
            green_specs,
            [],
            None,
            GREEN_ARGS,
            False,
            {"gated_ac_pass": False},
        ),
        (
            "green: an unknown outcome fails",
            "ok",
            0,
            green_specs,
            [],
            dict(_gated("run", []), outcome="ran", _specs=None),
            GREEN_ARGS,
            False,
            {"gated_ac_pass": False},
        ),
        (
            "green: gated run with no report fails",
            "ok",
            0,
            green_specs,
            [],
            dict(run_green, _specs=None),
            GREEN_ARGS,
            False,
            {"gated_ac_pass": False},
        ),
        (
            "green: a main test failing fails",
            "ok",
            0,
            [_spec(MISSING, "unexpected", ASSERT), *green_specs[1:]],
            [],
            run_green,
            GREEN_ARGS,
            False,
            None,
        ),
        (
            "green: host-locked is never a pass",
            "host-locked",
            23,
            green_specs,
            [],
            run_green,
            GREEN_ARGS,
            False,
            None,
        ),
    ]
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        tmp = pathlib.Path(d)
        for n, (name, reason, code, specs, new, gated, args, want, want_rec) in enumerate(cases):
            console = fixture(tmp, f"c{n}", reason, code, specs, new, gated)
            record = tmp / f"c{n}-gated.json"
            _, opts = parse([str(console), *args, "--gated-record", str(record)])
            got = check(console, opts)
            ok = (not got) == want
            if want_rec is not None:
                rec = json.loads(record.read_text(encoding="utf-8")) if record.is_file() else {}
                off = {k: rec.get(k) for k, v in want_rec.items() if rec.get(k) != v}
                if off:
                    ok = False
                    got = [*got, f"record differs: {off}"]
            bad += 0 if ok else 1
            print(f"selftest {'ok ' if ok else 'BAD'} {name}: {got}")
    parse_cases = (
        ("both modes refused", ["x", "--expect-green", "--expect-red", "AC-1.1"]),
        ("bad AC refused", ["x", "--expect-red", "AC-x"]),
        ("a title without an AC id refused", ["x", "--expect-red", "the missing runtime row"]),
        ("a bad --require-main refused", ["x", "--expect-green", "--require-main", "AC-1.1 t"]),
        (
            "two --gated-record refused",
            ["x", "--expect-green", "--gated-record", "a", "--gated-record", "b"],
        ),
        ("--gated-record without a file refused", ["x", "--expect-green", "--gated-record"]),
    )
    for name, args in parse_cases:
        try:
            parse(args)
            ok = False
        except ValueError:
            ok = True
        bad += 0 if ok else 1
        print(f"selftest {'ok ' if ok else 'BAD'} {name}")
    for name, entry, ac, title, want in (
        ("prefix matches its title", "AC-176.4 the missing", "AC-176.4", MISSING, True),
        ("prefix refuses the other title", "AC-176.4 the missing", "AC-176.4", AVAILABLE, False),
        ("bare id matches every title", "AC-179.8", "AC-179.8", MENU[1], True),
        ("AC-176.4 never matches AC-176.40", "AC-176.4", "AC-176.40", "AC-176.40 x", False),
    ):
        ok = matches(entry, ac, title) == want
        bad += 0 if ok else 1
        print(f"selftest {'ok ' if ok else 'BAD'} matches: {name}")
    total = len(cases) + len(parse_cases) + 4
    print(f"run-check selftest: {total - bad}/{total} ok")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        return selftest()
    try:
        console, opts = parse(argv)
    except ValueError as exc:
        print(f"usage: {exc}\n{__doc__}")
        return 2
    problems = check(console, opts)
    for p in problems:
        print("PROBLEM:", p)
    print(f"run-check: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
