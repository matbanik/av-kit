"""Session 108 gate step ``e2e-remote`` under D-1685 (task H1-2; decision D-1688).

Row 11's Green ran on the E2E host DELL-7020 (D-1684). Its ``remote-check.py green`` finds two
problems, both from rows of the host, not of this plan: the run ends ``new-failures exit=40``,
and ``new`` holds rows of files outside the plan's diff (clipboard specs the host does not gate,
and capture-picker specs whose picker stub needs a .NET runtime the host lacks). D-1685 accepted
these rows for rows 4, 7 and 11 when each is the same row, with the same status, as in row 4's
Red run. This script applies that rule mechanically, without naming a test:

``host-parity.py --run-receipt FILE --snapshot FILE --baseline-receipt FILE`` runs
``remote-check.py green`` on the run unchanged and passes when it has no problem, or when:

* its only problems are the ``new-failures exit=40`` line and the ``new is not empty`` line,
  so every required AC, the transcript spec and the snapshot commit pass;
* the baseline receipt's run (row 4) ended ``new-failures exit=40`` on the same host label;
* every ``new`` row of the run is a ``new`` row of the baseline with the same status, and its
  report row has the same status, result and first error message in both runs;
* no ``new`` row's file is one of the snapshot's paths (the files this plan writes).

``--selftest`` runs one fixture per refusal. Exit 0 pass, 1 problem, 2 usage.
"""

from __future__ import annotations

import importlib.util
import json
import pathlib
import sys
import tempfile
from collections.abc import Callable

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qtt_remote_check", HERE / "remote-check.py")
assert _spec is not None and _spec.loader is not None
rc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rc)

ALLOWED = ("the run ended new-failures exit=40, not ok exit=0", "new is not empty: ")


def _run(receipt: pathlib.Path) -> tuple[str | None, dict | None, list[dict] | None]:
    m = rc.last_line(receipt)
    if m is None:
        return None, None, None
    folder = pathlib.Path(m.group("dir").strip())
    summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    report = folder / "host" / "report.json"
    rows = rc.report_rows(report) if report.is_file() else None
    return f"{m.group('reason')} exit={m.group('exit')}", summary, rows


def parity(receipt: pathlib.Path, snapshot: pathlib.Path, baseline: pathlib.Path) -> list[str]:
    green = rc.green(receipt, snapshot)
    for p in green:
        print("remote-check green PROBLEM:", p)
    print(f"remote-check green: {len(green)} problem(s)")
    if not green:
        print("host-parity: green passed as it stands")
        return []
    other = [p for p in green if not p.startswith(ALLOWED)]
    problems = [f"green problem outside D-1685: {p}" for p in other]
    if len(green) - len(other) != 2:
        problems.append(f"{len(green) - len(other)} D-1685 problem(s), not the exit and new lines")
    ended, summary, rows = _run(receipt)
    b_ended, b_summary, b_rows = _run(baseline)
    if summary is None or rows is None:
        return [*problems, f"no run folder or report for {receipt}"]
    if b_summary is None or b_rows is None:
        return [*problems, f"no run folder or report for {baseline}"]
    b_run, b_label = b_summary.get("run_id"), b_summary.get("label")
    print(f"host-parity baseline: {b_ended} run {b_run} label {b_label}")
    if b_ended != "new-failures exit=40":
        problems.append(f"the baseline run ended {b_ended}, not new-failures exit=40")
    if summary.get("label") != b_summary.get("label"):
        problems.append(f"host label {summary.get('label')} is not {b_summary.get('label')}")
    written = {
        rc._name(p) for p in json.loads(snapshot.read_text(encoding="utf-8")).get("paths", {})
    }
    b_new = {
        (rc._name(n.get("file")), str(n.get("title"))): n.get("status")
        for n in b_summary.get("new") or []
    }

    def by_key(rs: list[dict]) -> dict[tuple[str, str], dict]:
        return {(rc._name(r["file"]), r["title"]): r for r in rs}

    now_rows, base_rows = by_key(rows), by_key(b_rows)
    new = summary.get("new") or []
    for n in new:
        key = (rc._name(n.get("file")), str(n.get("title")))
        label = f"{key[0]}: {key[1]}"
        if key[0] in written:
            problems.append(f"{label}: its file is one this plan writes")
        if key not in b_new:
            problems.append(f"{label}: not new in the baseline run")
        elif b_new[key] != n.get("status"):
            problems.append(f"{label}: {n.get('status')}, baseline {b_new[key]}")
        a, b = now_rows.get(key), base_rows.get(key)
        if a is None or b is None:
            problems.append(f"{label}: missing from a report")
            continue
        for field in ("status", "result", "message"):
            if a[field] != b[field]:
                problems.append(f"{label}: report {field} differs from the baseline")
        print(f"host-parity row: {label} [{a['status']}/{a['result']}] equal to the baseline")
    print(f"host-parity: {len(new)} new row(s) checked against the baseline run")
    return problems


# --- selftest
HOST = [
    (
        "capture-picker.test.ts",
        "picker confirm",
        "unexpected",
        "Error: expect(x).toBe(0) 2147516547",
    ),
    ("copy-system-clipboard.test.ts", "clipboard copy", "skipped", ""),
]


def _fx(tmp: pathlib.Path, tag: str, reason: str, code: str, rows: list, paths: dict, label: str):
    receipt, snap = rc._fixture(tmp, tag, reason, code, rows)
    folder = rc.last_line(receipt).group("dir").strip()
    s_p = pathlib.Path(folder) / "summary.json"
    summary = json.loads(s_p.read_text(encoding="utf-8"))
    summary.update(label=label, run_id=tag)
    s_p.write_text(json.dumps(summary), encoding="utf-8")
    snap.write_text(json.dumps({"commit": "c1", "paths": paths}), encoding="utf-8")
    return receipt, snap


def selftest() -> int:
    paths = {"ui/tests/e2e/queue-toolbar-start.test.ts": "x"}

    def case(
        green_rows: list,
        base_rows: list,
        green_end: tuple[str, str] = ("new-failures", "40"),
        base_end: tuple[str, str] = ("new-failures", "40"),
        base_label: str = "dell-7020",
        snap_paths: dict | None = None,
    ) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            g, s = _fx(tmp, "g", *green_end, green_rows, snap_paths or paths, "dell-7020")
            b, _ = _fx(tmp, "b", *base_end, base_rows, paths, base_label)
            return parity(g, s, b)

        return run

    green_host = rc.GREEN_ROWS + HOST
    red_host = rc.RED_ROWS + HOST
    changed = [
        (f, t, "unexpected", "Error: expect(a).toBe(b) other") if f == HOST[0][0] else (f, t, s, m)
        for f, t, s, m in green_host
    ]
    cases: list[tuple[str, Callable[[pathlib.Path], list[str]], bool]] = [
        ("strict green", case(rc.GREEN_ROWS, red_host, green_end=("ok", "0")), True),
        ("host rows equal", case(green_host, red_host), True),
        ("an AC not passed", case(rc._drop(green_host, "AC-178.9"), red_host), False),
        ("row not in baseline", case(green_host, rc.RED_ROWS + HOST[:1]), False),
        (
            "status differs",
            case(rc._set(green_host, "clipboard copy", "unexpected", "x"), red_host),
            False,
        ),
        ("message differs", case(changed, red_host), False),
        ("baseline not exit 40", case(green_host, red_host, base_end=("ok", "0")), False),
        ("other host label", case(green_host, red_host, base_label="mini-air"), False),
        (
            "row in a written file",
            case(green_host, red_host, snap_paths={"ui/tests/e2e/capture-picker.test.ts": "x"}),
            False,
        ),
    ]
    bad = 0
    with tempfile.TemporaryDirectory() as td:
        for i, (name, fn, want_ok) in enumerate(cases):
            tmp = pathlib.Path(td) / str(i)
            tmp.mkdir()
            problems = fn(tmp)
            ok = (not problems) == want_ok
            bad += not ok
            print(f"selftest {'ok ' if ok else 'BAD'} {name}: {len(problems)} problem(s)")
    print(f"host-parity selftest: {len(cases) - bad}/{len(cases)} ok")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        return selftest()
    if len(argv) == 6 and argv[0::2] == ["--run-receipt", "--snapshot", "--baseline-receipt"]:
        problems = parity(pathlib.Path(argv[1]), pathlib.Path(argv[3]), pathlib.Path(argv[5]))
        for p in problems:
            print("PROBLEM:", p)
        print(f"host-parity: {len(problems)} problem(s)")
        return 1 if problems else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
