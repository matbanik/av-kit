"""Session 108 second-host checks (task rows 4, 7 and 11; implementation-plan.md §Verification
Plan 4). Written in the shape of Session 105's (2026-11-26-entry-emphasis-and-advanced/
remote-check.py), whose receipt reader, report walker and selftest frame it keeps.

Each mode reads the last ``e2e-remote: <reason> exit=<n> run=<id> receipts=<dir>`` line of a
``tools/e2e_remote.py run`` receipt, then that run's ``summary.json`` and ``host/report.json``, and
always requires the summary ``commit`` to be the snapshot record's ``commit``. A test's id is the
first word of its title when that word is an AC id; a prefix matches only when the title starts
with it followed by a space, so AC-178.1 never matches AC-178.10.

``remote-check.py red --run-receipt FILE --snapshot FILE`` (row 4) passes only when:

* the line is ``new-failures exit=40``;
* every ``new`` row lies in one of ``NEW_SPECS`` with status ``unexpected``;
* the ids of the ``new`` rows are exactly ``RED_IDS``, with AC-52.6 in both queue specs;
* each failing result's first error comes from an ``expect`` assertion, not a test timeout, a
  retried locator wait or a launch error;
* every prefix of ``RED_PASSED`` (AC-178.9, AC-159.2 to AC-159.4) has its passed tests.

``remote-check.py interim ...`` (row 7) passes on ``ok exit=0``, or on ``new-failures exit=40``
whose ``new`` ids are exactly ``INTERIM_IDS`` (AC-52.6 in both queue specs), in each case with
every prefix of ``INTERIM_PASSED`` passed.

``remote-check.py green ...`` (row 11) passes only on ``ok exit=0`` with ``new`` empty, every
prefix of ``GREEN_PASSED`` passed, and every test of ``transcript-queue.test.ts`` passed.

``--selftest`` runs one fixture run folder per refusal. Exit 0 pass, 1 problem, 2 usage.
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
AC_ID = re.compile(r"AC-\d+\.\d+")
QUEUE_SPECS = ("download-queue.test.ts", "convert-queue.test.ts")
NEW_SPECS = (
    "downloader-add-status-position.test.ts",
    "queue-toolbar-start.test.ts",
    "theme-boot-answer.test.ts",
    "downloader-advanced-gap.test.ts",
    *QUEUE_SPECS,
)
TRANSCRIPT_SPEC = "transcript-queue.test.ts"
RED_IDS = ("AC-177.3", "AC-177.4", "AC-178.8", "AC-178.10", "AC-180.6", "AC-159.5", "AC-52.6")
INTERIM_IDS = ("AC-178.8", "AC-178.10", "AC-52.6")
#: prefix -> the least number of passed tests (one per page where a test runs on both pages).
RED_PASSED = {"AC-178.9": 2, "AC-159.2": 1, "AC-159.3": 1, "AC-159.4": 1}
KEPT_PASSED = {
    "AC-171.7": 1,
    "AC-171.8": 1,
    "AC-171.9": 6,
    "AC-172.7": 1,
    "AC-172.8": 1,
    "AC-172.9": 1,
}
INTERIM_PASSED = {
    "AC-177.3": 1,
    "AC-177.4": 1,
    "AC-159.2": 1,
    "AC-159.3": 1,
    "AC-159.4": 1,
    "AC-159.5": 1,
    "AC-180.6": 1,
    **KEPT_PASSED,
}
GREEN_PASSED = {
    **INTERIM_PASSED,
    "AC-178.8": 2,
    "AC-178.9": 2,
    "AC-178.10": 2,
    "AC-52.6": 4,
    "AC-155.12": 1,
    "AC-155.15": 1,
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


def _name(file: object) -> str:
    return pathlib.PurePosixPath(str(file).replace("\\", "/")).name


def title_id(title: str) -> str | None:
    first = title.split(" ", 1)[0]
    return first if AC_ID.fullmatch(first) else None


def _common(receipt: pathlib.Path, snapshot: pathlib.Path, allowed: tuple[tuple[str, str], ...]):
    problems: list[str] = []
    m = last_line(receipt)
    if m is None:
        return None, None, None, [f"no e2e-remote line in {receipt}"]
    print(f"remote-check line: {m.group(0)}")
    ended = (m.group("reason"), m.group("exit"))
    if ended not in allowed:
        want = " or ".join(f"{r} exit={c}" for r, c in allowed)
        problems.append(f"the run ended {ended[0]} exit={ended[1]}, not {want}")
    folder = pathlib.Path(m.group("dir").strip())
    summary_p = folder / "summary.json"
    if not summary_p.is_file():
        return None, None, ended, [*problems, f"{summary_p} missing"]
    summary = json.loads(summary_p.read_text(encoding="utf-8"))
    want_commit = json.loads(snapshot.read_text(encoding="utf-8")).get("commit")
    print(f"remote-check commit: run {summary.get('commit')}, snapshot {want_commit}")
    if not want_commit or summary.get("commit") != want_commit:
        problems.append(
            f"the run commit {summary.get('commit')} is not the snapshot commit {want_commit}"
        )
    report = folder / "host" / "report.json"
    if not report.is_file():
        return summary, None, ended, [*problems, f"{report} missing"]
    return summary, report_rows(report), ended, problems


def _new_ids(
    new: list[dict], specs: tuple[str, ...], want: tuple[str, ...]
) -> tuple[set[str], list[str]]:
    problems: list[str] = []
    ids: set[str] = set()
    queue_files: set[str] = set()
    for n in new:
        title = str(n.get("title"))
        print(f"remote-check new: {n.get('file')} [{n.get('status')}] {title}")
        if _name(n.get("file")) not in specs:
            problems.append(f"new row outside {', '.join(specs)}: {n.get('file')} {title}")
        if n.get("status") != "unexpected":
            problems.append(f"new row status {n.get('status')}: {title}")
        tid = title_id(title)
        if tid is None:
            problems.append(f"new row title has no AC id: {title}")
            continue
        ids.add(tid)
        if tid == "AC-52.6":
            queue_files.add(_name(n.get("file")))
    if sorted(ids) != sorted(want):
        problems.append(f"the new ids are {sorted(ids)}, not {sorted(want)}")
    if "AC-52.6" in want and queue_files != set(QUEUE_SPECS):
        problems.append(f"AC-52.6 is new in {sorted(queue_files)}, not in both queue specs")
    return ids, problems


def _causes(rows: list[dict], new: list[dict], require: bool) -> list[str]:
    problems: list[str] = []
    keys = {(_name(n.get("file")), str(n.get("title"))) for n in new}
    failing = [
        r for r in rows if (_name(r["file"]), r["title"]) in keys and r["status"] == "unexpected"
    ]
    if len(failing) < len(new):
        problems.append(f"report.json has {len(failing)} failing row(s) for {len(new)} new row(s)")
    for r in failing:
        msg = r["message"]
        ok = "expect(" in msg and not NOT_ASSERTION.search(msg)
        first = msg.strip().splitlines()[0] if msg.strip() else "(no message)"
        print(f"remote-check cause {'assertion' if ok else 'OTHER'}: {r['title']}: {first[:160]}")
        if require and not ok:
            problems.append(
                f"{r['title']} failed by something other than an assertion: {first[:160]}"
            )
    return problems


def _passed(rows: list[dict], prefixes: dict[str, int]) -> list[str]:
    problems: list[str] = []
    for prefix, want in prefixes.items():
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


def red(receipt: pathlib.Path, snapshot: pathlib.Path) -> list[str]:
    summary, rows, _, problems = _common(receipt, snapshot, (("new-failures", "40"),))
    if summary is None:
        return problems
    new = summary.get("new") or []
    problems += _new_ids(new, NEW_SPECS, RED_IDS)[1]
    if rows is not None:
        problems += _causes(rows, new, require=True)
        problems += _passed(rows, RED_PASSED)
    return problems


def interim(receipt: pathlib.Path, snapshot: pathlib.Path) -> list[str]:
    allowed = (("ok", "0"), ("new-failures", "40"))
    summary, rows, ended, problems = _common(receipt, snapshot, allowed)
    if summary is None:
        return problems
    new = summary.get("new") or []
    if ended == ("ok", "0"):
        if new:
            problems.append(f"exit 0 with a non-empty new: {[n.get('title') for n in new]}")
    else:
        specs = ("queue-toolbar-start.test.ts", *QUEUE_SPECS)
        problems += _new_ids(new, specs, INTERIM_IDS)[1]
        if rows is not None:
            problems += _causes(rows, new, require=False)
    if rows is not None:
        problems += _passed(rows, INTERIM_PASSED)
    return problems


def green(receipt: pathlib.Path, snapshot: pathlib.Path) -> list[str]:
    summary, rows, _, problems = _common(receipt, snapshot, (("ok", "0"),))
    if summary is None:
        return problems
    new = summary.get("new") or []
    if new:
        problems.append(f"new is not empty: {[n.get('title') for n in new]}")
    print(f"remote-check counts: tests {summary.get('tests')} expected {summary.get('expected')}")
    if rows is not None:
        problems += _passed(rows, GREEN_PASSED)
        tr = [r for r in rows if _name(r["file"]) == TRANSCRIPT_SPEC]
        bad = [r for r in tr if not (r["status"] == "expected" and r["result"] == "passed")]
        print(f"remote-check {TRANSCRIPT_SPEC}: {len(tr)} test(s), {len(bad)} not passed")
        if not tr:
            problems.append(f"{TRANSCRIPT_SPEC}: no test in the report")
        problems += [f"{TRANSCRIPT_SPEC}: {r['title']} is {r['status']}" for r in bad]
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
Row = tuple[str, str, str, str]
POS = "downloader-add-status-position.test.ts"
TBS = "queue-toolbar-start.test.ts"
BOOT = "theme-boot-answer.test.ts"
GAP = "downloader-advanced-gap.test.ts"
DQ, CQ = QUEUE_SPECS
EE, DA = "entry-emphasis.test.ts", "downloader-advanced-affordance.test.ts"
PF = "queue-pause-feedback.test.ts"


def _rows(fail: set[str]) -> list[Row]:
    """A whole-suite report; each test whose id is in ``fail`` failed by an assertion."""
    tests: list[tuple[str, str]] = [
        (POS, "AC-177.3 collapsed"),
        (POS, "AC-177.4 expanded"),
        *((TBS, f"AC-178.8 {p} {v}") for p in ("Downloader", "Convert") for v in ("dark", "700")),
        *((TBS, f"AC-178.9 {p} {w}") for p in ("Downloader", "Convert") for w in ("1280", "700")),
        *(
            (TBS, f"AC-178.10 {p} {t}")
            for p in ("Downloader", "Convert")
            for t in ("dark", "light")
        ),
        (BOOT, "AC-180.6 the user's light holds"),
        *((GAP, f"AC-159.{n} x") for n in (2, 3, 4, 5)),
        (DQ, "AC-52.6 downloader queue header is wired"),
        (DQ, "AC-52.6 downloader header wraps at narrow width"),
        (CQ, "AC-52.6 convert queue header is wired"),
        (CQ, "AC-52.6 convert header wraps at narrow width"),
        (EE, "AC-171.7 dark and light"),
        (EE, "AC-171.8 dark and light"),
        *((EE, f"AC-171.9 page{i}") for i in range(6)),
        (DA, "AC-172.7 x"),
        (DA, "AC-172.8 x"),
        (DA, "AC-172.9 x"),
        (PF, "AC-155.12 Downloader: Pausing"),
        (PF, "AC-155.15 TOGGLE_WIDTH Clear finished"),
        (TRANSCRIPT_SPEC, "AC-60.1 transcript queue"),
        (TRANSCRIPT_SPEC, "AC-60.2 transcript queue"),
    ]
    out: list[Row] = []
    for f, t in tests:
        tid = title_id(t)
        narrow = "wraps at narrow" in t
        failed = tid in fail and (tid != "AC-52.6" or narrow)
        out.append((f, t, "unexpected", ASSERT) if failed else (f, t, "expected", ""))
    return out


RED_ROWS = _rows(set(RED_IDS))
INTERIM_ROWS = _rows(set(INTERIM_IDS))
GREEN_ROWS = _rows(set())


def _fixture(
    tmp: pathlib.Path,
    tag: str,
    reason: str,
    code: str,
    rows: list[Row],
    commit: str = "c1",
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
    (folder / "summary.json").write_text(json.dumps(summary), encoding="utf-8")
    receipt = tmp / tag / "run.txt"
    receipt.write_text(
        f"noise\ne2e-remote: {reason} exit={code} run=r1 receipts={folder}\n", encoding="utf-8"
    )
    snap = tmp / tag / "snap.json"
    snap.write_text(json.dumps({"commit": "c1"}), encoding="utf-8")
    return receipt, snap


def _set(rows: list[Row], title_start: str, status: str, message: str) -> list[Row]:
    return [
        (f, t, status, message) if t.startswith(title_start) else (f, t, s, m)
        for f, t, s, m in rows
    ]


def _drop(rows: list[Row], title_start: str) -> list[Row]:
    return [r for r in rows if not r[1].startswith(title_start)]


def selftest() -> int:
    def case(
        fn: Callable, tag: str, reason: str, code: str, rows: list[Row], **kw
    ) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            return fn(*_fixture(tmp, tag, reason, code, rows, **kw))

        return run

    timeout = "Test timeout of 30000ms exceeded."
    retried = "Error: Timed out 5000ms waiting for expect(locator).toHaveText(expected)"
    launch = "Error: electron.launch: Process failed to launch!"
    nf = ("new-failures", "40")
    cases: list[tuple[str, Callable[[pathlib.Path], list[str]], bool]] = [
        ("red passes on the planned assertion failures", case(red, "r-ok", *nf, RED_ROWS), True),
        ("red refuses exit 0", case(red, "r-ok0", "ok", "0", RED_ROWS), False),
        ("red refuses build-stale", case(red, "r-stale", "build-stale", "27", RED_ROWS), False),
        ("red refuses host-busy", case(red, "r-busy", "host-busy", "22", RED_ROWS), False),
        (
            "red refuses another commit",
            case(red, "r-commit", *nf, RED_ROWS, commit="c2"),
            False,
        ),
        (
            "red refuses a test timeout",
            case(red, "r-timeout", *nf, _set(RED_ROWS, "AC-177.3", "unexpected", timeout)),
            False,
        ),
        (
            "red refuses a retried locator wait",
            case(red, "r-retried", *nf, _set(RED_ROWS, "AC-180.6", "unexpected", retried)),
            False,
        ),
        (
            "red refuses a launch error",
            case(red, "r-launch", *nf, _set(RED_ROWS, "AC-178.10", "unexpected", launch)),
            False,
        ),
        (
            "red refuses a failure in another file",
            case(
                red,
                "r-file",
                *nf,
                [*RED_ROWS, ("other.test.ts", "AC-46.1 x", "unexpected", ASSERT)],
            ),
            False,
        ),
        (
            "red refuses a failing guard id (AC-178.9)",
            case(
                red, "r-guard", *nf, _set(RED_ROWS, "AC-178.9 Downloader 700", "unexpected", ASSERT)
            ),
            False,
        ),
        (
            "red refuses a failing kept gap test (AC-159.2)",
            case(red, "r-159", *nf, _set(RED_ROWS, "AC-159.2", "unexpected", ASSERT)),
            False,
        ),
        (
            "red refuses a skipped row",
            case(red, "r-skip", *nf, _set(RED_ROWS, "AC-177.3", "skipped", "")),
            False,
        ),
        (
            "red refuses a missing id (AC-178.10 passing)",
            case(red, "r-miss", *nf, _set(RED_ROWS, "AC-178.10", "expected", "")),
            False,
        ),
        (
            "red refuses AC-52.6 failing in one queue spec only",
            case(red, "r-526", *nf, _set(RED_ROWS, "AC-52.6 convert", "expected", "")),
            False,
        ),
        (
            "red refuses AC-178.9 not run",
            case(red, "r-nogd", *nf, _drop(RED_ROWS, "AC-178.9")),
            False,
        ),
        ("interim passes on exit 0", case(interim, "i-0", "ok", "0", GREEN_ROWS), True),
        (
            "interim passes on exit 40 with only the strip ids",
            case(interim, "i-40", *nf, INTERIM_ROWS),
            True,
        ),
        (
            "interim refuses exit 40 with AC-177.3 failing",
            case(interim, "i-177", *nf, _set(INTERIM_ROWS, "AC-177.3", "unexpected", ASSERT)),
            False,
        ),
        (
            "interim refuses exit 40 with AC-52.6 in one spec only",
            case(interim, "i-526", *nf, _set(INTERIM_ROWS, "AC-52.6 downloader", "expected", "")),
            False,
        ),
        (
            "interim refuses exit 40 with a kept emphasis test failing",
            case(interim, "i-171", *nf, _set(INTERIM_ROWS, "AC-171.7", "unexpected", ASSERT)),
            False,
        ),
        (
            "interim refuses exit 0 with AC-180.6 not run",
            case(interim, "i-180", "ok", "0", _drop(GREEN_ROWS, "AC-180.6")),
            False,
        ),
        (
            "interim refuses host-locked",
            case(interim, "i-23", "host-locked", "23", GREEN_ROWS),
            False,
        ),
        (
            "interim refuses another commit",
            case(interim, "i-commit", "ok", "0", GREEN_ROWS, commit="c2"),
            False,
        ),
        ("green passes on every prefix", case(green, "g-ok", "ok", "0", GREEN_ROWS), True),
        ("green refuses exit 40", case(green, "g-40", *nf, INTERIM_ROWS), False),
        (
            "green refuses poll-timeout",
            case(green, "g-30", "poll-timeout", "30", GREEN_ROWS),
            False,
        ),
        (
            "green refuses another commit",
            case(green, "g-commit", "ok", "0", GREEN_ROWS, commit="c2"),
            False,
        ),
        (
            "green refuses five AC-171.9 pages",
            case(green, "g-short", "ok", "0", _drop(GREEN_ROWS, "AC-171.9 page5")),
            False,
        ),
        (
            "green refuses AC-155.15 not run",
            case(green, "g-155", "ok", "0", _drop(GREEN_ROWS, "AC-155.15")),
            False,
        ),
        (
            "green refuses a skipped Transcript test",
            case(green, "g-tr", "ok", "0", _set(GREEN_ROWS, "AC-60.2", "skipped", "")),
            False,
        ),
        (
            "green refuses a non-empty new",
            case(
                green,
                "g-new",
                "ok",
                "0",
                _set(GREEN_ROWS, "AC-178.9 Convert", "unexpected", ASSERT),
            ),
            False,
        ),
    ]

    def no_line(tmp: pathlib.Path) -> list[str]:
        receipt = tmp / "noline.txt"
        receipt.write_text("nothing\n", encoding="utf-8")
        return red(receipt, receipt)

    def prefix_boundary(tmp: pathlib.Path) -> list[str]:
        """AC-178.1 must not count AC-178.10 tests as passed."""
        return _passed(
            [{"title": "AC-178.10 x", "status": "expected", "result": "passed"}], {"AC-178.1": 1}
        )

    cases.append(("red refuses a receipt with no e2e-remote line", no_line, False))
    cases.append(("a prefix never matches a longer id", prefix_boundary, False))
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
    modes = {"red": red, "interim": interim, "green": green}
    if (
        len(argv) == 5
        and argv[0] in modes
        and argv[1] == "--run-receipt"
        and argv[3] == "--snapshot"
    ):
        problems = modes[argv[0]](pathlib.Path(argv[2]), pathlib.Path(argv[4]))
        for p in problems:
            print("PROBLEM:", p)
        print(f"remote-check {argv[0]}: {len(problems)} problem(s)")
        return 1 if problems else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
