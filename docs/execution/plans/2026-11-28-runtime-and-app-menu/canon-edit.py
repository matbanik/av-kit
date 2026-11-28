"""Session 107 canon edits (task row 10; implementation-plan.md §BUILD_PLAN.md Audit). A copy
of Session 106's (2026-11-26-app-auto-update/canon-edit.py), itself from Session 103's, 104's and
102's, with this plan's SLUG and grouping row. ``EDITS`` is empty until row 10 writes it from the
row's results (the Delivered notes carry row 3's, 6's and 9's outcomes), and the script refuses
to run while it is empty.

``EDITS`` maps a repository path to its (old text, new text) pairs. Each old text must occur
exactly once; ``\\n`` in a text becomes the file's own line ending. The script copies each file's
bytes before the edit to ``R/canon-before/<path>`` (and refuses a rerun whose before-copy differs
from the file it would edit, unless the file already holds the edits), then writes the files.
``--grouping`` instead sets the status cell of the grouping file's ``| 107 |`` row to
``| executed (Session 107) |`` (LF file). The cell it replaces is ``proposed`` (the text the
grouping holds on 2026-11-28), ``planning``, ``planned`` or ``plan approved``.

``row-check.py canon`` checks the result against the before-copies.
"""

from __future__ import annotations

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = "2026-11-28-runtime-and-app-menu"
RECEIPTS = pathlib.Path("C:/Temp/av-kit") / SLUG
GROUPING = ".agent/context/grouping/2026-11-28-dev-runtime-and-ui-polish-session-grouping.md"

#: Written at row 10 from implementation-plan.md §BUILD_PLAN.md Audit and task row 10: the
#: Delivered notes in 02-infrastructure.md (two homes) and 07-distribution.md (one home), and the
#: 06-gui.md §Settings Dependencies row. Empty until then; main() refuses while it is empty.
EDITS: dict[str, list[tuple[str, str]]] = {
    "docs/build-plan/02-infrastructure.md": [
        (
            "| Tests | Unit: not frozen with the repo file present returns it, with it absent "
            "returns nothing, and frozen is unchanged; the lookup order tests pass. A script "
            "starts the dev backend and records `GET /health/dependencies` naming the runtime, and "
            "one real extraction with no cookies; a run that the network or YouTube blocks ends "
            "`INCOMPLETE VERIFICATION`. Browser cookie mode with a real profile is Mat's to try; "
            'no agent reads a cookie or a profile. | Local Canon; D-464 A; Mat, 2026-11-16 ("This '
            'should be done with framework and scripts!") |\n\n<a '
            'id="js-runtime-download-link-residual"></a>\n',
            "| Tests | Unit: not frozen with the repo file present returns it, with it absent "
            "returns nothing, and frozen is unchanged; the lookup order tests pass. A script "
            "starts the dev backend and records `GET /health/dependencies` naming the runtime, and "
            "one real extraction with no cookies; a run that the network or YouTube blocks ends "
            "`INCOMPLETE VERIFICATION`. Browser cookie mode with a real profile is Mat's to try; "
            'no agent reads a cookie or a profile. | Local Canon; D-464 A; Mat, 2026-11-16 ("This '
            'should be done with framework and scripts!") |\n\n> **Delivered (Session 107).**\n> - '
            "`DEV_DENO_FALLBACK` and `RUNTIME_ORDER_UNCHANGED`: when the backend is not frozen, "
            "`bundled_deno()` returns `<repo>/packaging/deno-win64/deno.exe` if that file exists, "
            "with the repo found from the package file (`_REPO_ROOT`), never from the working "
            'directory. The repo copy reports `source: "bundled"` (D-1620), so the API model, the '
            "OpenAPI document and the UI schema are unchanged.\n> - `DEV_RUNTIME_GUIDANCE`: the "
            'missing runtime row adds "In a source checkout, run tools/fetch_deno_windows.ps1.", '
            "and README §Build from source lists `pwsh tools/fetch_deno_windows.ps1` after `uv "
            "sync --all-packages` (D-1621).\n> - `NO_NEW_FAILURE_TEXT`: a failed extraction keeps "
            "today's error text (D-1622).\n> - A dev backend started from the clone reported "
            "`source=bundled` with `packaging\\deno-win64\\deno.exe`, and one extraction with no "
            "cookies completed. Browser cookie mode with a real profile is Mat's check.\n> - "
            "AC-175.1 to AC-175.7; plan decisions D-1620 to D-1622, and the execution decisions in "
            "the MEU-175 handoff.\n> - Plan "
            "`docs/execution/plans/2026-11-28-runtime-and-app-menu/`.\n\n<a "
            'id="js-runtime-download-link-residual"></a>\n',
        ),
        (
            "| Tests | Unit: the link and the button show only when the runtime is missing, and "
            "Copy link sends the URL to the clipboard. Electron E2E on the real app with no "
            "runtime found (through the API seam): the row shows the URL and Copy link copies it. "
            '| Local Canon; Mat, 2026-11-16 ("This should be done with framework and scripts!") |\n'
            "\n---\n\n## Validation commands\n",
            "| Tests | Unit: the link and the button show only when the runtime is missing, and "
            "Copy link sends the URL to the clipboard. Electron E2E on the real app with no "
            "runtime found (through the API seam): the row shows the URL and Copy link copies it. "
            '| Local Canon; Mat, 2026-11-16 ("This should be done with framework and scripts!") |\n'
            "\n> **Delivered (Session 107); its Electron E2E has not run.**\n> - "
            "`COPY_LINK_GUIDANCE`: one piece, `features/settings/CopyLinkGuidance.tsx`, renders "
            "the guidance text, the URL as selectable text and Copy link. The eSpeak NG row "
            "renders through it with its text, URL and test ids unchanged (D-1623).\n> - "
            "`DENO_LINK_WHEN_MISSING`: when no runtime is found, the runtime row shows "
            "`https://github.com/denoland/deno/releases` with Copy link "
            "(`deps-js-runtime-guidance`, `deps-js-runtime-copy-link-btn`). The app opens no URL "
            "(D-96).\n> - The unit tests AC-176.1 to AC-176.3 pass. The Electron E2E specs "
            "(AC-176.4, AC-176.5) are written and have not run, because the E2E host refused its "
            "Node version precondition (task.md B-6 and B-9). "
            "`SETTINGS-JS-RUNTIME-NO-DOWNLOAD-LINK` stays open, and MEU-176 stays `pending` until "
            "they pass. A `gui-actions-index.md` row for the Deno Copy link is a residual "
            "(D-1627).\n> - Plan decisions D-1623 and D-1627, and the execution decisions in the "
            "MEU-176 handoff.\n> - Plan `docs/execution/plans/2026-11-28-runtime-and-app-menu/`.\n"
            "\n---\n\n## Validation commands\n",
        ),
    ],
    "docs/build-plan/06-gui.md": [
        (
            "| Check Dependencies; Get per missing TTS asset; Copy link (eSpeak NG releases URL) |",
            "| Check Dependencies; Get per missing TTS asset; Copy link (eSpeak NG releases URL) "
            "and, when no JavaScript runtime is found, Copy link (Deno releases URL) |",
        ),
    ],
    "docs/build-plan/07-distribution.md": [
        (
            "| Tests | Unit: the menu template holds the four roles and the two Help items, and "
            "the check item's state follows the controller. Electron E2E on the real app: the "
            "application menu has the items, and clicking Check for updates opens the Updates card "
            "with the dev run's disabled state. | Local Canon; Mat, 2026-11-16 (\"This should be "
            'done with framework and scripts!") |\n\n---\n\n## Platforms\n',
            "| Tests | Unit: the menu template holds the four roles and the two Help items, and "
            "the check item's state follows the controller. Electron E2E on the real app: the "
            "application menu has the items, and clicking Check for updates opens the Updates card "
            "with the dev run's disabled state. | Local Canon; Mat, 2026-11-16 (\"This should be "
            'done with framework and scripts!") |\n\n> **Delivered (Session 107); its Electron E2E '
            "has not run.**\n> - `APP_MENU_TEMPLATE` and `TRAY_UNCHANGED`: "
            "`ui/src/main/app-menu.ts` sets the application menu once, after the main window "
            "exists: File, Edit, View and Window by role, then Help with About av-kit and Check "
            "for updates, neither with an accelerator. The capture tray menu keeps its bytes.\n> - "
            "`MENU_CHECK`: Check for updates brings the main window forward, opens Settings at the "
            "Updates card and calls the controller's `check()`, the call `update-check` makes. A "
            "`disabled` or busy controller keeps its state (D-1625).\n> - `MENU_ABOUT`: About "
            "av-kit shows a message box with `av-kit` and `Version <version>` (D-1624).\n> - "
            "`MENU_PUSH_CHANNEL` and `OPEN_UPDATES`: the push `menu-open-updates` reaches the "
            "renderer through `onMenuOpenUpdates`. Settings reveals the Updates card, or, when the "
            "push came from another page, takes the request once on mount (D-1626).\n> - The unit "
            "tests AC-179.1 to AC-179.7 pass. The Electron E2E spec (AC-179.8) is written and has "
            "not run, because the E2E host refused its Node version precondition (task.md B-6 and "
            "B-9). `APP-MENU-NO-UPDATE-ENTRY` stays open, and MEU-179 stays `pending` until it "
            "passes.\n> - Plan decisions D-1624 to D-1626, and the execution decisions in the "
            "MEU-179 handoff.\n> - Plan `docs/execution/plans/2026-11-28-runtime-and-app-menu/`.\n"
            "\n---\n\n## Platforms\n",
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
    rows = [i for i, line in enumerate(lines) if line.startswith(b"| 107 |")]
    if len(rows) != 1:
        print(f"refused: {len(rows)} row(s) start '| 107 |'")
        return 1
    row = lines[rows[0]]
    if b"| executed (Session 107) |" in row:
        print("grouping: row 107 already reads executed (Session 107)")
        return 0
    # The grouping holds `proposed` on 2026-11-28; a planner may have moved it on.
    for old in (b"| proposed |", b"| planning |", b"| planned |", b"| plan approved |"):
        if row.count(old) == 1:
            lines[rows[0]] = row.replace(old, b"| executed (Session 107) |")
            p.write_bytes(b"\n".join(lines))
            print("grouping: row 107 now reads executed (Session 107)")
            return 0
    print(f"refused: row 107 has no single planning cell: {row[:120]!r}")
    return 1


def main(argv: list[str]) -> int:
    if argv == ["--grouping"]:
        return grouping()
    if argv:
        print("usage: canon-edit.py [--grouping]")
        return 2
    if not EDITS:
        print("refused: EDITS not written; row 10 fills them")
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


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
