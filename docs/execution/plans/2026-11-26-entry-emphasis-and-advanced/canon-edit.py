"""Session 105 canon edits (task row 8; AC-171.11, AC-172.11). A copy of Session 106's
(2026-11-26-app-auto-update/canon-edit.py), itself from Session 103's, 104's and 102's, with this
plan's SLUG, EDITS and grouping row.

``EDITS`` maps a repository path to its (old text, new text) pairs. Each old text must occur
exactly once (S13); ``\\n`` in a text becomes the file's own line ending. The script copies each
file's bytes before the edit to ``R/canon-before/<path>`` (and refuses a rerun whose before-copy
differs from the file it would edit, unless the file already holds the edits), then writes the
files. The same run then sets the status cell of the grouping file's ``| 105 |`` row to
``| executed (Session 105) |`` (LF file). The cell it replaces is ``planning``, ``planned`` or
``plan approved (round 2)``, the text the orchestrator wrote after the plan's approval (D-1514).
``--grouping`` does only the grouping step.

``row-check.py canon`` checks the result against the before-copies.
"""

from __future__ import annotations

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = "2026-11-26-entry-emphasis-and-advanced"
RECEIPTS = pathlib.Path("C:/Temp/av-kit") / SLUG
GROUPING = ".agent/context/grouping/2026-11-26-ui-findings-and-auto-update-session-grouping.md"

TESTS_171 = (
    "| Tests | Unit: the token contrast, and no raw colour in the changed components. Electron E2E "
    "on the real app in both themes: each emphasis section's computed background differs from "
    'the page background and comes from the token. | Local Canon; Mat, 2026-11-16 ("This should '
    'be done with framework and scripts!") |\n'
)
DELIVERED_171 = (
    "\n> **Delivered (Session 105).**\n"
    "> - `EMPHASIS_TOKENS`: `styles.css` defines `--color-emphasis` and `--color-emphasis-edge` "
    "in both theme blocks, candidate A of the measured proposal (the accent wash; D-1500): dark "
    "`#323d4a` with edge `#5e93a3`, light `#e8edf2` with edge `#427c90`.\n"
    "> - `EMPHASIS_FRAME`: one class, `.emphasis-frame` (surface, 1 px edge, the medium radius, "
    "0.75 rem padding), beside `.outline-btn`, is the only way a component uses the tokens "
    "(D-1501).\n"
    "> - `EMPHASIS_WHERE` and `STATUS_TEXT_GROUND`: the frame holds the Downloader's URL row "
    "(`download-url-section`), the Transcript channel row (`transcript-channel-section`) and the "
    "How it works card on all six pages; status lines, error lines, hints and the options row "
    "stay outside (D-1502).\n"
    "> - `EMPHASIS_FLOORS`, measured on the shipped values (dark, light): fg 10.36 and 12.42, "
    "fg-muted 8.32 and 6.43, accent 7.98 and 6.17, accent on its 12 % tint 5.90 and 5.19, on its "
    "20 % tint 4.88 and 4.57, the edge against the page 4.19 and 4.30, and the surface against "
    "the page 1.29 and 1.09.\n"
    "> - The help images were taken again by script (D-1506). Electron E2E "
    "(`ui/tests/e2e/entry-emphasis.test.ts`) checks each framed section in both themes on the "
    "real app.\n"
    "> - AC-171.1 to AC-171.11. Plan `docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/`"
    ".\n"
)
TESTS_172 = (
    "| Tests | Unit: the trigger's variant and chevron, the label's tie to the input, and the note "
    "by mode. Electron E2E on the real app: the trigger has a border or background, the open "
    "panel's background differs from the page's, and the gap test still passes. | Local Canon; "
    'Mat, 2026-11-16 ("This should be done with framework and scripts!") |\n'
)
DELIVERED_172 = (
    "\n> **Delivered (Session 105).**\n"
    "> - `ADVANCED_TRIGGER`: the Downloader's Advanced disclosure uses the secondary button look "
    "(a tinted fill and accent text) and the Disclosure's own chevron, at this call site only "
    "(D-1504).\n"
    "> - `ADVANCED_SURFACE`: the open panel's wrapper (`add-advanced-surface`) carries "
    "`.emphasis-frame`, the same two tokens as [§Entry section emphasis "
    "(residual)](#entry-section-emphasis-residual) (D-1503).\n"
    "> - `PROFILE_LABEL`, `PROFILE_HINT` and `BROWSER_NOTE`: in Browser mode the profile field "
    'has the visible label `Profile` tied to the input, the hint "Leave empty to let yt-dlp '
    'choose." (`cookie-profile-hint`, named by `aria-describedby`), and the note "Close the '
    'browser first." (`cookie-browser-note`) in muted text above Test Cookies (D-1505).\n'
    "> - `IDS_APPENDED`: the four new ids follow `error-banner` in the Downloader's id list; the "
    "panel's eight ids, their order, what each cookie mode shows, the status slot and the 16 px "
    "gap hold. Electron E2E (`ui/tests/e2e/downloader-advanced-affordance.test.ts`) checks the "
    "trigger, the panel surface and the texts on the real app, and "
    "`downloader-advanced-gap.test.ts` passes unchanged.\n"
    "> - AC-172.1 to AC-172.11. Plan `docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/`"
    ".\n"
)

#: Written at row 8 from implementation-plan.md and task row 8.
EDITS: dict[str, list[tuple[str, str]]] = {
    "docs/build-plan/11-page-layout.md": [
        (TESTS_171, TESTS_171 + DELIVERED_171),
        (TESTS_172, TESTS_172 + DELIVERED_172),
        ("the browser's default profile", "the profile yt-dlp chooses"),
        ('"Close browser first" note', '"Close the browser first." note'),
    ],
    "docs/build-plan/06-gui.md": [
        (
            "| Optional profile name for multi-profile browsers |",
            "| Optional profile name for multi-profile browsers. Visible label `Profile`; hint "
            '"Leave empty to let yt-dlp choose." (Browser mode only; MEU-172, D-1505) |',
        ),
        (
            'Warning: "Close browser first!"',
            'Note in Browser mode: "Close the browser first."',
        ),
    ],
}


def apply(raw: bytes, edits: list[tuple[str, str]], path: str) -> tuple[bytes, list[str]]:
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = raw.decode("utf-8")
    problems: list[str] = []
    for old, new in edits:
        o, n = old.replace("\n", nl), new.replace("\n", nl)
        count = text.count(o)
        if count != 1:
            problems.append(f"{path}: the old text occurs {count} time(s): {old[:60]!r}")
            continue
        text = text.replace(o, n)
    return text.encode("utf-8"), problems


def grouping(root: pathlib.Path = ROOT) -> int:
    p = root / GROUPING
    raw = p.read_bytes()
    lines = raw.split(b"\n")
    rows = [i for i, line in enumerate(lines) if line.startswith(b"| 105 |")]
    if len(rows) != 1:
        print(f"refused: {len(rows)} row(s) start '| 105 |'")
        return 1
    row = lines[rows[0]]
    if b"| executed (Session 105) |" in row:
        print("grouping: row 105 already reads executed (Session 105)")
        return 0
    # The orchestrator set the cell to `plan approved (round 2)` after the approval (D-1514).
    for old in (b"| planning |", b"| planned |", b"| plan approved (round 2) |"):
        if row.count(old) == 1:
            lines[rows[0]] = row.replace(old, b"| executed (Session 105) |")
            p.write_bytes(b"\n".join(lines))
            print("grouping: row 105 now reads executed (Session 105)")
            return 0
    print(f"refused: row 105 has no single planning cell: {row[:120]!r}")
    return 1


def edit() -> int:
    if not EDITS:
        print("refused: EDITS not written")
        return 1
    plans: dict[str, bytes] = {}
    problems: list[str] = []
    for path, pairs in EDITS.items():
        target = ROOT / path
        raw = target.read_bytes()
        before = RECEIPTS / "canon-before" / path
        if before.is_file() and before.read_bytes() != raw:
            done, probs = apply(before.read_bytes(), pairs, path)
            if not probs and done == raw:
                print(f"canon-edit {path}: already applied")
                continue
            problems.append(f"{path}: the before-copy differs and the edits are not applied")
            continue
        out, probs = apply(raw, pairs, path)
        problems += probs
        plans[path] = out
    if problems:
        for p in problems:
            print("refused:", p)
        return 1
    for path, out in plans.items():
        before = RECEIPTS / "canon-before" / path
        before.parent.mkdir(parents=True, exist_ok=True)
        if not before.is_file():
            before.write_bytes((ROOT / path).read_bytes())
        (ROOT / path).write_bytes(out)
        print(f"canon-edit {path}: {len(EDITS[path])} edit(s) written")
    return 0


def main(argv: list[str]) -> int:
    if argv == ["--grouping"]:
        return grouping()
    if argv:
        print("usage: canon-edit.py [--grouping]")
        return 2
    code = edit()
    if code:
        return code
    return grouping()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
