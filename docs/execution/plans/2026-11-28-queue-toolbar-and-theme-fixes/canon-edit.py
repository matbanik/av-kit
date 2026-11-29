"""Session 108 canon edits (task rows 8 and 12; implementation-plan.md §BUILD_PLAN.md Audit). A
copy of Session 107's (2026-11-28-runtime-and-app-menu/canon-edit.py), itself from Session 105's
(2026-11-26-entry-emphasis-and-advanced/canon-edit.py) and Session 106's, 103's, 104's and
102's, with this plan's SLUG, grouping row and two parts.

``EDITS`` maps a repository path to its (old text, new text) pairs. Each old text must occur
exactly once (S13); ``\\n`` in a text becomes the file's own line ending. ``PARTS`` names the
paths of each part: ``--part 177-180`` (row 8) writes the Delivered notes of 11 §Downloader add
status position (residual) and 06 §Theme text and boot (residual); ``--part 178`` (row 12) writes
the note of 10 §Queue toolbar start (residual) and sets the grouping's §6 row 108 from
``proposed`` to ``executed (Session 108)`` (LF file). The script copies each file's bytes before
the edit to ``R/canon-before/<path>`` (and refuses a rerun whose before-copy differs from the
file it would edit, unless the file already holds the edits), then writes the files.

Row 8 ran with the E2E rows 4 and 7 blocked (D-1683); after they ran on DELL-7020 (D-1684,
D-1685), D-1686 rewrote the 11 and 06 notes to their outcome in place, and D-1687 rewrote the
178 note to rows 4 and 11's outcomes before row 12 ran ``--part 178``.

``row-check.py canon --part <part>`` checks the result against the before-copies.
"""

from __future__ import annotations

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = "2026-11-28-queue-toolbar-and-theme-fixes"
RECEIPTS = pathlib.Path("C:/Temp/av-kit") / SLUG
GROUPING = ".agent/context/grouping/2026-11-28-dev-runtime-and-ui-polish-session-grouping.md"
PLAN_REF = f"Plan `docs/execution/plans/{SLUG}/`."
SCRIPTS = '| Local Canon; Mat, 2026-11-16 ("This should be done with framework and scripts!") |'

H11 = "docs/build-plan/11-page-layout.md"
H06 = "docs/build-plan/06-gui.md"
H10 = "docs/build-plan/10-queue-card-ui.md"

NOTE_11 = (
    "\n> **Delivered (Session 108).**\n> - `STATUS_PLACE` and "
    "`STATUS_SLOT_KEPT`: the add status slot (the `add-status` and `error-banner` lines) moves "
    "unchanged into the add form, after the options row that holds `quality-select` and before "
    "the `add-advanced-toggle` disclosure, outside the emphasis frame. It gets no new test id; "
    "tests find it as the parent of `add-status` (D-1671).\n> - The gap test "
    "`downloader-advanced-gap.test.ts` changes only in `measure()`'s slot lookup, a `toggle` box "
    "and AC-159.5's two position lines: the status top at or below the form's top, and its "
    "bottom at or above the toggle's top (D-1667).\n> - The unit tests AC-177.1 and AC-177.2 "
    "pass. The Electron E2E specs AC-177.3 and AC-177.4 failed by an expect before the move and "
    "pass after it, on the E2E host DELL-7020 (D-1684; task.md rows 4 and 7). "
    "`DOWNLOADER-ADD-STATUS-BELOW-ADVANCED` is resolved and MEU-177 is `ready_for_review` "
    "(D-1686).\n> - Plan decisions D-1667 and D-1671, execution decisions D-1684 to D-1686.\n> - "
    f"{PLAN_REF}\n"
)

NOTE_06 = (
    "\n> **Delivered (Session 108).**\n> - `MUTED_TOKEN`: the How "
    "it works card's quick-start hint, topic bodies and no-match line use `text-fg-muted`; "
    "`HelpCard.tsx` holds no `text-muted`.\n> - `CLASS_TOKEN_CHECK`: a unit check scans every "
    "`.ts` and `.tsx` file under `ui/src/renderer/src` and fails on a `text-`, `bg-` or `border-` "
    "colour word whose `--color-` token `styles.css` does not define (D-1666). Tailwind's "
    "built-in `white` and `black` are skipped with `transparent`, `current` and `inherit` "
    "(D-1680).\n> - `ERROR_LIGHT`: the light `--color-error` is `#b91c1c`, 5.99:1 on "
    "`--color-bg`, 6.47:1 on `--color-surface-0` and 5.49:1 on `--color-emphasis`; the dark "
    "`#ff5555` is unchanged (D-1663).\n> - `BOOT_USER_WINS`: `useSyncDocumentTheme` keeps the "
    "theme the document had when the boot began and listens for the user's theme change; a "
    "late stored answer applies only when the user has not changed the theme and the document "
    "still shows the boot theme.\n> - The unit tests AC-180.1 to AC-180.5 pass, and "
    "`HELPCARD-TEXT-MUTED-NO-TOKEN` and `LIGHT-ERROR-TEXT-BELOW-AA` are resolved. The Electron "
    "E2E spec for the boot answer (AC-180.6) failed by an expect before `BOOT_USER_WINS` and "
    "passes after it, on the E2E host DELL-7020 (D-1684; task.md rows 4 and 7); "
    "`BOOT-THEME-LATE-ANSWER-OVERRIDES` is resolved (D-1686).\n> - Plan "
    "decisions D-1663 and D-1666, execution decisions D-1680 and D-1684 to D-1686.\n> - "
    f"{PLAN_REF}\n"
)

NOTE_10 = (
    "\n> **Delivered (Session 108).**\n> - `TOOLBAR_START` and "
    "`TOOLBAR_LINE`: on the Downloader and Convert pages the shared toolbar has a line of its "
    "own, `queue-toolbar-line`, first in the queue header and before the selection checkbox "
    "and the chips; its root is `relative inline-flex self-start`, with no `ml-auto`, and the "
    "header's `actions` is empty (D-1660). The Transcript page and `TranscriptToolbar` are "
    "unchanged.\n> - `STRIP_TOKENS` and `STRIP_RULE`: `--color-queue-strip` and "
    "`--color-queue-strip-edge` in both theme blocks, used only by the one "
    "`.queue-toolbar-strip` rule after `.emphasis-frame` (D-1662). The values are candidate A, "
    "the emphasis band: dark `#323d4a` with edge `#5e93a3`, light `#e8edf2` with edge "
    '`#427c90` (D-1661; Mat, 2026-11-28: "execute session 108", a go without a named '
    "candidate).\n> - Changed with their reasons: AC-52.6 in `download-queue.test.ts` and "
    "`convert-queue.test.ts` now expects the toolbar above the selection header (D-1667), and "
    "the slot fixture's `header` has the toolbar first inside the line, without `ml-auto` "
    "(D-1668).\n> - The unit tests AC-178.1 to AC-178.5 pass. The Electron E2E specs AC-178.8 "
    "and AC-178.10 failed by an expect before the move and pass after it, and the guard "
    "AC-178.9 passed in both runs, on the E2E host DELL-7020 (D-1684; task.md rows 4 and 11). "
    "`QUEUE-TOOLBAR-RIGHT-ALIGNED` is resolved and MEU-178 is `ready_for_review` (D-1687).\n"
    "> - Plan decisions D-1660 to D-1662, D-1667 and D-1668, execution decisions D-1684, "
    "D-1685 and D-1687.\n> - "
    f"{PLAN_REF}\n"
)

EDITS: dict[str, list[tuple[str, str]]] = {
    H11: [
        (
            "with their changed expectations. " + SCRIPTS + "\n\n## Supersession\n",
            "with their changed expectations. " + SCRIPTS + "\n" + NOTE_11 + "\n## Supersession\n",
        ),
    ],
    H06: [
        (
            "a theme toggle holds after the answer arrives. "
            + SCRIPTS
            + "\n\n## Validation Commands\n",
            "a theme toggle holds after the answer arrives. "
            + SCRIPTS
            + "\n"
            + NOTE_06
            + "\n## Validation Commands\n",
        ),
    ],
    H10: [
        (
            "the strip's computed background comes from the token. " + SCRIPTS + "\n",
            "the strip's computed background comes from the token. " + SCRIPTS + "\n" + NOTE_10,
        ),
    ],
    GROUPING: [
        (
            "| P3 | proposed | `docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/` |",
            "| P3 | executed (Session 108) | "
            "`docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/` |",
        ),
    ],
}

PARTS: dict[str, tuple[str, ...]] = {
    "177-180": (H11, H06),
    "178": (H10, GROUPING),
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


def run(
    paths: tuple[str, ...], root: pathlib.Path = ROOT, receipts: pathlib.Path = RECEIPTS
) -> int:
    plans: dict[str, bytes] = {}
    problems: list[str] = []
    for path in paths:
        pairs = EDITS[path]
        raw = (root / path).read_bytes()
        before = receipts / "canon-before" / path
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
        before = receipts / "canon-before" / path
        before.parent.mkdir(parents=True, exist_ok=True)
        if not before.is_file():
            before.write_bytes((root / path).read_bytes())
        (root / path).write_bytes(out)
        print(f"canon-edit {path}: {len(EDITS[path])} edit(s) written")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "--part" or argv[1] not in PARTS:
        print(f"usage: canon-edit.py --part {{{'|'.join(PARTS)}}}")
        return 2
    return run(PARTS[argv[1]])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
