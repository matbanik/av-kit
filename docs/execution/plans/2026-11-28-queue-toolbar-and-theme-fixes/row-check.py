"""Session 108 row checks (task rows 1 to 12 and H1; implementation-plan.md §Verification Plan).

Written in the shape of Session 105's (2026-11-26-entry-emphasis-and-advanced/row-check.py), whose
helpers (``Ctx``, red-record, red-unchanged, pins-unchanged, help-images, snapshot-paths, scope,
api-skip, canon, the register and status readers and the selftest frame) it keeps. Every
subcommand exits 0 when it finds no problem, 1 when it does, 2 on a usage error:

* ``red-record --row N [--failed K --receipt FILE] PATH ...``: the hashes of a Red row's files
  (``qtt-red-hashes.json``) and their byte copies under ``qtt-red-copies/row<N>/``. With
  ``--failed K`` the Vitest receipt's ``Tests`` summary must name exactly K failed tests.
* ``red-unchanged``: every recorded Red file still has the hash its latest row recorded.
* ``appended-only``: ``downloader-page.behavior.test.ts`` without its one marked MEU-177 block
  (whose start line comes right after Session 105's MEU-172 end marker) equals its row-0 bytes;
  ``test-ids.ts`` is its row-0 bytes, or those bytes followed by exactly the comment and
  ``QUEUE_TOOLBAR_LINE``.
* ``pins-unchanged``: every §Test pins and "Read, never changed" file has its row-0 hash
  (``baseline-pins.json``).
* ``strip``: ``styles.css`` holds the two strip tokens of the candidate in ``strip-choice.txt``
  (``A``, ``B`` or ``C``; ``pending`` and ``D`` are refused) once in each theme block, the one
  ``.queue-toolbar-strip`` rule (``STRIP_RULE``) after ``.emphasis-frame`` and outside any block,
  no other use of the tokens under ``ui/src/renderer/src``, and ``STRIP_FLOORS``: label (fg on the
  strip) and hover (fg on ``--color-neutral`` at 30 % over the strip) at least 4.5, the edge
  against the page at least 3.0, the strip against the page at least 1.05.
* ``error-token``: the dark ``--color-error`` line is its row-0 line (``#ff5555``); the light value
  is ``#b91c1c`` and at least 4.5:1 on the light bg, surface-0 and emphasis.
* ``gap-diff``: ``downloader-advanced-gap.test.ts`` differs from its row-0 copy only in the slot
  lookup, the ``toggle`` box and AC-159.5's two position lines (``GAP_*``); an unedited file fails.
* ``ac52-diff``: ``download-queue.test.ts`` and ``convert-queue.test.ts`` are each their row-0
  bytes with the one AC-52.6 line inverted; an unedited file fails.
* ``fixture``: the slot fixture is ``fixture-edit.py``'s output on its row-0 copy, and the
  ``after_sha256`` of ``R/qtt-fixture-expected.json`` when that record exists.
* ``transcript-unchanged``: the five Transcript files are their row-0 bytes (AC-178.6).
* ``ids-kept``: every row-0 ``data-testid``/``testId`` value in the three components is still
  there, the only new one being ``queue-toolbar-line`` in ``QueueHeaderRow.tsx``; every row-0
  ``test-ids.ts`` constant is kept, the only new one being ``QUEUE_TOOLBAR_LINE``.
* ``fail-only --receipt FILE --failed N --allow ID ...``: the Vitest receipt's last ``Tests`` line
  names N failed tests and its unique ``FAIL file > ... > title`` headers are N, each title
  starting with an allowed id followed by a space.
* ``help-images``: the manifest has the row-0 names and ``stepsHash`` values, each image is at
  most 150 KB, the four Downloader and Convert images differ from their row-0 copies, and every
  other changed image is printed ``help-images other-changed <name> <path>`` (AC-180.9).
* ``snapshot-paths --out FILE``: every path that differs from ``HEAD`` outside ``docs/`` and
  ``.agent/``, one per line in FILE; a path outside §Files Modified is printed ``carried``.
* ``scope``: every changed or new path is in ``baseline-scope.json``, this plan's own, another
  session's plan or artifact, or a row-0 dirty path whose bytes are unchanged (S4).
* ``api-skip``: no path this plan wrote lies under ``packages/`` or ``mcp-server/``.
* ``canon [--part 177-180|178]``: each canon-edit.py edit (its ``EDITS`` ``{path: [(old, new)]}``
  and ``apply``; with ``--part``, the paths of its ``PARTS[part]`` when it has ``PARTS``, else the
  11 and 06 homes for ``177-180`` and the 10 home and the grouping for ``178``) is applied to its
  ``R/canon-before`` bytes.
* ``register [--part 177-180]``: the five issues (or, with ``--part 177-180``, the four of row 8;
  D-1683 held two of them until rows 4 and 7 ran, and D-1686 resolved them) are ``resolved`` in
  ``known-issues.yaml``.
* ``status MEU... STATUS``: each named MEU has that status in ``meu-status.yaml``.
* ``--selftest``: each check's passing case passes and its failing case fails.
"""

from __future__ import annotations

import difflib
import hashlib
import importlib.util
import json
import pathlib
import re
import subprocess
import sys
import tempfile
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = "2026-11-28-queue-toolbar-and-theme-fixes"
PLAN_REL = f"docs/execution/plans/{SLUG}"
RECEIPTS = pathlib.Path("C:/Temp/av-kit") / SLUG
RED_STORE = "qtt-red-hashes.json"
RED_COPIES = "qtt-red-copies"
FIXTURE_RECORD = "qtt-fixture-expected.json"

REGISTER = ".agent/context/known-issues.yaml"
MEU_STATUS = ".agent/context/meu-status.yaml"
ISSUES_PART = (
    "DOWNLOADER-ADD-STATUS-BELOW-ADVANCED",
    "HELPCARD-TEXT-MUTED-NO-TOKEN",
    "LIGHT-ERROR-TEXT-BELOW-AA",
    "BOOT-THEME-LATE-ANSWER-OVERRIDES",
)
ISSUES = (*ISSUES_PART, "QUEUE-TOOLBAR-RIGHT-ALIGNED")
#: D-1683: with the E2E rows 4 and 7 blocked, row 8 resolves only the two issues that unit tests
#: and checks prove in full; DOWNLOADER-ADD-STATUS-BELOW-ADVANCED and
#: BOOT-THEME-LATE-ANSWER-OVERRIDES wait for their Electron ACs. D-1686: rows 4 and 7 ran on
#: DELL-7020, so ``register --part 177-180`` checks ISSUES_PART again; this set stays for the
#: selftest.
ISSUES_ROW8 = ("HELPCARD-TEXT-MUTED-NO-TOKEN", "LIGHT-ERROR-TEXT-BELOW-AA")
MEUS = ("MEU-177", "MEU-178", "MEU-180")
STYLES = "ui/src/renderer/src/styles.css"
RENDERER = "ui/src/renderer/src"
BEHAVIOR = "ui/tests/unit/downloader-page.behavior.test.ts"
TEST_IDS = "ui/tests/e2e/test-ids.ts"
GAP = "ui/tests/e2e/downloader-advanced-gap.test.ts"
QUEUE_SPECS = ("ui/tests/e2e/download-queue.test.ts", "ui/tests/e2e/convert-queue.test.ts")
FIXTURE = "ui/tests/unit/fixtures/queue-slot-baseline.json"
DOWNLOADER = "ui/src/renderer/src/features/downloader/DownloaderPage.tsx"
TOOLBAR = "ui/src/renderer/src/components/queue/QueueToolbar.tsx"
HEADER_ROW = "ui/src/renderer/src/components/queue/QueueHeaderRow.tsx"
TRANSCRIPT_FILES = (
    "ui/src/renderer/src/features/transcript/TranscriptToolbar.tsx",
    "ui/src/renderer/src/features/transcript/TranscriptPage.tsx",
    "ui/tests/unit/transcript-page.test.ts",
    "ui/tests/unit/transcript-page.behavior.test.ts",
    "ui/tests/e2e/transcript-queue.test.ts",
)
HELP_DIR = "ui/src/renderer/src/assets/help"
HELP_NAMES = ("capture", "convert", "downloader", "settings-download", "settings-setup")
HELP_NAMES = (*HELP_NAMES, "transcript", "tts")
HELP_IMAGES = tuple(f"{HELP_DIR}/{n}-{t}.webp" for n in HELP_NAMES for t in ("dark", "light"))
HELP_CHANGED = tuple(
    f"{HELP_DIR}/{n}-{t}.webp" for n in ("downloader", "convert") for t in ("dark", "light")
)
HELP_MAX = 150 * 1024
#: Session 105's block end; Session 108's block starts on the next line.
PREV_END = "// MEU-172 Advanced affordance (Session 105): end"
BLOCK_START = "// MEU-177 add status position (Session 108): start"
BLOCK_END = "// MEU-177 add status position (Session 108): end"
IDS_COMMENT = "// MEU-178 queue toolbar line ID."
IDS_APPENDED = (("QUEUE_TOOLBAR_LINE", "queue-toolbar-line"),)
TOKENS = ("--color-queue-strip", "--color-queue-strip-edge")
STRIP_CHOICES = ("A", "B", "C")
DARK_OPEN = "@theme {"
LIGHT_OPEN = ":root:not(.dark) {"
STRIP_RULE = (
    ".queue-toolbar-strip {",
    "background: var(--color-queue-strip);",
    "border: 1px solid var(--color-queue-strip-edge);",
    "border-radius: var(--radius-md);",
    "padding: 0.25rem;",
    "}",
)
HOVER_ALPHA = 0.30
ERROR_DARK = "#ff5555"
ERROR_LIGHT = "#b91c1c"
ERROR_FLOOR = 4.5
ERROR_SURFACES = ("--color-bg", "--color-surface-0", "--color-emphasis")
#: gap-diff: lines compared without their leading and trailing white space.
GAP_REMOVED = (
    "const status = form?.nextElementSibling ?? null",
    "expect(m.status.top).toBeGreaterThanOrEqual(m.form.bottom)",
)
GAP_ADDED: tuple[tuple[str, Callable[[str], bool]], ...] = (
    (
        "the slot found as the parent of add-status",
        lambda s: s.startswith("const status") and "add-status" in s and "parentElement" in s,
    ),
    ("the toggle type", lambda s: s == "toggle: Box | null"),
    ("the toggle box", lambda s: s == "toggle: box(toggle),"),
    (
        "the status top on the form top",
        lambda s: s == "expect(m.status.top).toBeGreaterThanOrEqual(m.form.top)",
    ),
    (
        "the status bottom above the toggle",
        lambda s: s == "expect(m.status.bottom).toBeLessThanOrEqual(m.toggle.top)",
    ),
)
GAP_GUARD_OLD = "if (m.form && m.status && m.banner && m.queue) {"
GAP_GUARD_FIELDS = {"form", "status", "banner", "queue", "toggle"}
GAP_TOGGLE_NOT_NULL = "expect(m.toggle).not.toBeNull()"
AC52_OLD = "expect(toolbar!.y).toBeGreaterThan(selection!.y)"
AC52_NEW = "expect(toolbar!.y).toBeLessThan(selection!.y)"
TESTID = re.compile(r"""(?:data-testid|testId)=["']([^"']+)["']""")
EXPORT = re.compile(r"""^export const (\w+) = '([^']*)'""", re.M)
IDS_NEW_COMPONENT = {HEADER_ROW: ("queue-toolbar-line",)}
FAIL_HEADER = re.compile(r"^\s*FAIL\s+(?:\|[^|]+\|\s+)?(\S+) > (.+?)\s*$")
API_ROOTS = ("packages/", "mcp-server/")
SECRET_NAMES = {".mcp.json", "mcp-token.txt", ".claude.json", ".env", "settings.local.json"}
HUB = ".agent/fleet/hub"
OTHER_PLAN = re.compile(r"^docs/execution/plans/2026-11-(?:1[6-9]|2\d)-[^/]+/")
OTHER_ARTIFACT = re.compile(
    r"^(?:\.agent/context/handoffs/2026-11-2\d-|docs/proposals/2026-11-2\d-|"
    r"docs/execution/reflections/2026-11-2\d-|\.agent/context/grouping/2026-11-2\d-)"
)
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def _load(name: str, file: str, folder: pathlib.Path = HERE):
    spec = importlib.util.spec_from_file_location(name, folder / file)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


eolc = _load("qtt_eol_check", "eol-check.py")
SCOPE: dict[str, str] = eolc.SCOPE
PINS: dict[str, str] = eolc.PINS
PRODUCT: dict[str, str] = eolc.PRODUCT
GROUPING: str = eolc.GROUPING
#: The paths canon checks with ``--part`` when canon-edit.py has no ``PARTS``.
DEFAULT_PARTS = {
    "177-180": ("docs/build-plan/11-page-layout.md", "docs/build-plan/06-gui.md"),
    "178": ("docs/build-plan/10-queue-card-ui.md", GROUPING),
}
#: §Files Modified: the product, test and canon paths plus the 14 help images.
FILES_MODIFIED = (*PRODUCT, *HELP_IMAGES)


@dataclass
class Ctx:
    root: pathlib.Path = ROOT
    r: pathlib.Path = RECEIPTS
    plan: pathlib.Path = HERE

    @property
    def copies(self) -> pathlib.Path:
        return self.r / "baseline-copies"

    def base(self, name: str) -> bytes:
        return (self.copies / name).read_bytes()

    def now(self, name: str) -> bytes:
        return (self.root / name).read_bytes()


def sha_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def sha(path: pathlib.Path) -> str:
    return sha_bytes(path.read_bytes()) if path.is_file() else "absent"


def rel(path: pathlib.Path, root: pathlib.Path) -> str:
    path = path if path.is_absolute() else root / path
    return path.resolve().relative_to(root.resolve()).as_posix()


# --- red-record, red-unchanged
def _red_data(record: pathlib.Path) -> dict:
    if not record.is_file():
        return {"order": [], "rows": {}}
    return json.loads(record.read_text(encoding="utf-8"))


def _vitest_text(receipt: pathlib.Path) -> str:
    return ANSI.sub("", receipt.read_bytes().decode("utf-8", "replace"))


def failed_count(receipt: pathlib.Path) -> int | None:
    """The failed count of the last Vitest ``Tests`` summary line; 0 when none failed."""
    if not receipt.is_file():
        return None
    found = None
    for line in _vitest_text(receipt).splitlines():
        s = line.strip()
        if re.match(r"^Tests\s+", s):
            m = re.search(r"(\d+) failed", s)
            found = int(m.group(1)) if m else 0
    return found


def red_record(
    ctx: Ctx,
    row: str,
    files: list[str],
    failed: int | None = None,
    receipt: pathlib.Path | None = None,
) -> list[str]:
    root, store = ctx.root, ctx.r
    if failed is not None:
        if receipt is None:
            return ["red-record: --failed needs --receipt"]
        got = failed_count(receipt)
        print(
            f"red-record row {row}: the receipt names {got} failed test(s), the row wants {failed}"
        )
        if got != failed:
            return [f"red-record: {receipt.name} names {got} failed test(s), not {failed}"]
    record = store / RED_STORE
    data = _red_data(record)
    entry: dict[str, str] = {}
    for f in files:
        p = pathlib.Path(f)
        p = p if p.is_absolute() else root / p
        if not p.is_file():
            return [f"red-record: {f} is not a file"]
        entry[rel(p, root)] = sha(p)
    if row in data["rows"] and data["rows"][row] != entry:
        return [f"red-record: row {row} is already recorded with other hashes: {data['rows'][row]}"]
    for name in entry:
        dest = store / RED_COPIES / f"row{row}" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((root / name).read_bytes())
    if row not in data["rows"]:
        data["order"].append(row)
    data["rows"][row] = entry
    store.mkdir(parents=True, exist_ok=True)
    record.write_bytes((json.dumps(data, indent=2) + "\n").encode("utf-8"))
    for name, h in entry.items():
        print(f"red-record row {row}: {name} {h}")
    return []


def red_unchanged(ctx: Ctx) -> list[str]:
    record = ctx.r / RED_STORE
    if not record.is_file():
        return [f"red-unchanged: {record} missing"]
    data = _red_data(record)
    latest: dict[str, tuple[str, str]] = {}
    for row in data["order"]:
        for name, want in data["rows"][row].items():
            latest[name] = (row, want)
    problems: list[str] = []
    for name, (row, want) in sorted(latest.items()):
        got = sha(ctx.root / name)
        print(f"red-unchanged {name} (latest row {row}): {'ok' if got == want else 'CHANGED'}")
        if got != want:
            problems.append(f"red-unchanged: {name} (row {row}) is {got[:16]}, not {want[:16]}")
    if not latest:
        problems.append("red-unchanged: no file recorded")
    return problems


# --- appended-only
def _lines(raw: bytes) -> list[bytes]:
    return raw.splitlines(keepends=True)


def _strip(line: bytes) -> bytes:
    return line.rstrip(b"\r\n")


def strip_block(raw: bytes) -> tuple[bytes, list[str]]:
    """The file without its one marked block, and the problems found placing it."""
    lines = _lines(raw)

    def at(text: str) -> list[int]:
        return [i for i, ln in enumerate(lines) if _strip(ln).strip() == text.encode()]

    starts, ends, prev = at(BLOCK_START), at(BLOCK_END), at(PREV_END)
    if len(starts) != 1 or len(ends) != 1:
        return raw, [f"the block markers appear {len(starts)} and {len(ends)} time(s), not once"]
    s, e = starts[0], ends[0]
    if e < s:
        return raw, ["the end marker comes before the start marker"]
    problems: list[str] = []
    if len(prev) != 1:
        problems.append(f"Session 105's end marker appears {len(prev)} time(s), not once")
    elif s != prev[0] + 1:
        problems.append("the block does not start on the line after Session 105's end marker")
    return b"".join(lines[:s] + lines[e + 1 :]), problems


def ids_suffix(base: bytes) -> bytes:
    eol = b"\r\n"
    lines = [IDS_COMMENT, *(f"export const {n} = '{v}'" for n, v in IDS_APPENDED)]
    tail = b"" if base.endswith(b"\n") else eol
    return tail + b"".join(ln.encode() + eol for ln in lines)


def appended_only(ctx: Ctx) -> list[str]:
    problems: list[str] = []
    rest, probs = strip_block(ctx.now(BEHAVIOR))
    problems += [f"appended-only: {BEHAVIOR}: {p}" for p in probs]
    same = rest == ctx.base(BEHAVIOR)
    print(
        f"appended-only {BEHAVIOR}: without the block {'equals' if same else 'DIFFERS from'} row 0"
    )
    if not same:
        problems.append(f"appended-only: {BEHAVIOR} changed outside the marked block")
    base, now = ctx.base(TEST_IDS), ctx.now(TEST_IDS)
    if now == base:
        print(f"appended-only {TEST_IDS}: row-0 bytes (nothing appended yet)")
    elif now == base + ids_suffix(base):
        print(f"appended-only {TEST_IDS}: row-0 bytes plus the comment and QUEUE_TOOLBAR_LINE")
    else:
        problems.append(f"appended-only: {TEST_IDS} is not its row-0 bytes plus IDS_APPENDED")
    return problems


# --- pins-unchanged, transcript-unchanged
def pins_unchanged(ctx: Ctx) -> list[str]:
    pins = json.loads((ctx.plan / "baseline-pins.json").read_text(encoding="utf-8"))
    problems: list[str] = []
    for path in sorted(PINS):
        want = pins.get(path)
        got = sha(ctx.root / path)
        print(f"pins-unchanged {path}: {'ok' if got == want else 'CHANGED'}")
        if want is None:
            problems.append(f"pins-unchanged: {path} has no row-0 hash")
        elif got != want:
            problems.append(f"pins-unchanged: {path} changed since row 0")
    return problems


def transcript_unchanged(ctx: Ctx) -> list[str]:
    problems: list[str] = []
    for path in TRANSCRIPT_FILES:
        base_p = ctx.copies / path
        if not base_p.is_file():
            problems.append(f"transcript-unchanged: no row-0 copy of {path}")
            continue
        same = (ctx.root / path).is_file() and ctx.now(path) == base_p.read_bytes()
        print(f"transcript-unchanged {path}: {'row-0 bytes' if same else 'CHANGED'}")
        if not same:
            problems.append(f"transcript-unchanged: {path} differs from its row-0 copy")
    return problems


# --- strip, error-token
Rgb = tuple[int, int, int]


def theme_block(css: str, opener: str) -> dict[str, list[str]]:
    start = css.index(opener)
    end = css.index("\n}", start)
    out: dict[str, list[str]] = {}
    for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;]+);", css[start + len(opener) : end]):
        out.setdefault(m.group(1), []).append(m.group(2).strip())
    return out


def theme_lines(css: str, opener: str, token: str) -> list[str]:
    start = css.index(opener)
    end = css.index("\n}", start)
    return [
        ln.strip("\r")
        for ln in css[start:end].split("\n")
        if re.match(rf"\s*{re.escape(token)}\s*:", ln)
    ]


def rgb(value: str) -> Rgb:
    m = re.fullmatch(r"#([0-9a-fA-F]{6})", value)
    if not m:
        raise ValueError(f"not a six-digit hex: {value}")
    n = int(m.group(1), 16)
    return ((n >> 16) & 255, (n >> 8) & 255, n & 255)


def over(top: Rgb, alpha: float, back: Rgb) -> Rgb:
    def half_up(x: float) -> int:
        return int(x + 0.5)

    return tuple(half_up(top[i] * alpha + back[i] * (1 - alpha)) for i in range(3))  # type: ignore[return-value]


def lum(c: Rgb) -> float:
    def ch(v: int) -> float:
        x = v / 255
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    r, g, b = (ch(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a: Rgb, b: Rgb) -> float:
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def strip_rules(css: str) -> list[str]:
    return [m.group(0) for m in re.finditer(r"\.queue-toolbar-strip\s*\{[^}]*\}", css)]


def _rule_body(rule: str) -> list[str]:
    parts = [x.strip() for x in re.split(r"(?<=[{;])", rule) if x.strip()]
    return [
        b
        for part in parts
        for b in ([part[:-1].strip(), "}"] if part.endswith("}") and part != "}" else [part])
    ]


def strip(ctx: Ctx, css: str | None = None, others: dict[str, str] | None = None) -> list[str]:
    spec = json.loads((ctx.plan / "strip.json").read_text(encoding="utf-8"))
    letter = (ctx.plan / "strip-choice.txt").read_text(encoding="utf-8").strip()
    print(f"strip: strip-choice.txt holds {letter!r}")
    if letter not in STRIP_CHOICES or not isinstance(spec.get(letter), dict):
        return [f"strip: strip-choice.txt holds {letter!r}, not one of {', '.join(STRIP_CHOICES)}"]
    cand = spec[letter]
    floors = spec["floors"]
    css = ctx.now(STYLES).decode("utf-8") if css is None else css
    problems: list[str] = []
    for theme, opener in (("dark", DARK_OPEN), ("light", LIGHT_OPEN)):
        if css.count(opener) != 1:
            problems.append(f"strip: {opener!r} appears {css.count(opener)} time(s)")
            continue
        block = theme_block(css, opener)
        bad = False
        for token in TOKENS:
            got = block.get(token, [])
            want = cand[theme][token]
            print(f"strip {theme} {token}: {got} (candidate {letter}: {want})")
            if got != [want]:
                problems.append(f"strip: {theme} {token} is {got}, not once {want}")
                bad = True
        if bad:
            continue
        band = rgb(cand[theme][TOKENS[0]])
        edge = rgb(cand[theme][TOKENS[1]])
        page = rgb(block["--color-bg"][0])
        fg = rgb(block["--color-fg"][0])
        neutral = rgb(block["--color-neutral"][0])
        values = {
            "label": ratio(fg, band),
            "hover": ratio(fg, over(neutral, HOVER_ALPHA, band)),
            "edge": ratio(edge, page),
            "step": ratio(band, page),
        }
        measured = cand[theme].get("measured", {})
        for name, value in values.items():
            ok = value >= floors[name]
            plan = measured.get(name)
            print(
                f"strip {theme} {name}: {value:.3f} (floor {floors[name]}; plan {plan}) "
                f"{'ok' if ok else 'LOW'}"
            )
            if not ok:
                problems.append(f"strip: {theme} {name} is {value:.3f}, below {floors[name]}")
    rules = strip_rules(css)
    if len(rules) != 1:
        problems.append(f"strip: {len(rules)} .queue-toolbar-strip rule(s), not one")
    else:
        body = _rule_body(rules[0])
        if body != list(STRIP_RULE):
            problems.append(f"strip: the .queue-toolbar-strip rule is {body}, not STRIP_RULE")
        frame = css.find(".emphasis-frame {")
        at = css.find(rules[0])
        if frame < 0 or at < frame:
            problems.append("strip: the .queue-toolbar-strip rule is not after .emphasis-frame")
        if css[:at].count("{") != css[:at].count("}"):
            problems.append("strip: the .queue-toolbar-strip rule sits inside a block")
    outside = css
    for opener in (DARK_OPEN, LIGHT_OPEN):
        if outside.count(opener) == 1:
            s = outside.index(opener)
            outside = outside[:s] + outside[outside.index("\n}", s) :]
    for r in rules:
        outside = outside.replace(r, "")
    if any(t in outside for t in TOKENS):
        problems.append(
            "strip: styles.css names a strip token outside the theme blocks and the rule"
        )
    files = others if others is not None else _renderer_texts(ctx)
    for path, text in sorted(files.items()):
        if any(t in text for t in TOKENS):
            problems.append(f"strip: {path} names a strip token")
    return problems


def _renderer_texts(ctx: Ctx) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in (ctx.root / RENDERER).rglob("*"):
        if p.is_file() and p.suffix in (".css", ".ts", ".tsx", ".json", ".html"):
            name = rel(p, ctx.root)
            if name != STYLES:
                out[name] = p.read_bytes().decode("utf-8", "replace")
    return out


def error_token(ctx: Ctx, css: str | None = None, base: str | None = None) -> list[str]:
    css = ctx.now(STYLES).decode("utf-8") if css is None else css
    base = ctx.base(STYLES).decode("utf-8") if base is None else base
    problems: list[str] = []
    dark = theme_block(css, DARK_OPEN).get("--color-error", [])
    dark_line, base_line = (theme_lines(t, DARK_OPEN, "--color-error") for t in (css, base))
    print(f"error-token dark --color-error: {dark}")
    if dark != [ERROR_DARK]:
        problems.append(f"error-token: dark --color-error is {dark}, not once {ERROR_DARK}")
    if dark_line != base_line:
        problems.append(f"error-token: the dark line is {dark_line}, row 0 {base_line}")
    block = theme_block(css, LIGHT_OPEN)
    light = block.get("--color-error", [])
    print(f"error-token light --color-error: {light}")
    if light != [ERROR_LIGHT]:
        return [*problems, f"error-token: light --color-error is {light}, not once {ERROR_LIGHT}"]
    for surface in ERROR_SURFACES:
        value = ratio(rgb(ERROR_LIGHT), rgb(block[surface][0]))
        ok = value >= ERROR_FLOOR
        print(f"error-token light on {surface}: {value:.3f} {'ok' if ok else 'LOW'}")
        if not ok:
            problems.append(f"error-token: light error on {surface} is {value:.3f}")
    return problems


# --- gap-diff, ac52-diff, fixture
def _comment(s: str) -> bool:
    return s == "" or s.startswith(("*", "/**", "*/", "//"))


def _guard(s: str) -> bool:
    m = re.fullmatch(r"if \((.+)\) \{", s)
    if not m:
        return False
    parts = [p.strip() for p in m.group(1).split("&&")]
    fields = {p[2:] for p in parts if p.startswith("m.")}
    return len(fields) == len(parts) and fields == GAP_GUARD_FIELDS


def gap_diff(ctx: Ctx) -> list[str]:
    def norm(raw: bytes) -> list[str]:
        return [ln.strip() for ln in raw.decode("utf-8").splitlines()]

    a, b = norm(ctx.base(GAP)), norm(ctx.now(GAP))
    removed: list[str] = []
    added: list[str] = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            removed += a[i1:i2]
            added += b[j1:j2]
    problems: list[str] = []
    rem = Counter(removed)
    for line in GAP_REMOVED:
        print(f"gap-diff removed {line!r}: {rem[line]}")
        if rem[line] != 1:
            problems.append(f"gap-diff: {line!r} removed {rem[line]} time(s), not once")
        rem[line] = 0
    for line, n in rem.items():
        if n and not (_comment(line) or line == GAP_GUARD_OLD):
            problems.append(f"gap-diff: another line removed: {line!r}")
    used: set[int] = set()
    for name, test in GAP_ADDED:
        hits = [i for i, s in enumerate(added) if test(s)]
        print(f"gap-diff added {name}: {len(hits)}")
        if len(hits) != 1:
            problems.append(f"gap-diff: {name}: {len(hits)} added line(s), not one")
        used.update(hits)
    for i, s in enumerate(added):
        if i in used or _comment(s) or s == GAP_TOGGLE_NOT_NULL:
            continue
        if _guard(s) and GAP_GUARD_OLD in removed:
            continue
        problems.append(f"gap-diff: another line added: {s!r}")
    return problems


def ac52_diff(ctx: Ctx) -> list[str]:
    problems: list[str] = []
    for path in QUEUE_SPECS:
        base, now = ctx.base(path), ctx.now(path)
        n = base.count(AC52_OLD.encode())
        if n != 1:
            problems.append(f"ac52-diff: {path} row 0 holds the AC-52.6 line {n} time(s)")
            continue
        ok = now == base.replace(AC52_OLD.encode(), AC52_NEW.encode())
        print(f"ac52-diff {path}: {'the one line inverted' if ok else 'NOT the planned edit'}")
        if not ok:
            problems.append(f"ac52-diff: {path} is not its row-0 bytes with the one line inverted")
    return problems


def fixture(ctx: Ctx, edit=None) -> list[str]:
    edit = edit or _load("qtt_fixture_edit", "fixture-edit.py", ctx.plan)
    try:
        want = edit.transform(ctx.base(FIXTURE))
    except edit.Refusal as exc:
        return [f"fixture: fixture-edit.py refuses the row-0 copy: {exc}"]
    now = ctx.now(FIXTURE)
    print(f"fixture {FIXTURE}: now {sha_bytes(now)}, planned {sha_bytes(want)}")
    problems: list[str] = []
    if now != want:
        problems.append(f"fixture: {FIXTURE} is not fixture-edit.py's output on its row-0 copy")
    record = ctx.r / FIXTURE_RECORD
    if record.is_file():
        rec = json.loads(record.read_text(encoding="utf-8"))
        print(f"fixture record {record.name}: after_sha256 {rec.get('after_sha256')}")
        if rec.get("after_sha256") != sha_bytes(now):
            problems.append(f"fixture: {record.name} after_sha256 is not the fixture's hash")
    else:
        print(f"fixture record {record.name}: not written yet")
    return problems


# --- ids-kept
def ids_kept(ctx: Ctx) -> list[str]:
    problems: list[str] = []
    for path in (DOWNLOADER, TOOLBAR, HEADER_ROW):
        base = Counter(TESTID.findall(ctx.base(path).decode("utf-8")))
        now = Counter(TESTID.findall(ctx.now(path).decode("utf-8")))
        lost = base - now
        new = now - base
        allowed = Counter(IDS_NEW_COMPONENT.get(path, ()))
        print(f"ids-kept {path}: {sum(base.values())} row-0 id(s), new {sorted(new.elements())}")
        if lost:
            problems.append(f"ids-kept: {path} lost {sorted(lost.elements())}")
        if new - allowed:
            problems.append(f"ids-kept: {path} added {sorted((new - allowed).elements())}")
    base_ids = dict(EXPORT.findall(ctx.base(TEST_IDS).decode("utf-8")))
    now_ids = dict(EXPORT.findall(ctx.now(TEST_IDS).decode("utf-8")))
    lost_c = {k: v for k, v in base_ids.items() if now_ids.get(k) != v}
    new_c = {k: v for k, v in now_ids.items() if k not in base_ids}
    print(f"ids-kept {TEST_IDS}: {len(base_ids)} row-0 constant(s), new {sorted(new_c)}")
    if lost_c:
        problems.append(f"ids-kept: {TEST_IDS} lost or changed {sorted(lost_c)}")
    extra = {k: v for k, v in new_c.items() if (k, v) not in IDS_APPENDED}
    if extra:
        problems.append(f"ids-kept: {TEST_IDS} added {sorted(extra)}")
    return problems


# --- fail-only
def fail_only(receipt: pathlib.Path, failed: int, allow: list[str]) -> list[str]:
    if not receipt.is_file():
        return [f"fail-only: {receipt} missing"]
    got = failed_count(receipt)
    print(f"fail-only: the last Tests line names {got} failed, the row wants {failed}")
    problems: list[str] = []
    if got != failed:
        problems.append(f"fail-only: {receipt.name} names {got} failed test(s), not {failed}")
    headers: list[tuple[str, str]] = []
    for line in _vitest_text(receipt).splitlines():
        if not re.match(r"^\s*FAIL\s", line):
            continue
        m = FAIL_HEADER.match(line)
        if not m:
            problems.append(f"fail-only: a FAIL line with no test: {line.strip()}")
            continue
        key = (m.group(1), m.group(2))
        if key not in headers:
            headers.append(key)
    print(f"fail-only: {len(headers)} unique FAIL header(s)")
    if len(headers) != failed:
        problems.append(f"fail-only: {len(headers)} unique FAIL header(s), not {failed}")
    for file, path in headers:
        title = path.split(" > ")[-1]
        ok = any(title == a or title.startswith(a + " ") for a in allow)
        print(f"fail-only {'allowed' if ok else 'OTHER'}: {file} > {path}")
        if not ok:
            problems.append(f"fail-only: {file} > {title} is not an allowed id")
    return problems


# --- help-images
def help_images(ctx: Ctx) -> list[str]:
    problems: list[str] = []
    manifest = f"{HELP_DIR}/manifest.json"
    before = {e["name"]: e.get("stepsHash") for e in json.loads(ctx.base(manifest))}
    after = {e["name"]: e.get("stepsHash") for e in json.loads(ctx.now(manifest))}
    if sorted(before) != sorted(after) or sorted(after) != sorted(HELP_NAMES):
        problems.append(f"help-images: manifest names {sorted(after)}, row 0 {sorted(before)}")
    for name in sorted(after):
        same = after[name] == before.get(name)
        print(f"help-images {name}: stepsHash {'same as row 0' if same else 'CHANGED'}")
        if not same:
            problems.append(f"help-images: {name} stepsHash changed")
    others: list[str] = []
    for path in HELP_IMAGES:
        p = ctx.root / path
        size = p.stat().st_size if p.is_file() else -1
        changed = p.is_file() and p.read_bytes() != ctx.base(path)
        print(f"help-images {path}: {size} bytes, {'differs from' if changed else 'same as'} row 0")
        if size < 0 or size > HELP_MAX:
            problems.append(f"help-images: {path} is {size} bytes (limit {HELP_MAX})")
        if path in HELP_CHANGED and not changed:
            problems.append(f"help-images: {path} is the row-0 image; it was not retaken")
        if changed and path not in HELP_CHANGED:
            others.append(path)
    for path in others:
        name = pathlib.PurePosixPath(path).stem
        print(f"help-images other-changed {name} {path}")
    print(f"help-images: {len(others)} other changed image(s)")
    return problems


# --- snapshot-paths, scope, api-skip
def _git(root: pathlib.Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=True).stdout


def _changed(root: pathlib.Path) -> list[str]:
    raw = _git(root, "diff", "--no-renames", "--name-only", "-z", "HEAD")
    raw += _git(root, "ls-files", "--others", "--exclude-standard", "-z")
    return sorted({x.decode("utf-8") for x in raw.split(b"\0") if x})


def _secret(path: str) -> bool:
    return path.startswith(HUB) or pathlib.PurePosixPath(path).name in SECRET_NAMES


def snapshot_paths(ctx: Ctx, out: pathlib.Path, changed: list[str] | None = None) -> list[str]:
    changed = _changed(ctx.root) if changed is None else changed
    problems: list[str] = []
    keep: list[str] = []
    for p in changed:
        if p.startswith(".agent/fleet/"):
            problems.append(f"snapshot-paths: {p} is under .agent/fleet/")
            continue
        if p.startswith(("docs/", ".agent/")) or "__pycache__" in p or _secret(p):
            continue
        keep.append(p)
        mark = "scope" if p in FILES_MODIFIED else "carried"
        print(f"snapshot-paths {mark} {p}")
    if not keep:
        problems.append("snapshot-paths: no path differs from HEAD outside docs/ and .agent/")
    if not problems:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes("".join(f"{p}\n" for p in keep).encode("utf-8"))
    carried = sum(1 for p in keep if p not in FILES_MODIFIED)
    print(f"snapshot-paths: {len(keep)} path(s), {carried} carried")
    return problems


def scope_paths(ctx: Ctx, changed: list[str] | None = None) -> list[str]:
    scope = json.loads((ctx.plan / "baseline-scope.json").read_text(encoding="utf-8"))
    dirty_p = ctx.plan / "baseline-dirty-hashes.json"
    dirty = json.loads(dirty_p.read_text(encoding="utf-8")) if dirty_p.is_file() else {}
    changed = _changed(ctx.root) if changed is None else changed
    own = (
        PLAN_REL + "/",
        f".agent/context/handoffs/{SLUG}-",
        f"docs/execution/reflections/{SLUG}-",
    )
    problems: list[str] = []
    kept = notes = 0
    for p in changed:
        if "__pycache__" in p or _secret(p):
            continue
        if p in scope or p.startswith(own):
            kept += 1
            continue
        if p in dirty and sha(ctx.root / p) == dirty[p]:
            notes += 1
            continue
        if OTHER_PLAN.match(p) or OTHER_ARTIFACT.match(p):
            notes += 1
            print(f"scope note: {p} is another session's")
            continue
        problems.append(f"scope: {p} is outside §Files Modified")
    print(f"scope: {len(changed)} changed, {kept} in scope, {notes} note(s)")
    return problems


def api_skip(ctx: Ctx, changed: list[str] | None = None) -> list[str]:
    scope = json.loads((ctx.plan / "baseline-scope.json").read_text(encoding="utf-8"))
    changed = _changed(ctx.root) if changed is None else changed
    written = [p for p in changed if p in scope or p.startswith(PLAN_REL + "/")]
    hits = [p for p in written if p.startswith(API_ROOTS)]
    for p in written:
        print(f"api-skip written {p}")
    print(
        f"api-skip: {len(written)} written path(s), {len(hits)} under {', '.join(API_ROOTS)}; "
        "basis: no file the OpenAPI check, pytest or the mcp-server tests read changes"
    )
    return [f"api-skip: {p} lies under an API root" for p in hits]


# --- canon, register, status
def _issues(raw: bytes, label: str) -> dict[str, dict]:
    data = yaml.safe_load(raw.decode("utf-8"))
    ids = [i.get("id") for i in data["issues"]]
    if len(set(ids)) != len(ids):
        raise ValueError(f"{label}: doubled issue ids")
    return {i["id"]: i for i in data["issues"]}


def _meus(raw: bytes) -> dict[str, dict]:
    out: dict[str, dict] = {}

    def walk(node: object) -> None:
        if isinstance(node, dict):
            if "row_key" in node:
                out[str(node.get("id"))] = node
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(yaml.safe_load(raw.decode("utf-8")))
    return out


def _part_paths(parts: dict | None, part: str) -> tuple[str, ...] | None:
    source = parts if parts else DEFAULT_PARTS
    if part not in source:
        return None
    value = source[part]
    return tuple(value.keys() if isinstance(value, dict) else value)


def canon(
    ctx: Ctx,
    edits: dict | None = None,
    part: str | None = None,
    parts: dict | None = None,
) -> list[str]:
    if edits is None:
        if not (ctx.plan / "canon-edit.py").is_file():
            return ["canon: canon-edit.py not written"]
        ced = _load("qtt_canon_edit", "canon-edit.py", ctx.plan)
        edits, apply = ced.EDITS, ced.apply
        parts = getattr(ced, "PARTS", None)
    else:
        apply = _apply
    if not edits:
        return ["canon: EDITS not written"]
    if part is not None:
        paths = _part_paths(parts, part)
        if paths is None:
            return [f"canon: no part {part!r}"]
        edits = {k: v for k, v in edits.items() if k in paths}
        print(f"canon --part {part}: {sorted(edits)}")
        if not edits:
            return [f"canon: no edit for part {part!r}"]
    problems: list[str] = []
    for path, pairs in edits.items():
        before_p = ctx.r / "canon-before" / path
        if not before_p.is_file():
            problems.append(f"canon: no canon-before copy of {path}")
            continue
        before = before_p.read_bytes()
        want, probs = apply(before, pairs, path)
        problems += [f"canon: {x}" for x in probs]
        if ctx.now(path) != want:
            problems.append(f"canon: {path} is not its before bytes with the edits")
        print(f"canon {path}: {len(pairs)} edit(s)")
    return problems


def _apply(raw: bytes, pairs: list[tuple[str, str]], path: str) -> tuple[bytes, list[str]]:
    """The selftest's stand-in for canon-edit.py's apply: each old text exactly once."""
    problems: list[str] = []
    for old, new in pairs:
        n = raw.count(old.encode())
        if n != 1:
            problems.append(f"{path}: {old!r} found {n} time(s)")
            continue
        raw = raw.replace(old.encode(), new.encode())
    return raw, problems


def register(ctx: Ctx, issues_wanted: tuple[str, ...] = ISSUES) -> list[str]:
    issues = _issues(ctx.now(REGISTER), REGISTER)
    problems: list[str] = []
    for issue in issues_wanted:
        got = issues.get(issue, {}).get("status")
        print(f"register {issue}: {got}")
        if got != "resolved":
            problems.append(f"register: {issue} is {got}, not resolved")
    return problems


def status(ctx: Ctx, meus: list[str], want: str) -> list[str]:
    found = _meus(ctx.now(MEU_STATUS))
    problems: list[str] = []
    for m in meus:
        got = found.get(m, {}).get("status")
        print(f"status {m}: {got}")
        if got != want:
            problems.append(f"status: {m} is {got}, not {want}")
    return problems


# --- selftest
def _put(base: pathlib.Path, files: dict[str, bytes | str]) -> None:
    for name, data in files.items():
        p = base / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)


def _ctx(tmp: pathlib.Path, tag: str) -> Ctx:
    ctx = Ctx(tmp / tag / "root", tmp / tag / "r", tmp / tag / "plan")
    for p in (ctx.root, ctx.r, ctx.copies, ctx.plan):
        p.mkdir(parents=True, exist_ok=True)
    return ctx


REGISTER_FIX = (
    "issues:\n"
    + "".join(f"- id: {i}\n  status: {{s{n}}}\n" for n, i in enumerate(ISSUES))
    + "- id: X\n  status: open\n"
)
MEU_FIX = "phases:\n  p1:\n" + "".join(
    f"  - id: {m}\n    row_key: k{n}\n    status: {{s{n}}}\n" for n, m in enumerate(MEUS)
)
BEHAVIOR_BASE = (
    "import x\r\n"
    "describe('MEU-46 DownloaderPage queue surface', () => {\n"
    "  it('a', () => {})\r\n"
    f"  {PREV_END}\n"
    "})\n"
    "describe('other', () => {})\n"
)
BLOCK = f"  {BLOCK_START}\n  it('AC-177.1 x', () => {{}})\n  {BLOCK_END}\n"


def _theme(values: dict[str, str]) -> str:
    return "".join(f"  {k}: {v};\r\n" for k, v in values.items())


DARK_BASE = {
    "--color-bg": "#282a36",
    "--color-fg": "#f8f8f2",
    "--color-emphasis": "#323d4a",
    "--color-error": "#ff5555",
    "--color-neutral": "#6272a4",
    "--color-surface-0": "#282a36",
}
LIGHT_BASE = {
    "--color-bg": "#f5f6fa",
    "--color-fg": "#1e293b",
    "--color-emphasis": "#e8edf2",
    "--color-error": "#dc2626",
    "--color-error-hover": "#b91c1c",
    "--color-neutral": "#94a3b8",
    "--color-surface-0": "#ffffff",
}
DARK_A = {TOKENS[0]: "#323d4a", TOKENS[1]: "#5e93a3"}
LIGHT_A = {TOKENS[0]: "#e8edf2", TOKENS[1]: "#427c90"}
FRAME = ".emphasis-frame {\r\n  padding: 0.75rem;\r\n}\r\n"
RULE = (
    ".queue-toolbar-strip {\r\n  background: var(--color-queue-strip);\r\n"
    "  border: 1px solid var(--color-queue-strip-edge);\r\n"
    "  border-radius: var(--radius-md);\r\n  padding: 0.25rem;\r\n}\r\n"
)


def _styles(
    dark: dict[str, str] | None = None,
    light: dict[str, str] | None = None,
    rule: str = RULE,
    before_frame: str = "",
) -> str:
    dark = {**DARK_BASE, **DARK_A} if dark is None else dark
    light = {**LIGHT_BASE, **LIGHT_A} if light is None else light
    return (
        f"@theme {{\r\n{_theme(dark)}}}\r\n"
        f":root:not(.dark) {{\r\n{_theme(light)}}}\r\n"
        f"@layer base {{\r\n  body {{ margin: 0; }}\r\n}}\r\n"
        f"{before_frame}{FRAME}{rule}"
    )


GAP_BASE = (
    "/**\n * the status wrapper (the form's next sibling)\n */\n"
    "type Measure = {\n  form: Box | null\n  status: Box | null\n  banner: Box | null\n"
    "  queue: Box | null\n}\n"
    "async function measure(page) {\n"
    "    const toggle = document.querySelector('[data-testid=\"add-advanced-toggle\"]')\n"
    "    const status = form?.nextElementSibling ?? null\n"
    "    return {\n      form: box(form),\n      status: box(status),\n    }\n}\n"
    "test('AC-159.5 guard', async () => {\n"
    "  if (m.form && m.status && m.banner && m.queue) {\n"
    "    expect(m.status.top).toBeGreaterThanOrEqual(m.form.bottom)\n"
    "    expect(m.banner.top).toBeGreaterThanOrEqual(m.status.top)\n"
    "  }\n})\n"
)
GAP_GOOD = (
    GAP_BASE.replace("(the form's next sibling)", "(the parent of add-status)")
    .replace("  queue: Box | null\n", "  queue: Box | null\n  toggle: Box | null\n")
    .replace(
        "const status = form?.nextElementSibling ?? null",
        "const status = document.querySelector('[data-testid=\"add-status\"]')?.parentElement"
        " ?? null",
    )
    .replace(
        "      status: box(status),\n", "      status: box(status),\n      toggle: box(toggle),\n"
    )
    .replace(
        "  if (m.form && m.status && m.banner && m.queue) {\n",
        "  expect(m.toggle).not.toBeNull()\n"
        "  if (m.form && m.status && m.banner && m.queue && m.toggle) {\n",
    )
    .replace(
        "    expect(m.status.top).toBeGreaterThanOrEqual(m.form.bottom)\n",
        "    expect(m.status.top).toBeGreaterThanOrEqual(m.form.top)\n"
        "    expect(m.status.bottom).toBeLessThanOrEqual(m.toggle.top)\n",
    )
)
AC52_BASE = f"test('AC-52.6 x', async () => {{\n  {AC52_OLD}\n  expect(a).toBe(1)\n}})\n"
IDS_COMPONENT = {
    DOWNLOADER: '<p data-testid="add-status" />\n<p data-testid="add-status" hidden />\n'
    '<X testId="add-advanced-toggle" />\n',
    TOOLBAR: '<div data-testid="queue-toolbar">\n',
    HEADER_ROW: '<div data-testid="queue-header-row">\n',
}
IDS_BASE = b"export const A = 'a'\r\n"
VITEST_FAIL = (
    "\x1b[31m FAIL \x1b[39m tests/unit/a.test.ts > D > AC-178.1 one\n"
    " FAIL  tests/unit/a.test.ts > D > AC-178.10 ten\n"
    " FAIL  tests/unit/b.test.tsx > E > AC-55.2 header\n"
    "\n\x1b[2m      Tests \x1b[22m {summary}\n"
    " FAIL  tests/unit/a.test.ts > D > AC-178.1 one\n"
)


def selftest() -> int:
    cases: list[tuple[str, Callable[[pathlib.Path], list[str]], bool]] = []

    def red_ok(tmp: pathlib.Path) -> list[str]:
        ctx = _ctx(tmp, "red-ok")
        _put(ctx.root, {"t/a.test.ts": "a\n"})
        return red_record(ctx, "1", ["t/a.test.ts"]) + red_unchanged(ctx)

    def red_changed(tmp: pathlib.Path) -> list[str]:
        ctx = _ctx(tmp, "red-changed")
        _put(ctx.root, {"t/a.test.ts": "a\n"})
        red_record(ctx, "1", ["t/a.test.ts"])
        _put(ctx.root, {"t/a.test.ts": "b\n"})
        return red_unchanged(ctx)

    def red_rerecord(tmp: pathlib.Path) -> list[str]:
        ctx = _ctx(tmp, "red-rerecord")
        _put(ctx.root, {"t/a.test.ts": "a\n"})
        red_record(ctx, "1", ["t/a.test.ts"])
        _put(ctx.root, {"t/a.test.ts": "b\n"})
        return red_record(ctx, "1", ["t/a.test.ts"])

    def red_none(tmp: pathlib.Path) -> list[str]:
        return red_unchanged(_ctx(tmp, "red-none"))

    def red_failed(summary: str, want: int, tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(ctx.root, {"t/a.test.ts": "a\n"})
            _put(ctx.r, {"rec.txt": f"x\n\x1b[2m Tests \x1b[22m {summary}\n"})
            return red_record(ctx, "1", ["t/a.test.ts"], want, ctx.r / "rec.txt")

        return run

    def appended(
        behavior: str, ids_now: bytes | None, tag: str
    ) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(ctx.copies, {BEHAVIOR: BEHAVIOR_BASE, TEST_IDS: IDS_BASE})
            _put(ctx.root, {BEHAVIOR: behavior, TEST_IDS: IDS_BASE if ids_now is None else ids_now})
            return appended_only(ctx)

        return run

    prev_line = f"  {PREV_END}\n"
    with_block = BEHAVIOR_BASE.replace(prev_line, prev_line + BLOCK)
    late_block = BEHAVIOR_BASE.replace("describe('other'", BLOCK + "describe('other'")
    early_block = BEHAVIOR_BASE.replace("  it('a'", BLOCK + "  it('a'")
    edited = with_block.replace("it('a'", "it('b'")
    ids_ok = IDS_BASE + ids_suffix(IDS_BASE)

    def pins(change: bool, tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            hashes = {}
            for p in PINS:
                _put(ctx.root, {p: "x\n"})
                hashes[p] = sha(ctx.root / p)
            _put(ctx.plan, {"baseline-pins.json": json.dumps(hashes)})
            if change:
                _put(ctx.root, {next(iter(PINS)): "y\n"})
            return pins_unchanged(ctx)

        return run

    def transcript(change: str, tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            for p in TRANSCRIPT_FILES:
                _put(ctx.copies, {p: "x\r\n"})
                _put(ctx.root, {p: "x\r\n"})
            if change:
                _put(ctx.root, {change: "x\n"})
            return transcript_unchanged(ctx)

        return run

    def strip_case(
        css: str, letter: str, others: dict[str, str], tag: str
    ) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(
                ctx.plan,
                {
                    "strip.json": (HERE / "strip.json").read_bytes(),
                    "strip-choice.txt": letter + "\n",
                },
            )
            return strip(ctx, css, others)

        return run

    def err(css: str, tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            return error_token(_ctx(tmp, tag), css, _styles())

        return run

    def file_pair(
        fn: Callable[[Ctx], list[str]], files: dict[str, tuple[str, str]], tag: str
    ) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            for path, (base, now) in files.items():
                _put(ctx.copies, {path: base})
                _put(ctx.root, {path: now})
            return fn(ctx)

        return run

    def ac52(now: tuple[str, str], tag: str) -> Callable[[pathlib.Path], list[str]]:
        files = {p: (AC52_BASE, n) for p, n in zip(QUEUE_SPECS, now, strict=True)}
        return file_pair(ac52_diff, files, tag)

    def fixture_case(mode: str, tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            edit = _load("qtt_fixture_edit", "fixture-edit.py")
            base = edit.source_bytes()
            after = edit.transform(base)
            _put(ctx.copies, {FIXTURE: base})
            now = {"ok": after, "base": base, "other": after.replace(b"Clear", b"Clean", 1)}[
                mode.split("-")[0]
            ]
            _put(ctx.root, {FIXTURE: now})
            if mode.endswith("record"):
                rec = edit.record(base, after)
                if mode == "ok-badrecord":
                    rec["after_sha256"] = "0" * 64
                _put(ctx.r, {FIXTURE_RECORD: json.dumps(rec)})
            return fixture(ctx, edit)

        return run

    def ids_case(mutate: str, tag: str) -> Callable[[pathlib.Path], list[str]]:
        files = {p: (t, t) for p, t in IDS_COMPONENT.items()}
        ids_now = IDS_BASE.decode() + ids_suffix(IDS_BASE).decode()
        files[TEST_IDS] = (IDS_BASE.decode(), ids_now)
        line = '<div data-testid="queue-toolbar-line">\n'
        if mutate in ("ok", "line-elsewhere"):
            target = HEADER_ROW if mutate == "ok" else TOOLBAR
            files[target] = (files[target][0], line + files[target][1])
        if mutate == "lost":
            files[DOWNLOADER] = (
                IDS_COMPONENT[DOWNLOADER],
                IDS_COMPONENT[DOWNLOADER].split("\n", 1)[1],
            )
        if mutate == "const":
            files[TEST_IDS] = (IDS_BASE.decode(), ids_now + "export const B = 'b'\r\n")
        if mutate == "renamed":
            files[TEST_IDS] = (IDS_BASE.decode(), ids_now.replace("'a'", "'z'"))
        return file_pair(ids_kept, files, tag)

    def fails(summary: str, n: int, allow: list[str], tag: str, extra: str = ""):
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(ctx.r, {"rec.txt": VITEST_FAIL.format(summary=summary) + extra})
            return fail_only(ctx.r / "rec.txt", n, allow)

        return run

    def helps(mutate: str, tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            manifest = [{"name": n, "stepsHash": n * 2} for n in HELP_NAMES]
            _put(ctx.copies, {f"{HELP_DIR}/manifest.json": json.dumps(manifest)})
            for p in HELP_IMAGES:
                _put(ctx.copies, {p: b"old"})
                _put(ctx.root, {p: b"new" if p in HELP_CHANGED else b"old"})
            if mutate == "hash":
                manifest[0]["stepsHash"] = "other"
            if mutate == "same":
                _put(ctx.root, {HELP_CHANGED[0]: b"old"})
            if mutate == "big":
                _put(ctx.root, {HELP_IMAGES[0]: b"x" * (HELP_MAX + 1)})
            if mutate == "name":
                manifest.pop()
            if mutate == "other":
                _put(ctx.root, {f"{HELP_DIR}/tts-dark.webp": b"new"})
            _put(ctx.root, {f"{HELP_DIR}/manifest.json": json.dumps(manifest)})
            return help_images(ctx)

        return run

    def snap(changed: list[str], tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            return snapshot_paths(ctx, ctx.r / "paths.txt", changed)

        return run

    def scope_case(changed: list[str], tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(ctx.plan, {"baseline-scope.json": json.dumps({STYLES: "x", "packages/a.py": "y"})})
            return scope_paths(ctx, changed)

        return run

    def api(changed: list[str], tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(ctx.plan, {"baseline-scope.json": json.dumps({STYLES: "x", "packages/a.py": "y"})})
            return api_skip(ctx, changed)

        return run

    def reg(states: list[str], wanted: tuple[str, ...], tag: str):
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            fmt = {f"s{n}": s for n, s in enumerate(states)}
            _put(ctx.root, {REGISTER: REGISTER_FIX.format(**fmt)})
            return register(ctx, wanted)

        return run

    def stat(states: list[str], want: str, tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(
                ctx.root, {MEU_STATUS: MEU_FIX.format(**{f"s{n}": s for n, s in enumerate(states)})}
            )
            return status(ctx, list(MEUS), want)

        return run

    def canon_case(
        after: str, tag: str, part: str | None = None, parts: dict | None = None
    ) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(ctx.r / "canon-before", {"docs/x.md": "a planned b\n", "docs/y.md": "c\n"})
            _put(ctx.root, {"docs/x.md": after, "docs/y.md": "c\n"})
            edits = {"docs/x.md": [("planned", "done")], "docs/y.md": [("c", "d")]}
            return canon(ctx, edits, part, parts)

        return run

    rr = ["resolved"] * len(ISSUES)
    rr_last_open = [*rr[:-1], "open"]
    rr_d1677 = ["open", "resolved", "resolved", "open", "open"]
    rr_d1677_bad = ["open", "open", "resolved", "open", "open"]
    weak_light = {**LIGHT_BASE, TOKENS[0]: "#e8edf2", TOKENS[1]: "#c0c8d0"}
    no_tokens = _styles(dict(DARK_BASE), dict(LIGHT_BASE))
    fixed = _styles(light={**LIGHT_BASE, **LIGHT_A, "--color-error": ERROR_LIGHT})
    gap_comments = GAP_GOOD.replace("(the parent of add-status)", "(changed comment)")
    gap_other = GAP_GOOD.replace("expect(m.banner.top)", "expect(m.banner.bottom)")
    gap_no_toggle = GAP_GOOD.replace("      toggle: box(toggle),\n", "")
    gap_bad_guard = GAP_GOOD.replace("&& m.toggle) {", "&& m.other) {")
    ac52_ok = AC52_BASE.replace(AC52_OLD, AC52_NEW)
    cases += [
        ("red-record then red-unchanged passes", red_ok, True),
        ("red-unchanged fails on a changed Red file", red_changed, False),
        ("red-record refuses a row recorded with other hashes", red_rerecord, False),
        ("red-unchanged fails with no record", red_none, False),
        (
            "red-record --failed 6 passes on 6 failed",
            red_failed("6 failed | 2 passed (8)", 6, "rf-ok"),
            True,
        ),
        (
            "red-record --failed 6 refuses 5 failed",
            red_failed("5 failed | 2 passed (7)", 6, "rf-5"),
            False,
        ),
        ("red-record --failed 1 refuses no failure", red_failed("7 passed (7)", 1, "rf-0"), False),
        (
            "appended-only passes with the block after Session 105's",
            appended(with_block, None, "ap-ok"),
            True,
        ),
        (
            "appended-only passes with QUEUE_TOOLBAR_LINE appended",
            appended(with_block, ids_ok, "ap-ids"),
            True,
        ),
        ("appended-only fails with no block", appended(BEHAVIOR_BASE, None, "ap-none"), False),
        (
            "appended-only fails with the block after the closer",
            appended(late_block, None, "ap-late"),
            False,
        ),
        (
            "appended-only fails with the block before the old block",
            appended(early_block, None, "ap-early"),
            False,
        ),
        (
            "appended-only fails on an edited existing line",
            appended(edited, None, "ap-edit"),
            False,
        ),
        (
            "appended-only fails on other ids",
            appended(with_block, ids_ok + b"x\r\n", "ap-idx"),
            False,
        ),
        ("pins-unchanged passes when unchanged", pins(False, "pin-ok"), True),
        ("pins-unchanged fails on a changed pin", pins(True, "pin-chg"), False),
        ("transcript-unchanged passes on row-0 bytes", transcript("", "tr-ok"), True),
        (
            "transcript-unchanged fails on a changed line ending",
            transcript(TRANSCRIPT_FILES[0], "tr-eol"),
            False,
        ),
        ("strip passes on candidate A", strip_case(_styles(), "A", {}, "st-ok"), True),
        ("strip refuses pending", strip_case(_styles(), "pending", {}, "st-pend"), False),
        ("strip refuses D", strip_case(_styles(), "D", {}, "st-d"), False),
        ("strip fails when the choice is B", strip_case(_styles(), "B", {}, "st-b"), False),
        ("strip fails without the tokens", strip_case(no_tokens, "A", {}, "st-none"), False),
        ("strip fails without the rule", strip_case(_styles(rule=""), "A", {}, "st-norule"), False),
        (
            "strip fails on a doubled rule",
            strip_case(_styles(rule=RULE + RULE), "A", {}, "st-2"),
            False,
        ),
        (
            "strip fails on another rule body",
            strip_case(_styles(rule=RULE.replace("0.25rem", "0.5rem")), "A", {}, "st-body"),
            False,
        ),
        (
            "strip fails on a rule before .emphasis-frame",
            strip_case(_styles(rule="", before_frame=RULE), "A", {}, "st-early"),
            False,
        ),
        (
            "strip fails on a rule inside a block",
            strip_case(_styles(rule="@layer x {\r\n" + RULE + "}\r\n"), "A", {}, "st-layer"),
            False,
        ),
        (
            "strip fails on a weak edge",
            strip_case(_styles(light=weak_light), "A", {}, "st-weak"),
            False,
        ),
        (
            "strip fails on a token in a component",
            strip_case(_styles(), "A", {"x.tsx": "var(--color-queue-strip)"}, "st-out"),
            False,
        ),
        ("error-token passes on #b91c1c with dark unchanged", err(fixed, "e-ok"), True),
        ("error-token fails on the row-0 light value", err(_styles(), "e-base"), False),
        (
            "error-token fails on a changed dark value",
            err(fixed.replace("#ff5555", "#ff6e6e", 1), "e-dark"),
            False,
        ),
        (
            "error-token fails on a reformatted dark line",
            err(fixed.replace("--color-error: #ff5555;", "--color-error:#ff5555;", 1), "e-fmt"),
            False,
        ),
        (
            "gap-diff passes on the planned hunks",
            file_pair(gap_diff, {GAP: (GAP_BASE, GAP_GOOD)}, "g-ok"),
            True,
        ),
        (
            "gap-diff passes with a changed comment",
            file_pair(gap_diff, {GAP: (GAP_BASE, gap_comments)}, "g-c"),
            True,
        ),
        (
            "gap-diff fails on an unedited file",
            file_pair(gap_diff, {GAP: (GAP_BASE, GAP_BASE)}, "g-0"),
            False,
        ),
        (
            "gap-diff fails on another changed line",
            file_pair(gap_diff, {GAP: (GAP_BASE, gap_other)}, "g-x"),
            False,
        ),
        (
            "gap-diff fails without the toggle box",
            file_pair(gap_diff, {GAP: (GAP_BASE, gap_no_toggle)}, "g-t"),
            False,
        ),
        (
            "gap-diff fails on another guard",
            file_pair(gap_diff, {GAP: (GAP_BASE, gap_bad_guard)}, "g-g"),
            False,
        ),
        ("ac52-diff passes on the two inverted lines", ac52((ac52_ok, ac52_ok), "a-ok"), True),
        ("ac52-diff fails on an unedited file", ac52((ac52_ok, AC52_BASE), "a-0"), False),
        (
            "ac52-diff fails on another change",
            ac52((ac52_ok, ac52_ok.replace("toBe(1)", "toBe(2)")), "a-x"),
            False,
        ),
        ("fixture passes on the planned edit", fixture_case("ok", "f-ok"), True),
        ("fixture passes with its record", fixture_case("ok-record", "f-rec"), True),
        ("fixture fails on the row-0 bytes", fixture_case("base", "f-base"), False),
        ("fixture fails on another byte", fixture_case("other", "f-other"), False),
        (
            "fixture fails on a record of other bytes",
            fixture_case("ok-badrecord", "f-badrec"),
            False,
        ),
        ("ids-kept passes with queue-toolbar-line in QueueHeaderRow", ids_case("ok", "i-ok"), True),
        ("ids-kept fails on a lost id", ids_case("lost", "i-lost"), False),
        (
            "ids-kept fails on the line id in another file",
            ids_case("line-elsewhere", "i-else"),
            False,
        ),
        ("ids-kept fails on another constant", ids_case("const", "i-const"), False),
        ("ids-kept fails on a changed constant", ids_case("renamed", "i-ren"), False),
        (
            "fail-only passes on the allowed ids",
            fails("3 failed | 9 passed (12)", 3, ["AC-178.1", "AC-178.10", "AC-55.2"], "fo-ok"),
            True,
        ),
        (
            "fail-only refuses AC-178.10 under AC-178.1",
            fails("3 failed | 9 passed (12)", 3, ["AC-178.1", "AC-55.2"], "fo-pre"),
            False,
        ),
        (
            "fail-only refuses another count",
            fails("4 failed | 9 passed (13)", 3, ["AC-178.1", "AC-178.10", "AC-55.2"], "fo-n"),
            False,
        ),
        (
            "fail-only refuses a FAIL line with no test",
            fails(
                "3 failed | 9 passed (12)",
                3,
                ["AC-178.1", "AC-178.10", "AC-55.2"],
                "fo-file",
                " FAIL  tests/unit/c.test.ts [ tests/unit/c.test.ts ]\n",
            ),
            False,
        ),
        ("help-images passes on a retake", helps("", "h-ok"), True),
        ("help-images passes and reports another changed image", helps("other", "h-other"), True),
        ("help-images fails on a moved stepsHash", helps("hash", "h-hash"), False),
        ("help-images fails on a Downloader image not retaken", helps("same", "h-same"), False),
        ("help-images fails on an image over 150 KB", helps("big", "h-big"), False),
        ("help-images fails on a missing manifest name", helps("name", "h-name"), False),
        (
            "snapshot-paths passes on product paths",
            snap([STYLES, "ui/x.ts", "docs/a.md"], "sn-ok"),
            True,
        ),
        (
            "snapshot-paths fails on a fleet path",
            snap([STYLES, ".agent/fleet/x"], "sn-fleet"),
            False,
        ),
        ("snapshot-paths fails on nothing outside docs", snap(["docs/a.md"], "sn-none"), False),
        (
            "scope passes on scope and own paths",
            scope_case([STYLES, f"{PLAN_REL}/x.py"], "sc-ok"),
            True,
        ),
        ("scope fails on a foreign path", scope_case([STYLES, "ui/other.ts"], "sc-no"), False),
        ("api-skip passes on renderer paths", api([STYLES], "api-ok"), True),
        ("api-skip fails on a packages path", api([STYLES, "packages/a.py"], "api-no"), False),
        ("register passes on all resolved", reg(rr, ISSUES, "reg-ok"), True),
        (
            "register --part 177-180 passes with the last issue open",
            reg(rr_last_open, ISSUES_PART, "reg-p"),
            True,
        ),
        ("register fails with the last issue open", reg(rr_last_open, ISSUES, "reg-open"), False),
        (
            "register --part 177-180 (D-1683) passes with the two row 8 issues resolved",
            reg(rr_d1677, ISSUES_ROW8, "reg-d1677"),
            True,
        ),
        (
            "register --part 177-180 (D-1683) fails with a row 8 issue open",
            reg(rr_d1677_bad, ISSUES_ROW8, "reg-d1677-bad"),
            False,
        ),
        (
            "status passes when all match",
            stat(["ready_for_review"] * 3, "ready_for_review", "s-ok"),
            True,
        ),
        (
            "status fails when one differs",
            stat(["ready_for_review", "planned", "ready_for_review"], "ready_for_review", "s-no"),
            False,
        ),
        ("canon fails when one file lacks its edit", canon_case("a done b\n", "c-all"), False),
        (
            "canon --part passes on its own file",
            canon_case("a done b\n", "c-part", "p", {"p": ["docs/x.md"]}),
            True,
        ),
        (
            "canon --part fails on other bytes",
            canon_case("a planned b\n", "c-no", "p", {"p": ["docs/x.md"]}),
            False,
        ),
        (
            "canon refuses an unknown part",
            canon_case("a done b\n", "c-unk", "q", {"p": ["docs/x.md"]}),
            False,
        ),
    ]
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
    print(f"row-check selftest: {len(cases) - bad}/{len(cases)} ok")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        return selftest()
    if not argv:
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    ctx = Ctx()
    simple: dict[str, Callable[[Ctx], list[str]]] = {
        "red-unchanged": red_unchanged,
        "appended-only": appended_only,
        "pins-unchanged": pins_unchanged,
        "strip": strip,
        "error-token": error_token,
        "gap-diff": gap_diff,
        "ac52-diff": ac52_diff,
        "fixture": fixture,
        "transcript-unchanged": transcript_unchanged,
        "ids-kept": ids_kept,
        "help-images": help_images,
        "scope": scope_paths,
        "api-skip": api_skip,
        "canon": canon,
        "register": register,
    }
    try:
        if cmd in simple and not rest:
            problems = simple[cmd](ctx)
        elif cmd == "canon" and len(rest) == 2 and rest[0] == "--part":
            problems = canon(ctx, part=rest[1])
        elif cmd == "register" and rest == ["--part", "177-180"]:
            problems = register(ctx, ISSUES_PART)
        elif cmd == "red-record" and len(rest) >= 3 and rest[0] == "--row":
            row, args = rest[1], rest[2:]
            failed: int | None = None
            receipt: pathlib.Path | None = None
            while args and args[0] in ("--failed", "--receipt") and len(args) >= 2:
                if args[0] == "--failed":
                    failed = int(args[1])
                else:
                    receipt = pathlib.Path(args[1])
                args = args[2:]
            if not args:
                raise ValueError("red-record needs at least one path")
            problems = red_record(ctx, row, args, failed, receipt)
        elif cmd == "fail-only":
            receipt_f: pathlib.Path | None = None
            want: int | None = None
            allow: list[str] = []
            args = rest
            while len(args) >= 2 and args[0] in ("--receipt", "--failed", "--allow"):
                if args[0] == "--receipt":
                    receipt_f = pathlib.Path(args[1])
                elif args[0] == "--failed":
                    want = int(args[1])
                else:
                    allow.append(args[1])
                args = args[2:]
            if args or receipt_f is None or want is None or not allow:
                raise ValueError("fail-only needs --receipt FILE --failed N --allow ID ...")
            problems = fail_only(receipt_f, want, allow)
        elif cmd == "snapshot-paths" and len(rest) == 2 and rest[0] == "--out":
            problems = snapshot_paths(ctx, pathlib.Path(rest[1]))
        elif cmd == "status" and len(rest) >= 2 and all(m.startswith("MEU-") for m in rest[:-1]):
            problems = status(ctx, rest[:-1], rest[-1])
        else:
            raise ValueError(f"unknown or malformed subcommand {cmd!r} {rest}")
    except ValueError as exc:
        print(f"usage: {exc}")
        return 2
    for p in problems:
        print("PROBLEM:", p)
    print(f"row-check {cmd}: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
