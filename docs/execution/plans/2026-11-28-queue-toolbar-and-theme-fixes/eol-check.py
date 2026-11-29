"""Session 108 line-ending check (task row 0, the rows that write a scope file, and the gate's
``line-endings`` step; implementation-plan.md §Verification Plan 1, §Files Modified). A copy of
Session 105's (2026-11-26-entry-emphasis-and-advanced/eol-check.py), itself of Session 106's,
103's, 104's and 102's (D-1510), with this plan's scope and copies. Session 92's SNAPSHOT kind
and its selftest cases are kept; no scope path here uses it. The help images are binary and are
checked by ``row-check.py help-images``.

For each scope path the file now is compared with its row-0 bytes, which row 0 copied to
``C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/baseline-copies/<path>``. The row-0
kind is measured from those bytes (Python bytes, never grep) and must equal the kind the plan
names:

* a CRLF file must have no bare LF;
* an LF file must have no CR;
* a SNAPSHOT file (``baseline-snapshot.json``) is CRLF at row 0; while its bytes equal the row-0
  copy (before row 7, or after D-1161 restored them) it passes as CRLF; once the audit has
  written it, it must hold no CR (the audit writes LF JSON; nobody converts it back);
* a new file (absent at row 0) must have no CR; a new file not yet written is reported, not
  failed;
* in a MIXED file every line inserted or changed since row 0 (``difflib`` opcodes over the lines
  without their endings) must end like the line before it, or like the line after it when it is
  the first line of the file; a line whose text did not change must keep its row-0 ending;
  a line moved within the file (its text and ending removed in one place and inserted in
  another, as MEU-177's slot move does) may keep its own row-0 ending instead.

A modified path that is missing now fails. Usage, from the repository root::

    python eol-check.py            # check every scope path
    python eol-check.py --selftest # each rule, on fixtures in a scratch folder
"""

from __future__ import annotations

import collections
import difflib
import pathlib
import sys
import tempfile

COPIES = pathlib.Path("C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/baseline-copies")
PLAN = "docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes"
HANDOFFS = ".agent/context/handoffs/2026-11-28-queue-toolbar-and-theme-fixes"
HANDOFF_177 = f"{HANDOFFS}-MEU-177-handoff.md"
HANDOFF_178 = f"{HANDOFFS}-MEU-178-handoff.md"
HANDOFF_180 = f"{HANDOFFS}-MEU-180-handoff.md"
IMPL_REVIEW = f"{HANDOFFS}-implementation-critical-review.md"
PLAN_REVIEW = f"{HANDOFFS}-plan-critical-review.md"
REFLECTION = "docs/execution/reflections/2026-11-28-queue-toolbar-and-theme-fixes-reflection.md"
GROUPING = ".agent/context/grouping/2026-11-28-dev-runtime-and-ui-polish-session-grouping.md"
PROPOSAL = "docs/proposals/2026-11-28-queue-toolbar-strip-mockup.html"
CR = b"\r"
CRLF = b"\r\n"
LF = b"\n"

#: Every §Files Modified path with the kind measured at row 0 (the help images are binary).
PRODUCT = {
    "ui/src/renderer/src/features/downloader/DownloaderPage.tsx": "MIXED",
    "ui/src/renderer/src/components/queue/QueueToolbar.tsx": "CRLF",
    "ui/src/renderer/src/components/queue/QueueHeaderRow.tsx": "CRLF",
    "ui/src/renderer/src/styles.css": "CRLF",
    "ui/src/renderer/src/components/help/HelpCard.tsx": "LF",
    "ui/src/renderer/src/lib/theme.ts": "LF",
    "ui/src/renderer/src/assets/help/manifest.json": "LF",
    "ui/tests/unit/fixtures/queue-slot-baseline.json": "CRLF",
    "ui/tests/unit/theme-text-and-boot.test.tsx": "NEW",
    "ui/tests/unit/queue-toolbar-strip.test.ts": "NEW",
    "ui/tests/unit/downloader-page.behavior.test.ts": "MIXED",
    "ui/tests/e2e/downloader-add-status-position.test.ts": "NEW",
    "ui/tests/e2e/queue-toolbar-start.test.ts": "NEW",
    "ui/tests/e2e/theme-boot-answer.test.ts": "NEW",
    "ui/tests/e2e/downloader-advanced-gap.test.ts": "LF",
    "ui/tests/e2e/download-queue.test.ts": "LF",
    "ui/tests/e2e/convert-queue.test.ts": "LF",
    "ui/tests/e2e/test-ids.ts": "CRLF",
    "docs/build-plan/11-page-layout.md": "CRLF",
    "docs/build-plan/10-queue-card-ui.md": "CRLF",
    "docs/build-plan/06-gui.md": "CRLF",
}
#: The §Test pins files and the "Read, never changed" files: byte-identical to row 0.
#: ``boot-theme.ts`` is at ``ui/src/renderer/src/boot-theme.ts`` (the plan's ``lib/`` path does
#: not exist); ``QueueHeaderFrame`` is defined inside ``QueueHeaderRow.tsx``.
PINS = {
    "ui/tests/unit/layout-primitives.test.ts": "CRLF",
    "ui/tests/unit/capture-action-row.test.ts": "CRLF",
    "ui/tests/unit/downloader-page.test.ts": "MIXED",
    "ui/tests/unit/light-accent-contrast.test.ts": "LF",
    "ui/tests/unit/entry-emphasis.test.ts": "LF",
    "ui/tests/unit/help-card.test.ts": "CRLF",
    "ui/tests/unit/help-quick-start.test.tsx": "LF",
    "ui/tests/unit/help-shots-privacy.test.ts": "LF",
    "ui/tests/unit/queue-header-row.test.tsx": "LF",
    "ui/tests/unit/queue-toolbar.test.ts": "CRLF",
    "ui/tests/unit/queue-pause-feedback.test.tsx": "LF",
    "ui/tests/unit/theme.test.ts": "LF",
    "ui/tests/unit/theme-selects.test.tsx": "CRLF",
    "ui/tests/unit/transcript-page.test.ts": "LF",
    "ui/tests/unit/transcript-page.behavior.test.ts": "CRLF",
    "ui/tests/unit/convert-page.test.ts": "MIXED",
    "ui/tests/unit/convert-page.behavior.test.ts": "CRLF",
    "ui/tests/unit/layout-canon.test.ts": "LF",
    "ui/tests/unit/queue-canon.test.ts": "CRLF",
    "ui/tests/unit/gui-actions-audit.test.ts": "CRLF",
    "ui/tests/unit/queue-card-slots.test.tsx": "CRLF",
    "ui/tests/e2e/queue-pause-feedback.test.ts": "LF",
    "ui/tests/e2e/downloader-advanced-affordance.test.ts": "LF",
    "ui/tests/e2e/entry-emphasis.test.ts": "LF",
    "ui/tests/e2e/transcript-queue.test.ts": "LF",
    "ui/tests/e2e/settings.test.ts": "CRLF",
    "ui/tests/e2e/theme-probe.ts": "CRLF",
    "ui/src/renderer/src/features/transcript/TranscriptToolbar.tsx": "CRLF",
    "ui/src/renderer/src/features/transcript/TranscriptPage.tsx": "CRLF",
    "ui/src/renderer/src/components/queue/QueueSelectionHeader.tsx": "CRLF",
    "ui/src/renderer/src/components/help/quick-start.json": "LF",
    "ui/src/renderer/src/lib/api.ts": "CRLF",
    "ui/src/renderer/src/boot-theme.ts": "LF",
    "ui/tests/help-shots/stage.ts": "LF",
    "ui/tests/e2e/electron-app.ts": "LF",
    "tools/e2e_remote.py": "LF",
    "tools/e2e_host/known-failures.json": "LF",
}
SHARED_KINDS = {
    "docs/BUILD_PLAN.md": "LF",
    ".agent/context/meu-registry.md": "LF",
    ".agent/context/meu-status.yaml": "LF",
    ".agent/context/known-issues.yaml": "CRLF",
    ".agent/context/known-issues.md": "CRLF",
    ".agent/context/current-focus.md": "CRLF",
    "docs/execution/metrics.md": "CRLF",
    GROUPING: "LF",
    PROPOSAL: "LF",
}
OWN = {
    f"{PLAN}/implementation-plan.md": "LF",
    f"{PLAN}/task.md": "LF",
    PLAN_REVIEW: "LF",
    IMPL_REVIEW: "NEW",
    HANDOFF_177: "NEW",
    HANDOFF_178: "NEW",
    HANDOFF_180: "NEW",
    REFLECTION: "NEW",
}
SCOPE = {**PRODUCT, **PINS, **SHARED_KINDS, **OWN}


def kind_of(raw: bytes) -> str:
    crlf = raw.count(CRLF)
    bare = raw.count(LF) - crlf
    if crlf and bare:
        return "MIXED"
    if crlf:
        return "CRLF"
    if bare:
        return "LF"
    return "none"


def split_lines(raw: bytes) -> list[tuple[bytes, bytes]]:
    """Each line as (text, ending), ending one of CRLF, LF, CR or empty for a last line."""
    out: list[tuple[bytes, bytes]] = []
    for line in raw.splitlines(keepends=True):
        if line.endswith(CRLF):
            out.append((line[:-2], CRLF))
        elif line.endswith((LF, CR)):
            out.append((line[:-1], line[-1:]))
        else:
            out.append((line, b""))
    return out


def _name(ending: bytes) -> str:
    return {CRLF: "CRLF", LF: "LF", CR: "CR", b"": "none"}[ending]


def mixed_problems(old: bytes, new: bytes, path: str) -> list[str]:
    a, b = split_lines(old), split_lines(new)
    problems: list[str] = []
    matcher = difflib.SequenceMatcher(None, [t for t, _ in a], [t for t, _ in b], autojunk=False)
    last = len(b) - 1
    opcodes = matcher.get_opcodes()
    removed: collections.Counter[tuple[bytes, bytes]] = collections.Counter(
        a[i] for tag, i1, i2, _, _ in opcodes if tag in ("replace", "delete") for i in range(i1, i2)
    )
    for tag, i1, i2, j1, j2 in opcodes:
        if tag == "equal":
            for i, j in zip(range(i1, i2), range(j1, j2)):
                if a[i][1] != b[j][1] and not (j == last and b[j][1] == b""):
                    moved = f"{_name(a[i][1])} -> {_name(b[j][1])}"
                    problems.append(f"{path}:{j + 1}: unchanged line's ending moved {moved}")
        elif tag in ("replace", "insert"):
            for j in range(j1, j2):
                ending = b[j][1]
                if j == last and ending == b"":
                    continue
                if removed[b[j]] > 0:  # a moved line keeping its own row-0 ending
                    removed[b[j]] -= 1
                    continue
                if j > 0:
                    want, where = b[j - 1][1], "before"
                elif len(b) > 1:
                    want, where = b[1][1], "after"
                else:
                    continue
                if ending != want:
                    problems.append(
                        f"{path}:{j + 1}: new or changed line ends {_name(ending)}, "
                        f"the line {where} it ends {_name(want)}"
                    )
    return problems


def check(
    root: pathlib.Path, copies: pathlib.Path, scope: dict[str, str]
) -> tuple[list[str], list[str]]:
    problems: list[str] = []
    notes: list[str] = []
    for path, expected in scope.items():
        base = copies / path
        now = root / path
        old = base.read_bytes() if base.is_file() else None
        if expected == "NEW":
            if old is not None:
                problems.append(f"{path}: the plan names it new, but row 0 copied it")
                continue
            if not now.is_file():
                notes.append(f"{path}: new, not written yet")
                continue
            raw = now.read_bytes()
            cr = raw.count(CR)
            if cr:
                problems.append(f"{path}: a new file holds {cr} CR byte(s)")
            notes.append(f"{path}: new, {kind_of(raw)}, CR {cr}")
            continue
        if old is None:
            problems.append(f"{path}: no row-0 copy under {copies.as_posix()}")
            continue
        base_kind = kind_of(old)
        if expected == "SNAPSHOT":
            if base_kind != "CRLF":
                problems.append(f"{path}: row-0 kind {base_kind}, the plan names CRLF at row 0")
                continue
            if not now.is_file():
                problems.append(f"{path}: missing now")
                continue
            raw = now.read_bytes()
            if raw == old:
                notes.append(f"{path}: SNAPSHOT, the row-0 CRLF bytes")
                continue
            cr = raw.count(CR)
            if cr:
                problems.append(f"{path}: the written snapshot holds {cr} CR byte(s); LF expected")
            notes.append(f"{path}: SNAPSHOT, written since row 0, {kind_of(raw)}, CR {cr}")
            continue
        if base_kind != expected:
            problems.append(f"{path}: row-0 kind {base_kind}, the plan names {expected}")
            continue
        if not now.is_file():
            problems.append(f"{path}: missing now")
            continue
        raw = now.read_bytes()
        crlf = raw.count(CRLF)
        bare = raw.count(LF) - crlf
        lone_cr = raw.count(CR) - crlf
        if expected == "CRLF" and (bare or lone_cr):
            problems.append(f"{path}: CRLF file holds {bare} bare LF and {lone_cr} lone CR")
        elif expected == "LF" and raw.count(CR):
            problems.append(f"{path}: LF file holds {raw.count(CR)} CR byte(s)")
        elif expected == "MIXED":
            if lone_cr:
                problems.append(f"{path}: MIXED file holds {lone_cr} lone CR")
            problems += mixed_problems(old, raw, path)
        changed = "changed" if raw != old else "unchanged"
        notes.append(f"{path}: {expected}, crlf {crlf}, bare_lf {bare}, {changed} since row 0")
    return problems, notes


#: name, kind, row-0 bytes (None: new), bytes now (None: absent), whether it should pass.
CASES: tuple[tuple[str, str, bytes | None, bytes | None, bool], ...] = (
    ("crlf-kept", "CRLF", b"a\r\nb\r\n", b"a\r\nx\r\nb\r\n", True),
    ("crlf-bare-lf", "CRLF", b"a\r\nb\r\n", b"a\r\nx\nb\r\n", False),
    ("crlf-missing", "CRLF", b"a\r\n", None, False),
    ("lf-kept", "LF", b"a\nb\n", b"a\nx\nb\n", True),
    ("lf-cr", "LF", b"a\nb\n", b"a\r\nb\n", False),
    ("new-lf", "NEW", None, b"a\nb\n", True),
    ("new-cr", "NEW", None, b"a\r\nb\n", False),
    ("new-absent", "NEW", None, None, True),
    ("new-but-copied", "NEW", b"a\n", b"a\n", False),
    ("kind-drift", "CRLF", b"a\nb\n", b"a\nb\n", False),
    ("mixed-insert-after-crlf", "MIXED", b"a\r\nb\nc\n", b"a\r\nx\r\nb\nc\n", True),
    ("mixed-insert-after-lf", "MIXED", b"a\r\nb\nc\n", b"a\r\nb\nx\nc\n", True),
    ("mixed-insert-wrong", "MIXED", b"a\r\nb\nc\n", b"a\r\nb\nx\r\nc\n", False),
    ("mixed-change-follows-before", "MIXED", b"a\r\nb\nc\n", b"a\r\nB\r\nc\n", True),
    ("mixed-change-wrong", "MIXED", b"a\r\nb\nc\n", b"a\r\nb\nC\r\n", False),
    ("mixed-top-follows-next", "MIXED", b"a\r\nb\n", b"x\r\na\r\nb\n", True),
    ("mixed-top-wrong", "MIXED", b"a\r\nb\n", b"x\na\r\nb\n", False),
    ("mixed-unchanged-moved", "MIXED", b"a\r\nb\nc\n", b"a\nb\nc\n", False),
    ("mixed-lone-cr", "MIXED", b"a\r\nb\n", b"a\r\nb\rc\n", False),
    ("mixed-moved-keeps-own", "MIXED", b"a\nb\nx\r\ny\r\nc\n", b"a\nx\r\ny\r\nb\nc\n", True),
    ("mixed-moved-ending-changed", "MIXED", b"a\nb\nx\nc\r\n", b"a\nx\r\nb\nc\r\n", False),
    ("snapshot-row0", "SNAPSHOT", b"{\r\n}\r\n", b"{\r\n}\r\n", True),
    ("snapshot-written-lf", "SNAPSHOT", b"{\r\n}\r\n", b"{\n  x\n}\n", True),
    ("snapshot-written-crlf", "SNAPSHOT", b"{\r\n}\r\n", b"{\r\n  x\r\n}\r\n", False),
    ("snapshot-row0-lf", "SNAPSHOT", b"{\n}\n", b"{\n}\n", False),
    ("snapshot-missing", "SNAPSHOT", b"{\r\n}\r\n", None, False),
)


def selftest() -> int:
    failures: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp) / "work"
        copies = pathlib.Path(tmp) / "copies"
        for name, kind, old, new, want in CASES:
            path = f"{name}.txt"
            if old is not None:
                (copies / path).parent.mkdir(parents=True, exist_ok=True)
                (copies / path).write_bytes(old)
            if new is not None:
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_bytes(new)
            problems, _ = check(root, copies, {path: kind})
            passed = not problems
            got, expected = ("pass" if passed else "refused"), ("pass" if want else "refused")
            reason = " -- " + problems[0] if problems else ""
            print(f"{name}: {got} (expected {expected}){reason}")
            if passed != want:
                failures.append(name)
    print(f"eol-check selftest: {len(CASES)} case(s), {len(failures)} wrong: {failures}")
    return 1 if failures else 0


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        return selftest()
    if argv:
        print("usage: eol-check.py [--selftest]")
        return 2
    problems, notes = check(pathlib.Path.cwd(), COPIES, SCOPE)
    for n in notes:
        print("eol", n)
    for p in problems:
        print("EOL-CHECK:", p)
    print(f"eol-check: {len(SCOPE)} scope path(s), {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
