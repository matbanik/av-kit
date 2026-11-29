# Session 108 queue-toolbar-and-theme-fixes baseline (task row 0; implementation-plan.md §Verification Plan 1).
# The shape of Session 105's (docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/baseline.ps1,
# D-1510 precedent), itself of Session 106's and 2026-11-22-tray-show-and-baseline-fixes. Fail-fast.
# Its steps:
# 0. uv sync --frozen --offline --all-packages;
# 1. the record: HEAD (recorded, never compared with a pinned commit), git status and git
#    worktree list; baseline.sha, baseline-dirty.txt and baseline-dirty-hashes.json (every dirty
#    path outside this scope, by hash);
# 2. baseline-scope.json over §Files Modified (the 14 help images included), the §Test pins and
#    "Read, never changed" files and the register files (each existing path by hash, each new
#    path absent, the shared state files as {"kind": "shared", "sha256": ...}); the row-0 copies
#    under R/baseline-copies (the scope files and the 15 help files); baseline-eol.json;
#    baseline-pins.json (the hash of every §Test pins and "Read, never changed" file);
# 3. the free names: AC-177., AC-178., AC-180., queue-toolbar-line, queue-toolbar-strip,
#    --color-queue-strip, TOOLBAR_START and BOOT_USER_WINS (the last two as whole words, so
#    QUEUE_TOOLBAR_START is not a hit) only in this session's own files, the grouping, the
#    proposal and the three homes (11, 10 and 06); a line whose only hit is the proposal's file
#    name is a note. D-1660 to D-1699 defined only in this plan folder and the grouping; D-1674
#    is the first unused id;
# 4. the anchors of §Goal, each found by text the expected number of times (S2);
# 5. one host-load sample (host-wait.py; recorded, not fatal in row 0);
# 6. every plan-local selftest, then ruff format --check and ruff check on the plan's Python.
# The scope walk drops .mcp.json, mcp-token.txt, .claude.json, .env, .env.*,
# .claude/settings.local.json and .agent/fleet/hub before any stat or read. No Electron starts on
# the dev PC. Run from the repository root in pwsh.
param([switch]$SelftestsOnly)
$ErrorActionPreference = 'Stop'
$root = (git rev-parse --show-toplevel).Trim()
Set-Location $root
$plan = 'docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes'
$receipts = 'C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes'
Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:RECEIPTS_DIR = 'C:/Temp/av-kit'
# Undated on purpose: a dated TEMP folder is the ancestor that TOOLING-PLAN-SLUG-ANCESTOR-MATCH reads.
$tmp = 'C:\Temp\av-kit\s108-tmp'
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$env:TMP = $tmp
$env:TEMP = $tmp
New-Item -ItemType Directory -Force -Path $receipts | Out-Null

# -SelftestsOnly runs step 6 alone: steps 0 to 5 recorded the tree before row 1, and a second
# record after row 1 would find its new files present.
if (-not $SelftestsOnly) {
& rtk proxy uv sync --frozen --offline --all-packages
$code = $LASTEXITCODE
Write-Output ("baseline step uv-sync exit={0}" -f $code)
if ($code -ne 0) { exit $code }

$record = @'
import hashlib, importlib.util, json, pathlib, re, subprocess, sys

SLUG = "2026-11-28-queue-toolbar-and-theme-fixes"
PLAN = pathlib.Path(f"docs/execution/plans/{SLUG}")
OUT = pathlib.Path(f"C:/Temp/av-kit/{SLUG}")
COPIES = OUT / "baseline-copies"
SECRET_BASES = (".mcp.json", "mcp-token.txt", ".claude.json", ".env")
GREP_EXCLUDES = (
    ":(exclude,glob)**/.mcp.json", ":(exclude,glob)**/mcp-token.txt", ":(exclude,glob)**/.claude.json",
    ":(exclude,glob)**/.env", ":(exclude,glob)**/.env.*", ":(exclude,glob)**/.claude/settings.local.json",
    ":(exclude).agent/fleet/hub",
)
problems = []


def secret(name):
    parts = name.split("/")
    base = parts[-1]
    return (
        base in SECRET_BASES
        or base.startswith(".env.")
        or (len(parts) >= 2 and parts[-2] == ".claude" and base == "settings.local.json")
        or name.startswith(".agent/fleet/hub/")
        or name == ".agent/fleet/hub"
    )


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, PLAN / file)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


rck = load("qtt_row_check", "row-check.py")
SCOPE = rck.SCOPE
PINS = tuple(rck.PINS)
HELP = tuple(rck.HELP_IMAGES)
SHARED = tuple(rck.eolc.SHARED_KINDS)
OWN_FILES = (f"{PLAN.as_posix()}/", f".agent/context/handoffs/{SLUG}-", f"docs/execution/reflections/{SLUG}-")
NEW = tuple(p for p, kind in SCOPE.items() if kind == "NEW")
MODIFIED = tuple(p for p in (*SCOPE, *HELP) if p not in NEW and p not in SHARED)


def sha(p):
    path = pathlib.Path(p)
    if not path.exists():
        return "absent"
    if not path.is_file():
        return "not-a-file"
    return hashlib.sha256(path.read_bytes()).hexdigest()


def eol(raw):
    crlf = raw.count(b"\r\n")
    bare = raw.count(b"\n") - crlf
    kind = "MIXED" if crlf and bare else "CRLF" if crlf else "LF" if bare else "none"
    return kind, crlf, bare


def dump(name, data):
    (PLAN / name).write_bytes((json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


# 1. the tree
OUT.mkdir(parents=True, exist_ok=True)
head = git("rev-parse", "HEAD").decode().strip()
(PLAN / "baseline.sha").write_bytes((head + "\n").encode())
print("HEAD (recorded, not compared)", head)
origin = subprocess.run(["git", "rev-parse", "origin/main"], capture_output=True).stdout.decode().strip()
print("origin/main as found", origin or "<none>")
print("git worktree list:")
for line in git("worktree", "list").decode("utf-8").splitlines():
    print("  ", line)
porcelain = git("status", "--porcelain", "--untracked-files=all").decode("utf-8")
print("git status --porcelain --untracked-files=all:")
for line in porcelain.splitlines():
    print("  ", line)
dirty = [line[3:].strip().strip('"') for line in porcelain.splitlines() if line.strip()]
(PLAN / "baseline-dirty.txt").write_bytes(porcelain.encode("utf-8"))
print("baseline-dirty.txt", len(dirty), "paths")

# 2. scope binding, copies, line endings, pins
scope = {}
for p in MODIFIED:
    scope[p] = sha(p)
    if scope[p] in ("absent", "not-a-file"):
        problems.append(f"S2: a modified or read path is missing: {p}")
for p in NEW:
    scope[p] = sha(p)
    if scope[p] != "absent":
        problems.append(f"S2: a new path already exists: {p}")
for p in SHARED:
    scope[p] = {"kind": "shared", "sha256": sha(p)}
    if not pathlib.Path(p).is_file():
        problems.append(f"S2: a shared path is missing: {p}")
dump("baseline-scope.json", scope)
print("baseline-scope.json", len(scope), "paths:", len(MODIFIED), "modified, read or pinned,", len(NEW),
      "new (absent),", len(SHARED), "shared")
for p in MODIFIED:
    if p in dirty and not p.startswith(OWN_FILES):
        print("  scope path dirty at row 0 (recorded by hash):", p)


def in_scope(p):
    return p in scope or p.startswith(OWN_FILES)


hashes = {p: (sha(p) if pathlib.Path(p).exists() else "deleted") for p in dirty if not in_scope(p) and not secret(p)}
(PLAN / "baseline-dirty-hashes.json").write_bytes((json.dumps(hashes, indent=2, sort_keys=True) + "\n").encode())
print("baseline-dirty-hashes.json", len(hashes), "paths outside this scope")
for p in sorted(hashes):
    print("  bound by hash", p, hashes[p][:16])

pins = {p: sha(p) for p in PINS}
dump("baseline-pins.json", pins)
print("baseline-pins.json", len(pins), "paths")

PLAN_FILES = [p.as_posix() for p in sorted(PLAN.iterdir()) if p.is_file() and p.suffix in (".md", ".py", ".ps1", ".json", ".txt")]
copied = helps = 0
for p in (*MODIFIED, *SHARED, *PLAN_FILES):
    src = pathlib.Path(p)
    if not src.is_file():
        continue
    dest = COPIES / p
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(src.read_bytes())
    copied += 1
    helps += 1 if p.startswith(rck.HELP_DIR + "/") else 0
print("baseline-copies", copied, "row-0 copies under", COPIES.as_posix(), "of which", helps, "help files")
if helps != 15:
    problems.append(f"S2: {helps} help files copied, not 15")

eols = {}
for p in SCOPE:
    want = SCOPE.get(p)
    want = "absent" if want == "NEW" else want
    if not pathlib.Path(p).is_file():
        eols[p] = {"kind": "absent", "expected": want}
        if want != "absent":
            problems.append(f"S2: {p} is absent, the plan says {want}")
        continue
    raw = pathlib.Path(p).read_bytes()
    kind, crlf, bare = eol(raw)
    eols[p] = {"kind": kind, "expected": want, "crlf": crlf, "bare_lf": bare,
               "bom": raw.startswith(b"\xef\xbb\xbf"), "bytes": len(raw)}
    print("eol", kind, "crlf", crlf, "bare_lf", bare, "bytes", len(raw), p)
    if want is not None and kind != want:
        if p in SHARED:
            print("  measured, not expected (shared, as measured in row 0):", p, kind)
        else:
            problems.append(f"S2: {p} is {kind}, the plan says {want}")
dump("baseline-eol.json", eols)
print("baseline-eol.json", len(eols), "paths")


# 3. free names and ids
def grep_lines(pattern, fixed):
    flag = "-F" if fixed else "-E"
    run = subprocess.run(["git", "grep", "--untracked", "-n", flag, "-e", pattern, "--", ".", *GREP_EXCLUDES], capture_output=True)
    if run.returncode not in (0, 1):
        problems.append(f"git grep {pattern!r} exited {run.returncode}")
    return [ln for ln in run.stdout.decode("utf-8", "replace").splitlines() if ln]


HOMES = tuple(p + ":" for p in (rck.eolc.PROPOSAL, "docs/build-plan/11-page-layout.md",
                                "docs/build-plan/10-queue-card-ui.md", "docs/build-plan/06-gui.md"))
OWN = (*OWN_FILES, rck.GROUPING + ":")
PROPOSAL_NAME = pathlib.PurePosixPath(rck.eolc.PROPOSAL).stem
FREE = (
    ("AC-177.", None), ("AC-178.", None), ("AC-180.", None),
    ("queue-toolbar-line", None), ("queue-toolbar-strip", None), ("--color-queue-strip", None),
    ("TOOLBAR_START", re.compile(r"\bTOOLBAR_START\b")), ("BOOT_USER_WINS", re.compile(r"\bBOOT_USER_WINS\b")),
)
for name, whole in FREE:
    hits = grep_lines(name, True)
    foreign, notes = [], []
    for ln in hits:
        if ln.startswith((*OWN, *HOMES)):
            continue
        path, _, rest = ln.partition(":")
        text = rest.partition(":")[2].replace(PROPOSAL_NAME, "")
        if (whole.search(text) if whole else name in text):
            foreign.append(ln)
        else:
            notes.append(ln)
    for ln in notes:
        why = "a longer word" if whole else "the proposal's file name"
        print(f"  free name {name!r} note ({why}, not a use):", ln[:160])
    print(f"free name {name!r}: {len(hits) - len(foreign) - len(notes)} hit(s) in this session's files and homes, "
          f"{len(notes)} note(s), foreign {[ln[:140] for ln in foreign] or 'none'}")
    if foreign:
        problems.append(f"S2: {name} is already used outside this session's files")
D_ID = re.compile(r"D-(16[6-9][0-9])\b")
RANGE_END = re.compile(r"(?:\bto |\.\.|–|-)D-(16[6-9][0-9])\b")
# A use is a definition: a decision-log "id: D-16xx" entry or a "### D-16xx" heading. Any other
# line names a reserved id in passing, such as a review or a later reflection citing it.
DEFINES = re.compile(r"(?:\bid:\s*|^#+\s*)D-(16[6-9][0-9])\b")
used, notes, own_ids = [], [], set()
for ln in grep_lines(D_ID.pattern, False):
    text = ln.split(":", 2)[-1]
    if ln.startswith(OWN):
        own_ids.update(int(x) for x in DEFINES.findall(text.strip()))
        continue
    if SLUG in text or not DEFINES.search(text.strip()) or len(D_ID.findall(text)) <= len(RANGE_END.findall(text)):
        notes.append(ln)
    else:
        used.append(ln)
for ln in notes:
    print("  D-1660..D-1699 cited in passing (not a use):", ln[:160])
print("D-1660..D-1699 defined outside this session's files:", [ln[:140] for ln in used] or "none")
if used:
    problems.append("S2: D-1660 to D-1699 are defined outside this session's files")
first_free = next(n for n in range(1660, 1700) if n not in own_ids)
print(f"D-1660..D-1699 defined in this session's files: {sorted(own_ids)}; first unused D-{first_free}")
if first_free != 1674:
    problems.append(f"S2: the first unused id is D-{first_free}, not D-1674")

# 4. the anchors of §Goal, by text, each the expected number of times
ANCHORS = (
    (rck.DOWNLOADER, '<div className="min-h-6 max-w-[var(--layout-page-max-width)]" hidden={!addStatus && !error}>', 1),
    (rck.DOWNLOADER, '<p data-testid="add-status" className="text-fg-muted">', 1),
    (rck.DOWNLOADER, '<p data-testid="add-status" hidden />', 1),
    (rck.DOWNLOADER, '<p data-testid="error-banner" className="text-error" role="alert">', 1),
    (rck.DOWNLOADER, '<p data-testid="error-banner" hidden className="text-error" />', 1),
    (rck.DOWNLOADER, 'data-testid="quality-select"', 1),
    (rck.DOWNLOADER, 'testId="add-advanced-toggle"', 1),
    (rck.DOWNLOADER, "</form>", 1),
    (rck.TOOLBAR, '<div className="relative inline-flex self-start ml-auto" ref={containerRef}>', 1),
    (rck.HEADER_ROW, "actions={<QueueToolbar", 1),
    (rck.STYLES, rck.DARK_OPEN, 1),
    (rck.STYLES, rck.LIGHT_OPEN, 1),
    (rck.STYLES, "--color-error: #ff5555;", 1),
    (rck.STYLES, "--color-error: #dc2626;", 1),
    (rck.STYLES, ".emphasis-frame {", 1),
    ("ui/src/renderer/src/components/help/HelpCard.tsx", "text-muted", 3),
    ("ui/src/renderer/src/lib/theme.ts", "applyDocumentTheme(resolveUiTheme(data?.theme))", 1),
    (rck.BEHAVIOR, rck.PREV_END, 1),
    (rck.QUEUE_SPECS[0], rck.AC52_OLD, 1),
    (rck.QUEUE_SPECS[1], rck.AC52_OLD, 1),
    (rck.GAP, "form?.nextElementSibling", 1),
)
for path, text, want in ANCHORS:
    n = pathlib.Path(path).read_bytes().decode("utf-8").count(text)
    print(f"anchor {path}: {text!r} found {n} time(s), want {want}")
    if n != want:
        problems.append(f"S2: anchor {text!r} in {path} found {n} time(s), not {want}")
behavior = pathlib.Path(rck.BEHAVIOR).read_bytes().decode("utf-8").splitlines()
end = next((i for i, ln in enumerate(behavior) if ln.strip() == rck.PREV_END), None)
after = behavior[end + 1] if end is not None and end + 1 < len(behavior) else None
print(f"anchor {rck.BEHAVIOR}: the MEU-172 end marker at line {None if end is None else end + 1}, followed by {after!r}")
if after != "})":
    problems.append("S2: the MEU-172 end marker is not followed by the describe's `})`")

for p in PLAN_FILES:
    print("plan file", p, sha(p)[:16])
for p in problems:
    print("PROBLEM:", p)
print(f"baseline record: {len(problems)} problem(s)")
sys.exit(1 if problems else 0)
'@

Set-Content -Path "$receipts/baseline-record.py" -Value $record -Encoding utf8

& rtk proxy uv run --no-sync python "$receipts/baseline-record.py"
$code = $LASTEXITCODE
Write-Output ("baseline step record exit={0}" -f $code)
if ($code -ne 0) { exit $code }

# 5. one host-load sample (recorded, not fatal in row 0)
& rtk proxy uv run --no-sync python "$plan/host-wait.py"
$hw = $LASTEXITCODE
Write-Output ("baseline step host-load exit={0} (recorded, not fatal in row 0)" -f $hw)
}

# 6. selftests and ruff on the plan's Python
$py = @('uv', 'run', '--no-sync', 'python')
$snapSelftest = Join-Path $tmp ("qtt-snapshot-selftest-{0}" -f [DateTime]::UtcNow.Ticks)
$selftests = @(
    @("$plan/row-check.py", '--selftest'),
    @("$plan/remote-check.py", '--selftest'),
    @("$plan/fixture-edit.py", '--selftest'),
    @("$plan/red-check.py", '--selftest'),
    @("$plan/eol-check.py", '--selftest'),
    @("$plan/identity.py", '--selftest'),
    @("$plan/host-wait.py", '--selftest'),
    @("$plan/load-run.py", '--selftest'),
    @("$plan/snapshot-commit.py", '--selftest', $snapSelftest)
)
# issue-resolve.py and crlf.py have no --selftest, in their sources as here; ruff below covers them.
foreach ($s in $selftests) {
    $name = [IO.Path]::GetFileNameWithoutExtension($s[0])
    $argv = $py + $s
    & rtk proxy @argv *> "$receipts/qtt-selftest-$name.txt"
    $code = $LASTEXITCODE
    Get-Content "$receipts/qtt-selftest-$name.txt" -Tail 1
    Write-Output ("baseline step selftest-{0} exit={1}" -f $name, $code)
    if ($code -ne 0) { exit $code }
}
$planPy = @(Get-ChildItem -Path $plan -Filter '*.py' | Sort-Object Name | ForEach-Object { "$plan/$($_.Name)" })
& rtk proxy uv run --no-sync ruff format --check @planPy
$code = $LASTEXITCODE
Write-Output ("baseline step ruff-format exit={0}" -f $code)
if ($code -ne 0) { exit $code }
& rtk proxy uv run --no-sync ruff check @planPy
$code = $LASTEXITCODE
Write-Output ("baseline step ruff-check exit={0}" -f $code)
if ($code -ne 0) { exit $code }
Write-Output 'baseline: all steps exit 0'
exit 0
