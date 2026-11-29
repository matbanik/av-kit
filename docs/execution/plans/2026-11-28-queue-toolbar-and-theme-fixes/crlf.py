"""RULE-3: write known-issues.yaml and known-issues.md back to the endings git's index
expects. Session 108: a copy of Session 105's, itself of Session 106's (D-1510), itself of
Session 103's, itself from Session 102's
(2026-11-22-tray-show-and-baseline-fixes/crlf.py) through Session 104's (D-1476 dropped
triage-output.yaml); row 18's render writes only known-issues.md."""

import subprocess
from pathlib import Path

CR, LF, CRLF = b"\r", b"\n", b"\r\n"

ROOT = Path("P:/av-kit")
OUT = Path("C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/crlf.txt")
lines = []
for rel in (
    ".agent/context/known-issues.yaml",
    ".agent/context/known-issues.md",
):
    p = ROOT / rel
    raw = p.read_bytes()
    head = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True).stdout
    # Working copies under core.autocrlf=true are CRLF; the tools write LF.
    lf = raw.replace(b"\r\n", b"\n")
    new = lf.replace(b"\n", b"\r\n")
    if new != raw:
        p.write_bytes(new)
    lines.append(
        f"{rel}: was crlf={raw.count(CRLF)} lf={raw.count(LF)}; "
        f"now CRLF only={new.count(LF) == new.count(CRLF)}; "
        f"HEAD blob LF-only={head.count(CRLF) == 0}"
    )
text = "\n".join(lines) + "\n"
OUT.write_text(text, encoding="utf-8")
print(text, end="")
