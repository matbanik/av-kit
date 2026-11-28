"""Session 105 side findings (task row 8; D-1508).

Adds the plan's two side findings and D-1516's candidate to the register through
``tools/issue_triage.py add``, each only when no issue already has its id and no open issue
already holds the finding (its marker strings all appear in the issue's text). Exits 0 when each
finding is added or already held, and 1 when an add fails. A rerun adds nothing.
"""

from __future__ import annotations

import pathlib
import subprocess
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REGISTER = ROOT / ".agent/context/known-issues.yaml"
OPEN = {"open", "candidate", "in_progress", "workaround", "mitigated"}

FINDINGS: list[dict[str, object]] = [
    {
        "id": "HELPCARD-TEXT-MUTED-NO-TOKEN",
        "title": "The How it works card uses a text-muted class that no theme token generates",
        "severity": "low",
        "markers": ("HelpCard", "text-muted"),
        "root_cause": (
            "ui/src/renderer/src/components/help/HelpCard.tsx:192, :222 and :226 set the class "
            "`text-muted` (the quick-start hint, each topic's body and the no-match line), but "
            "styles.css defines `--color-fg-muted`, not `--color-muted`, so Tailwind generates "
            "no rule and the three lines take the card's normal text colour. Found by Session "
            "105's plan read (D-1508)."
        ),
        "blast_radius": (
            "The How it works card on all six pages: three lines meant to be muted show in the "
            "normal text colour. No functional effect."
        ),
    },
    {
        "id": "LIGHT-ERROR-TEXT-BELOW-AA",
        "title": "Light theme error text on the page colour measures 4.47:1, below 4.5:1",
        "severity": "low",
        "markers": ("text-error", "4.47"),
        "root_cause": (
            "ui/src/renderer/src/styles.css light block: `--color-error` #dc2626 on the page "
            "colour `--color-bg` #f5f6fa measures 4.47:1, below the 4.5:1 floor for normal text "
            "(06-gui.md §Light accent contrast); on surface-0 #ffffff it is 4.83:1, and the dark "
            "theme's #ff5555 on #282a36 is 4.53:1. Measured by Session 105's plan "
            "(C:/Temp/av-kit/2026-11-26-plans/s105/plan-contrast.txt; D-1508)."
        ),
        "blast_radius": (
            "Every page that shows `text-error` on the page background in the light theme: error "
            "lines read slightly below the AA contrast floor. No functional effect."
        ),
    },
    {
        "id": "BOOT-THEME-LATE-ANSWER-OVERRIDES",
        "title": "A late boot theme answer can override a theme already on screen",
        "severity": "low",
        "status": "candidate",
        "markers": ("useSyncDocumentTheme", "FETCH_FAILED"),
        "root_cause": (
            "ui/src/renderer/src/lib/theme.ts useSyncDocumentTheme (:147-153): on a retryable "
            "503 FETCH_FAILED it sets `settled`, so the route renders, and keeps retrying; a later "
            "success applies the stored theme with applyDocumentTheme, over whatever theme is on "
            "screen by then. Session 105's row 7 E2E run r20261128T142224Z-53eb5b6 hit it: a "
            "test's light toggle was undone mid-test (D-1515, D-1516). A candidate for Mat, not "
            "fixed in Session 105 (D-1516 option B)."
        ),
        "blast_radius": (
            "A user who changes the theme in Settings while the first start-up load is still "
            "retrying can see it switch back once that load answers. The stored setting is not "
            "changed; the next start shows the stored theme. Needs a slow backend start."
        ),
    },
]


def _text(issue: dict) -> str:
    return yaml.safe_dump(issue, allow_unicode=True, sort_keys=False)


def main() -> int:
    data = yaml.safe_load(REGISTER.read_text(encoding="utf-8"))
    issues = data["issues"]
    code = 0
    for f in FINDINGS:
        fid = str(f["id"])
        markers = tuple(f["markers"])  # type: ignore[arg-type]
        if any(i.get("id") == fid for i in issues):
            print(f"side-findings {fid}: already registered")
            continue
        held = [
            i.get("id")
            for i in issues
            if i.get("status") in OPEN and all(m in _text(i) for m in markers)
        ]
        if held:
            print(f"side-findings {fid}: held by open issue(s) {', '.join(map(str, held))}")
            continue
        cmd = [
            sys.executable,
            "tools/issue_triage.py",
            "add",
            "--id",
            fid,
            "--title",
            str(f["title"]),
            "--severity",
            str(f["severity"]),
            "--component",
            "ui",
            "--add-status",
            str(f.get("status", "open")),
            "--discovered",
            "2026-11-28",
            "--root-cause",
            str(f["root_cause"]),
            "--blast-radius",
            str(f["blast_radius"]),
        ]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        print(r.stdout.strip())
        if r.stderr.strip():
            print(r.stderr.strip())
        if r.returncode != 0:
            print(f"side-findings {fid}: add failed (exit {r.returncode})")
            code = 1
            continue
        issues = yaml.safe_load(REGISTER.read_text(encoding="utf-8"))["issues"]
        if not any(i.get("id") == fid for i in issues):
            print(f"side-findings {fid}: add returned 0 but the register lacks it")
            code = 1
            continue
        print(f"side-findings {fid}: added")
    return code


if __name__ == "__main__":
    sys.exit(main())
