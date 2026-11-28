"""Session 105 row checks (task rows 1 to 8 and H1; implementation-plan.md §Verification Plan).

Written in the shape of Session 106's (2026-11-26-app-auto-update/row-check.py), whose helpers
(``Ctx``, red-record, red-unchanged, canon, scope-paths, the register and status readers and the
selftest frame) it keeps. Every subcommand exits 0 when it finds no problem, 1 when it does, 2 on
a usage error:

* ``red-record --row N [--failed K --receipt FILE] PATH ...``: the hashes of a Red row's files
  (``eea-red-hashes.json``) and their byte copies under ``eea-red-copies/row<N>/``. With
  ``--failed K`` the Vitest receipt's ``Tests`` summary must name exactly K failed tests.
* ``red-unchanged``: every recorded Red file still has the hash its latest row recorded.
* ``appended-only``: ``downloader-page.behavior.test.ts`` without its one marked block (which
  sits immediately before the line that closes the MEU-46 ``describe``) equals its row-0 bytes;
  ``test-ids.ts`` is its row-0 bytes, or those bytes followed by exactly the comment and the five
  constants of ``IDS_APPENDED``.
* ``pins-unchanged``: every §Test pins and "Read, never changed" file has its row-0 hash
  (``baseline-pins.json``).
* ``palette``: ``styles.css`` holds the two tokens of the candidate in ``palette-choice.txt``
  once in each theme block, the one ``.emphasis-frame`` rule (``EMPHASIS_FRAME``), no other use of
  the tokens under ``ui/src/renderer/src``, and the ``EMPHASIS_FLOORS`` ratios.
* ``help-images``: the manifest has the row-0 names and ``stepsHash`` values, each image is at
  most 150 KB, and the four Downloader and Transcript images differ from their row-0 copies.
* ``snapshot-paths --out FILE``: every path that differs from ``HEAD`` outside ``docs/`` and
  ``.agent/``, one per line in FILE; a path outside §Files Modified is printed ``carried``.
* ``scope``: every changed or new path is in ``baseline-scope.json``, this plan's own, another
  session's plan or artifact, or a row-0 dirty path whose bytes are unchanged (S4).
* ``api-skip``: no path this plan wrote lies under ``packages/`` or ``mcp-server/``.
* ``canon``: each canon-edit.py edit is applied to its ``R/canon-before`` bytes.
* ``register``: the three issues of this session are ``resolved`` in ``known-issues.yaml``.
* ``status MEU... STATUS``: each named MEU has that status in ``meu-status.yaml``.
* ``--selftest``: each check's passing case passes and its failing case fails.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable
from dataclasses import dataclass

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = "2026-11-26-entry-emphasis-and-advanced"
PLAN_REL = f"docs/execution/plans/{SLUG}"
RECEIPTS = pathlib.Path("C:/Temp/av-kit") / SLUG
RED_STORE = "eea-red-hashes.json"
RED_COPIES = "eea-red-copies"

REGISTER = ".agent/context/known-issues.yaml"
MEU_STATUS = ".agent/context/meu-status.yaml"
ISSUES = (
    "GUI-ENTRY-SECTIONS-NO-EMPHASIS",
    "DOWNLOADER-ADVANCED-LOOKS-LIKE-TEXT",
    "DOWNLOADER-COOKIE-PROFILE-UNLABELED",
)
MEUS = ("MEU-171", "MEU-172")
STYLES = "ui/src/renderer/src/styles.css"
RENDERER = "ui/src/renderer/src"
BEHAVIOR = "ui/tests/unit/downloader-page.behavior.test.ts"
TEST_IDS = "ui/tests/e2e/test-ids.ts"
HELP_DIR = "ui/src/renderer/src/assets/help"
HELP_NAMES = ("capture", "convert", "downloader", "settings-download", "settings-setup")
HELP_NAMES = (*HELP_NAMES, "transcript", "tts")
HELP_IMAGES = tuple(f"{HELP_DIR}/{n}-{t}.webp" for n in HELP_NAMES for t in ("dark", "light"))
HELP_CHANGED = tuple(
    f"{HELP_DIR}/{n}-{t}.webp" for n in ("downloader", "transcript") for t in ("dark", "light")
)
HELP_MAX = 150 * 1024
BLOCK_START = "// MEU-172 Advanced affordance (Session 105): start"
BLOCK_END = "// MEU-172 Advanced affordance (Session 105): end"
DESCRIBE = "describe('MEU-46 DownloaderPage queue surface'"
IDS_COMMENT = "// MEU-171 and MEU-172 entry emphasis and Advanced affordance IDs."
IDS_APPENDED = (
    ("DOWNLOAD_URL_SECTION", "download-url-section"),
    ("TRANSCRIPT_CHANNEL_SECTION", "transcript-channel-section"),
    ("ADD_ADVANCED_SURFACE", "add-advanced-surface"),
    ("COOKIE_PROFILE_HINT", "cookie-profile-hint"),
    ("COOKIE_BROWSER_NOTE", "cookie-browser-note"),
)
TOKENS = ("--color-emphasis", "--color-emphasis-edge")
DARK_OPEN = "@theme {"
LIGHT_OPEN = ":root:not(.dark) {"
FRAME_RULE = (
    ".emphasis-frame {",
    "border: 1px solid var(--color-emphasis-edge);",
    "border-radius: var(--radius-md);",
    "background: var(--color-emphasis);",
    "padding: 0.75rem;",
    "}",
)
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


eolc = _load("eea_eol_check", "eol-check.py")
SCOPE: dict[str, str] = eolc.SCOPE
PINS: dict[str, str] = eolc.PINS
PRODUCT: dict[str, str] = eolc.PRODUCT
GROUPING: str = eolc.GROUPING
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


def failed_count(receipt: pathlib.Path) -> int | None:
    """The failed count of the last Vitest ``Tests`` summary line; 0 when none failed."""
    if not receipt.is_file():
        return None
    text = ANSI.sub("", receipt.read_bytes().decode("utf-8", "replace"))
    found = None
    for line in text.splitlines():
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
    starts = [i for i, ln in enumerate(lines) if _strip(ln).strip() == BLOCK_START.encode()]
    ends = [i for i, ln in enumerate(lines) if _strip(ln).strip() == BLOCK_END.encode()]
    if len(starts) != 1 or len(ends) != 1:
        return raw, [f"the block markers appear {len(starts)} and {len(ends)} time(s), not once"]
    s, e = starts[0], ends[0]
    if e < s:
        return raw, ["the end marker comes before the start marker"]
    rest = lines[:s] + lines[e + 1 :]
    problems: list[str] = []
    describe = [i for i, ln in enumerate(lines) if DESCRIBE.encode() in ln]
    if len(describe) != 1 or describe[0] > s:
        problems.append("the block is not after the one MEU-46 describe line")
    else:
        closer = next(
            (i for i in range(describe[0] + 1, len(lines)) if _strip(lines[i]) == b"})"), None
        )
        if closer != e + 1:
            problems.append("the block does not sit immediately before the MEU-46 describe's `})`")
    return b"".join(rest), problems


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
    if not probs and not same:
        problems.append(f"appended-only: {BEHAVIOR} changed outside the marked block")
    base, now = ctx.base(TEST_IDS), ctx.now(TEST_IDS)
    if now == base:
        print(f"appended-only {TEST_IDS}: row-0 bytes (nothing appended yet)")
    elif now == base + ids_suffix(base):
        print(f"appended-only {TEST_IDS}: row-0 bytes plus the comment and the five constants")
    else:
        problems.append(f"appended-only: {TEST_IDS} is not its row-0 bytes plus IDS_APPENDED")
    return problems


# --- pins-unchanged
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


# --- palette
Rgb = tuple[int, int, int]


def theme_block(css: str, opener: str) -> dict[str, list[str]]:
    start = css.index(opener)
    end = css.index("\n}", start)
    out: dict[str, list[str]] = {}
    for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;]+);", css[start + len(opener) : end]):
        out.setdefault(m.group(1), []).append(m.group(2).strip())
    return out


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


def frame_rules(css: str) -> list[str]:
    return [m.group(0) for m in re.finditer(r"\.emphasis-frame\s*\{[^}]*\}", css)]


def palette(ctx: Ctx, css: str | None = None, others: dict[str, str] | None = None) -> list[str]:
    spec = json.loads((ctx.plan / "palette.json").read_text(encoding="utf-8"))
    letter = (ctx.plan / "palette-choice.txt").read_text(encoding="utf-8").strip()
    if letter not in spec["candidates"]:
        return [f"palette: palette-choice.txt holds {letter!r}, not a candidate"]
    cand = spec["candidates"][letter]
    floors = spec["floors"]
    css = ctx.now(STYLES).decode("utf-8") if css is None else css
    problems: list[str] = []
    for theme, opener in (("dark", DARK_OPEN), ("light", LIGHT_OPEN)):
        if css.count(opener) != 1:
            problems.append(f"palette: {opener!r} appears {css.count(opener)} time(s)")
            continue
        block = theme_block(css, opener)
        for token in TOKENS:
            got = block.get(token, [])
            want = cand[theme][token]
            print(f"palette {theme} {token}: {got} (candidate {letter}: {want})")
            if got != [want]:
                problems.append(f"palette: {theme} {token} is {got}, not once {want}")
        if problems:
            continue
        surface = rgb(cand[theme]["--color-emphasis"])
        edge = rgb(cand[theme]["--color-emphasis-edge"])
        page = rgb(block["--color-bg"][0])
        accent = rgb(block["--color-accent"][0])
        pairs = {
            "fg": ratio(rgb(block["--color-fg"][0]), surface),
            "fg-muted": ratio(rgb(block["--color-fg-muted"][0]), surface),
            "accent": ratio(accent, surface),
            "accent-tint-12": ratio(accent, over(accent, 0.12, surface)),
            "accent-tint-20": ratio(accent, over(accent, 0.20, surface)),
            "edge-vs-page": ratio(edge, page),
            "surface-vs-page": ratio(surface, page),
        }
        for name, value in pairs.items():
            ok = value >= floors[name]
            mark = "ok" if ok else "LOW"
            print(f"palette {theme} {name}: {value:.3f} (floor {floors[name]}) {mark}")
            if not ok:
                problems.append(f"palette: {theme} {name} is {value:.3f}, below {floors[name]}")
    rules = frame_rules(css)
    if len(rules) != 1:
        problems.append(f"palette: {len(rules)} .emphasis-frame rule(s), not one")
    else:
        body = [x.strip() for x in re.split(r"(?<=[{;])", rules[0]) if x.strip()]
        body = [
            b
            for part in body
            for b in ([part[:-1].strip(), "}"] if part.endswith("}") and part != "}" else [part])
        ]
        if body != list(FRAME_RULE):
            problems.append(f"palette: the .emphasis-frame rule is {body}, not EMPHASIS_FRAME")
        hover = css.find(".outline-btn:hover")
        at = css.find(rules[0])
        if hover < 0 or at < hover:
            problems.append("palette: the .emphasis-frame rule is not after .outline-btn:hover")
        if "@layer" in css[:at] and css[:at].count("{") != css[:at].count("}"):
            problems.append("palette: the .emphasis-frame rule sits inside a block")
    outside = css
    for opener in (DARK_OPEN, LIGHT_OPEN):
        if outside.count(opener) == 1:
            s = outside.index(opener)
            outside = outside[:s] + outside[outside.index("\n}", s) :]
    for r in rules:
        outside = outside.replace(r, "")
    if any(t in outside for t in TOKENS):
        problems.append(
            "palette: styles.css names an emphasis token outside the theme blocks and the rule"
        )
    files = others if others is not None else _renderer_texts(ctx)
    for path, text in sorted(files.items()):
        if any(t in text for t in TOKENS):
            problems.append(f"palette: {path} names an emphasis token")
    return problems


def _renderer_texts(ctx: Ctx) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in (ctx.root / RENDERER).rglob("*"):
        if p.is_file() and p.suffix in (".css", ".ts", ".tsx", ".json", ".html"):
            name = rel(p, ctx.root)
            if name != STYLES:
                out[name] = p.read_bytes().decode("utf-8", "replace")
    return out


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
    for path in HELP_IMAGES:
        p = ctx.root / path
        size = p.stat().st_size if p.is_file() else -1
        changed = p.is_file() and p.read_bytes() != ctx.base(path)
        print(f"help-images {path}: {size} bytes, {'differs from' if changed else 'same as'} row 0")
        if size < 0 or size > HELP_MAX:
            problems.append(f"help-images: {path} is {size} bytes (limit {HELP_MAX})")
        if path in HELP_CHANGED and not changed:
            problems.append(f"help-images: {path} is the row-0 image; it was not retaken")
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


def canon(ctx: Ctx, edits: dict | None = None) -> list[str]:
    if edits is None:
        if not (ctx.plan / "canon-edit.py").is_file():
            return ["canon: canon-edit.py not written"]
        ced = _load("eea_canon_edit", "canon-edit.py", ctx.plan)
        edits, apply = ced.EDITS, ced.apply
    else:
        apply = _apply
    if not edits:
        return ["canon: EDITS not written"]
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


def register(ctx: Ctx) -> list[str]:
    issues = _issues(ctx.now(REGISTER), REGISTER)
    problems: list[str] = []
    for issue in ISSUES:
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
    + "".join(f"- id: {i}\n  status: {{s}}\n" for i in ISSUES)
    + "- id: X\n  status: open\n"
)
MEU_FIX = (
    "phases:\n  p1:\n  - id: MEU-171\n    row_key: a\n    status: {a}\n"
    "  - id: MEU-172\n    row_key: b\n    status: {b}\n"
)
BEHAVIOR_BASE = (
    "import x\r\n"
    f"{DESCRIBE}, () => {{\n"
    "  it('a', () => {})\r\n"
    "})\n"
    "describe('other', () => {})\n"
)
BLOCK = f"  {BLOCK_START}\n  it('AC-172.1 x', () => {{}})\n  {BLOCK_END}\n"
STYLES_FIX = (
    "@theme {\r\n  --color-bg: #282a36;\r\n  --color-fg: #f8f8f2;\r\n"
    "  --color-fg-muted: #bae6fd;\r\n"
    "  --color-accent: #8be9fd;\r\n{dark}}}\r\n"
    ":root:not(.dark) {{\r\n  --color-bg: #f5f6fa;\r\n  --color-fg: #1e293b;\r\n"
    "  --color-fg-muted: #475569;\r\n  --color-accent: #155e75;\r\n{light}}}\r\n"
    ".outline-btn:hover {{\r\n  color: red;\r\n}}\r\n{rule}"
)
DARK_A = "  --color-emphasis: #323d4a;\r\n  --color-emphasis-edge: #5e93a3;\r\n"
LIGHT_A = "  --color-emphasis: #e8edf2;\r\n  --color-emphasis-edge: #427c90;\r\n"
RULE = (
    ".emphasis-frame {\r\n  border: 1px solid var(--color-emphasis-edge);\r\n"
    "  border-radius: var(--radius-md);\r\n  background: var(--color-emphasis);\r\n"
    "  padding: 0.75rem;\r\n}\r\n"
)


def _styles(dark: str = DARK_A, light: str = LIGHT_A, rule: str = RULE) -> str:
    head = STYLES_FIX.replace("{dark}}}", dark + "}").split(":root:not(.dark) {{")[0]
    rest = STYLES_FIX.split(":root:not(.dark) {{")[1]
    rest = rest.replace("{light}}}", light + "}").replace("{{", "{").replace("}}", "}")
    return head + ":root:not(.dark) {" + rest.replace("{rule}", rule)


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
            ids_base = b"export const A = 'a'\r\n"
            _put(ctx.copies, {BEHAVIOR: BEHAVIOR_BASE, TEST_IDS: ids_base})
            _put(ctx.root, {BEHAVIOR: behavior, TEST_IDS: ids_base if ids_now is None else ids_now})
            return appended_only(ctx)

        return run

    with_block = BEHAVIOR_BASE.replace("})\ndescribe('other'", BLOCK + "})\ndescribe('other'")
    early_block = BEHAVIOR_BASE.replace("  it('a'", BLOCK + "  it('a'")
    edited = with_block.replace("it('a'", "it('b'")
    ids_ok = b"export const A = 'a'\r\n" + ids_suffix(b"export const A = 'a'\r\n")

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

    def pal(
        css: str, letter: str, others: dict[str, str], tag: str
    ) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(
                ctx.plan,
                {
                    "palette.json": (HERE / "palette.json").read_bytes(),
                    "palette-choice.txt": letter + "\n",
                },
            )
            return palette(ctx, css, others)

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

    def reg(s: str, tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(ctx.root, {REGISTER: REGISTER_FIX.format(s=s)})
            return register(ctx)

        return run

    def stat(a: str, b: str, want: str, tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(ctx.root, {MEU_STATUS: MEU_FIX.format(a=a, b=b)})
            return status(ctx, list(MEUS), want)

        return run

    def canon_case(after: str, tag: str) -> Callable[[pathlib.Path], list[str]]:
        def run(tmp: pathlib.Path) -> list[str]:
            ctx = _ctx(tmp, tag)
            _put(ctx.r / "canon-before", {"docs/x.md": "a planned b\n"})
            _put(ctx.root, {"docs/x.md": after})
            return canon(ctx, {"docs/x.md": [("planned", "done")]})

        return run

    weak_light = LIGHT_A.replace("#427c90", "#c0c8d0")
    cases += [
        ("red-record then red-unchanged passes", red_ok, True),
        ("red-unchanged fails on a changed Red file", red_changed, False),
        ("red-record refuses a row recorded with other hashes", red_rerecord, False),
        ("red-unchanged fails with no record", red_none, False),
        (
            "red-record --failed 5 passes on 5 failed",
            red_failed("5 failed | 2 passed (7)", 5, "rf-ok"),
            True,
        ),
        (
            "red-record --failed 5 refuses 6 failed",
            red_failed("6 failed | 2 passed (8)", 5, "rf-6"),
            False,
        ),
        ("red-record --failed 5 refuses no failure", red_failed("7 passed (7)", 5, "rf-0"), False),
        ("appended-only passes with the block in place", appended(with_block, None, "ap-ok"), True),
        (
            "appended-only passes with the ids appended",
            appended(with_block, ids_ok, "ap-ids"),
            True,
        ),
        ("appended-only fails with no block", appended(BEHAVIOR_BASE, None, "ap-none"), False),
        (
            "appended-only fails with the block elsewhere",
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
        ("palette passes on candidate A", pal(_styles(), "A", {}, "pal-ok"), True),
        ("palette fails when the choice is B", pal(_styles(), "B", {}, "pal-b"), False),
        ("palette fails without the tokens", pal(_styles("", ""), "A", {}, "pal-none"), False),
        ("palette fails without the rule", pal(_styles(rule=""), "A", {}, "pal-norule"), False),
        (
            "palette fails on a doubled rule",
            pal(_styles(rule=RULE + RULE), "A", {}, "pal-2"),
            False,
        ),
        (
            "palette fails on another rule body",
            pal(_styles(rule=RULE.replace("0.75rem", "1rem")), "A", {}, "pal-body"),
            False,
        ),
        (
            "palette fails on a weak edge",
            pal(_styles(light=weak_light), "A", {}, "pal-weak"),
            False,
        ),
        (
            "palette fails on a token in a component",
            pal(_styles(), "A", {"x.tsx": "var(--color-emphasis)"}, "pal-out"),
            False,
        ),
        ("help-images passes on a retake", helps("", "h-ok"), True),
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
        ("register passes on resolved", reg("resolved", "reg-ok"), True),
        ("register fails on open", reg("open", "reg-open"), False),
        (
            "status passes when both match",
            stat("ready_for_review", "ready_for_review", "ready_for_review", "s-ok"),
            True,
        ),
        (
            "status fails when one differs",
            stat("ready_for_review", "planned", "ready_for_review", "s-no"),
            False,
        ),
        ("canon passes on the edited bytes", canon_case("a done b\n", "c-ok"), True),
        ("canon fails on other bytes", canon_case("a planned b\n", "c-no"), False),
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
        "palette": palette,
        "help-images": help_images,
        "scope": scope_paths,
        "api-skip": api_skip,
        "canon": canon,
        "register": register,
    }
    try:
        if cmd in simple and not rest:
            problems = simple[cmd](ctx)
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
