"""Session 105 second-host checks (task rows 3 and 7; implementation-plan.md §Verification Plan 4).

``remote-check.py red --run-receipt FILE --snapshot FILE`` reads the last
``e2e-remote: <reason> exit=<n> run=<id> receipts=<dir>`` line of a ``tools/e2e_remote.py run``
receipt, then that run's ``summary.json`` and ``host/report.json``. It passes only when:

* the line is ``new-failures exit=40``;
* the summary ``commit`` is the snapshot record's ``commit``;
* every ``new`` row lies in one of the two new spec files with status ``unexpected``;
* the AC ids in ``new`` are exactly AC-171.7, AC-171.8, AC-171.9, AC-172.7, AC-172.8, AC-172.9;
* each failing result's first error comes from an ``expect`` assertion, not a test timeout, a
  retried locator wait or a launch error.

``remote-check.py green --run-receipt FILE --snapshot FILE`` passes only when the line is
``ok exit=0``, the commit matches, ``new`` is empty, and every title prefix of ``GREEN_PREFIXES``
has at least one passed test (``AC-171.9`` six: one per page). The two merged-id titles
(``AC-53.1/.2/.5``, ``AC-53.2/.3/.4``) match no AC regex, so prefixes are matched as the title
start followed by a space. ``--selftest`` runs one fixture folder per refusal. Exit 0 pass,
1 problem, 2 usage.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
import tempfile
from collections.abc import Callable

LINE = re.compile(
    r"^e2e-remote: (?P<reason>\S+) exit=(?P<exit>\d+) run=(?P<run>\S+) receipts=(?P<dir>.+)$"
)
NEW_SPECS = ("entry-emphasis.test.ts", "downloader-advanced-affordance.test.ts")
RED_ACS = ("AC-171.7", "AC-171.8", "AC-171.9", "AC-172.7", "AC-172.8", "AC-172.9")
GREEN_PREFIXES = {
    "AC-171.7": 1,
    "AC-171.8": 1,
    "AC-171.9": 6,
    "AC-172.7": 1,
    "AC-172.8": 1,
    "AC-172.9": 1,
    "AC-159.2": 1,
    "AC-159.3": 1,
    "AC-159.4": 1,
    "AC-159.5": 1,
    "AC-52.6": 1,
    "AC-53.1/.2/.5": 1,
    "AC-53.2/.3/.4": 1,
}
NOT_ASSERTION = re.compile(
    r"Test timeout of|Timed out|\.launch|launch\(|Target .*closed|ECONN", re.I
)


def last_line(path: pathlib.Path) -> re.Match[str] | None:
    if not path.is_file():
        return None
    found = None
    for line in path.read_bytes().decode("utf-8", "replace").splitlines():
        m = LINE.match(line.strip())
        if m:
            found = m
    return found


def report_rows(report: pathlib.Path) -> list[dict]:
    data = json.loads(report.read_text(encoding="utf-8-sig"))
    rows: list[dict] = []

    def walk(suites: list, inherited: str | None) -> None:
        for s in suites:
            sfile = s.get("file") or inherited
            for spec in s.get("specs") or []:
                title = str(spec.get("title", ""))
                for t in spec.get("tests") or []:
                    results = t.get("results") or []
                    message = ""
                    for r in results:
                        err = r.get("error") or {}
                        if err.get("message"):
                            message = str(err["message"])
                            break
                    rows.append(
                        {
                            "file": str(spec.get("file") or sfile),
                            "title": title,
                            "status": t.get("status"),
                            "result": results[-1].get("status") if results else None,
                            "message": message,
                        }
                    )
            walk(s.get("suites") or [], sfile)

    walk(data.get("suites") or [], None)
    return rows


def _common(receipt: pathlib.Path, snapshot: pathlib.Path, reason: str, code: str):
    problems: list[str] = []
    m = last_line(receipt)
    if m is None:
        return None, None, [f"no e2e-remote line in {receipt}"]
    print(f"remote-check line: {m.group(0)}")
    if (m.group("reason"), m.group("exit")) != (reason, code):
        problems.append(
            f"the run ended {m.group('reason')} exit={m.group('exit')}, not {reason} exit={code}"
        )
    folder = pathlib.Path(m.group("dir").strip())
    summary_p = folder / "summary.json"
    if not summary_p.is_file():
        return None, None, [*problems, f"{summary_p} missing"]
    summary = json.loads(summary_p.read_text(encoding="utf-8"))
    want = json.loads(snapshot.read_text(encoding="utf-8")).get("commit")
    print(f"remote-check commit: run {summary.get('commit')}, snapshot {want}")
    if not want or summary.get("commit") != want:
        problems.append(f"the run commit {summary.get('commit')} is not the snapshot commit {want}")
    report = folder / "host" / "report.json"
    if not report.is_file():
        return summary, None, [*problems, f"{report} missing"]
    return summary, report_rows(report), problems


def red(receipt: pathlib.Path, snapshot: pathlib.Path) -> list[str]:
    summary, rows, problems = _common(receipt, snapshot, "new-failures", "40")
    if summary is None:
        return problems
    new = summary.get("new") or []
    acs: set[str] = set()
    for n in new:
        print(f"remote-check new: {n.get('file')} [{n.get('status')}] {n.get('title')}")
        if pathlib.PurePosixPath(str(n.get("file")).replace("\\", "/")).name not in NEW_SPECS:
            problems.append(f"new row outside the two new specs: {n.get('file')} {n.get('title')}")
        if n.get("status") != "unexpected":
            problems.append(f"new row status {n.get('status')}: {n.get('title')}")
        if n.get("ac"):
            acs.add(str(n["ac"]))
    if sorted(acs) != sorted(RED_ACS):
        problems.append(f"the new AC ids are {sorted(acs)}, not {list(RED_ACS)}")
    if rows is not None:
        titles = {str(n.get("title")) for n in new}
        failing = [r for r in rows if r["title"] in titles and r["status"] == "unexpected"]
        if len(failing) < len(new):
            problems.append(
                f"report.json has {len(failing)} failing row(s) for {len(new)} new row(s)"
            )
        for r in failing:
            msg = r["message"]
            ok = "expect(" in msg and not NOT_ASSERTION.search(msg)
            first = msg.strip().splitlines()[0] if msg.strip() else "(no message)"
            print(
                f"remote-check cause {'assertion' if ok else 'OTHER'}: {r['title']}: {first[:160]}"
            )
            if not ok:
                problems.append(
                    f"{r['title']} failed by something other than an assertion: {first[:160]}"
                )
    return problems


def green(receipt: pathlib.Path, snapshot: pathlib.Path) -> list[str]:
    summary, rows, problems = _common(receipt, snapshot, "ok", "0")
    if summary is None:
        return problems
    new = summary.get("new") or []
    if new:
        problems.append(f"new is not empty: {[n.get('title') for n in new]}")
    print(f"remote-check counts: tests {summary.get('tests')} expected {summary.get('expected')}")
    if rows is not None:
        for prefix, want in GREEN_PREFIXES.items():
            got = [
                r
                for r in rows
                if r["title"].startswith(prefix + " ")
                and r["status"] == "expected"
                and r["result"] == "passed"
            ]
            print(f"remote-check passed {prefix}: {len(got)} (want at least {want})")
            if len(got) < want:
                problems.append(f"{prefix}: {len(got)} passed test(s), want at least {want}")
    return problems


# --- selftest
def _report(tests: list[tuple[str, str, str, str]]) -> dict:
    """Playwright JSON from (file, title, status, message) rows."""
    suites: dict[str, list] = {}
    for file, title, status, message in tests:
        result = {"status": "passed" if status == "expected" else "failed"}
        if message:
            result["error"] = {"message": message}
        spec = {"title": title, "file": file, "tests": [{"status": status, "results": [result]}]}
        suites.setdefault(file, []).append(spec)
    return {
        "suites": [{"title": f, "file": f, "specs": s, "suites": []} for f, s in suites.items()]
    }


ASSERT = "Error: expect(received).toBe(expected)\n\nExpected: 'x'\nReceived: 'y'"
RED_ROWS = [
    ("entry-emphasis.test.ts", "AC-171.7 dark and light", "unexpected", ASSERT),
    ("entry-emphasis.test.ts", "AC-171.8 dark and light", "unexpected", ASSERT),
    *(("entry-emphasis.test.ts", f"AC-171.9 page{i}", "unexpected", ASSERT) for i in range(6)),
    ("downloader-advanced-affordance.test.ts", "AC-172.7 x", "unexpected", ASSERT),
    ("downloader-advanced-affordance.test.ts", "AC-172.8 x", "unexpected", ASSERT),
    ("downloader-advanced-affordance.test.ts", "AC-172.9 x", "unexpected", ASSERT),
]
GREEN_ROWS = [
    *((f, t, "expected", "") for f, t, _, _ in RED_ROWS),
    *(
        ("other.test.ts", f"{p} x", "expected", "")
        for p in GREEN_PREFIXES
        if not p.startswith(("AC-171", "AC-172"))
    ),
]


def _fixture(
    tmp: pathlib.Path,
    tag: str,
    reason: str,
    code: str,
    rows: list[tuple[str, str, str, str]],
    commit: str = "c1",
    new_override: list[dict] | None = None,
) -> tuple[pathlib.Path, pathlib.Path]:
    folder = tmp / tag / "run"
    (folder / "host").mkdir(parents=True)
    (folder / "host" / "report.json").write_text(json.dumps(_report(rows)), encoding="utf-8")
    new = []
    for f, t, s, _ in rows:
        if s != "expected":
            first = t.split()[0]
            new.append(
                {
                    "file": f,
                    "ac": first if re.fullmatch(r"AC-\d+(\.\d+)*", first) else None,
                    "title": t,
                    "status": s,
                }
            )
    summary = {"commit": commit, "tests": len(rows), "expected": len(rows) - len(new), "new": new}
    if new_override is not None:
        summary["new"] = new_override
    (folder / "summary.json").write_text(json.dumps(summary), encoding="utf-8")
    receipt = tmp / tag / "run.txt"
    receipt.write_text(
        f"noise\ne2e-remote: {reason} exit={code} run=r1 receipts={folder}\n", encoding="utf-8"
    )
    snap = tmp / tag / "snap.json"
    snap.write_text(json.dumps({"commit": "c1"}), encoding="utf-8")
    return receipt, snap


def selftest() -> int:
    def case(
        fn: Callable, tag: str, reason: str, code: str, rows: list, **kw
    ) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            return fn(*_fixture(tmp, tag, reason, code, rows, **kw))

        return run

    timeout = "Test timeout of 30000ms exceeded."
    retried = "Error: Timed out 5000ms waiting for expect(locator).toHaveText(expected)"
    launch = "Error: electron.launch: Process failed to launch!"
    red_timeout = [RED_ROWS[0][:3] + (timeout,), *RED_ROWS[1:]]
    red_retried = [RED_ROWS[0][:3] + (retried,), *RED_ROWS[1:]]
    red_launch = [RED_ROWS[0][:3] + (launch,), *RED_ROWS[1:]]
    red_other_file = [*RED_ROWS, ("download-queue.test.ts", "AC-46.1 x", "unexpected", ASSERT)]
    red_skipped = [*RED_ROWS, ("entry-emphasis.test.ts", "AC-171.9 extra", "skipped", "")]
    red_missing_ac = [r for r in RED_ROWS if not r[1].startswith("AC-172.9")]
    green_short = [r for r in GREEN_ROWS if not r[1].endswith("page5")]
    green_no53 = [r for r in GREEN_ROWS if not r[1].startswith("AC-53.2/.3/.4")]
    green_fail = [*GREEN_ROWS[:-1], GREEN_ROWS[-1][:2] + ("unexpected", ASSERT)]
    cases: list[tuple[str, Callable[[pathlib.Path], list[str]], bool]] = [
        (
            "red passes on six assertion failures",
            case(red, "r-ok", "new-failures", "40", RED_ROWS),
            True,
        ),
        ("red refuses exit 0", case(red, "r-ok0", "ok", "0", RED_ROWS), False),
        ("red refuses build-stale", case(red, "r-stale", "build-stale", "27", RED_ROWS), False),
        (
            "red refuses another commit",
            case(red, "r-commit", "new-failures", "40", RED_ROWS, commit="c2"),
            False,
        ),
        (
            "red refuses a test timeout",
            case(red, "r-timeout", "new-failures", "40", red_timeout),
            False,
        ),
        (
            "red refuses a retried locator wait",
            case(red, "r-retried", "new-failures", "40", red_retried),
            False,
        ),
        (
            "red refuses a launch error",
            case(red, "r-launch", "new-failures", "40", red_launch),
            False,
        ),
        (
            "red refuses a failure in another file",
            case(red, "r-file", "new-failures", "40", red_other_file),
            False,
        ),
        (
            "red refuses a skipped row",
            case(red, "r-skip", "new-failures", "40", red_skipped),
            False,
        ),
        (
            "red refuses a missing AC",
            case(red, "r-miss", "new-failures", "40", red_missing_ac),
            False,
        ),
        ("green passes on every prefix", case(green, "g-ok", "ok", "0", GREEN_ROWS), True),
        ("green refuses exit 40", case(green, "g-40", "new-failures", "40", GREEN_ROWS), False),
        (
            "green refuses another commit",
            case(green, "g-commit", "ok", "0", GREEN_ROWS, commit="c2"),
            False,
        ),
        (
            "green refuses five AC-171.9 pages",
            case(green, "g-short", "ok", "0", green_short),
            False,
        ),
        (
            "green refuses a missing merged-id title",
            case(green, "g-53", "ok", "0", green_no53),
            False,
        ),
        ("green refuses a non-empty new", case(green, "g-fail", "ok", "0", green_fail), False),
    ]

    def no_line(tmp: pathlib.Path) -> list[str]:
        receipt = tmp / "noline.txt"
        receipt.write_text("nothing\n", encoding="utf-8")
        return red(receipt, receipt)

    cases.append(("red refuses a receipt with no e2e-remote line", no_line, False))
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        tmp = pathlib.Path(d)
        for name, fn, want_pass in cases:
            crashed = False
            try:
                problems = fn(tmp)
            except Exception as exc:  # noqa: BLE001 - a crash is a bad case either way
                problems, crashed = [f"crash: {type(exc).__name__}: {exc}"], True
            ok = not crashed and (not problems) == want_pass
            bad += 0 if ok else 1
            detail = f" -- {problems[0]}" if problems and not ok else ""
            print(f"selftest {'ok ' if ok else 'BAD'} {name}: {len(problems)} problem(s){detail}")
    print(f"remote-check selftest: {len(cases) - bad}/{len(cases)} ok")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        return selftest()
    if (
        len(argv) == 5
        and argv[0] in ("red", "green")
        and argv[1] == "--run-receipt"
        and argv[3] == "--snapshot"
    ):
        fn = red if argv[0] == "red" else green
        problems = fn(pathlib.Path(argv[2]), pathlib.Path(argv[4]))
        for p in problems:
            print("PROBLEM:", p)
        print(f"remote-check {argv[0]}: {len(problems)} problem(s)")
        return 1 if problems else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
