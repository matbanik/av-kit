# Session 105 entry-emphasis-and-advanced baseline (task row 0; implementation-plan.md §Verification Plan 1).
# The shape of Session 106's (docs/execution/plans/2026-11-26-app-auto-update/baseline.ps1, D-1510),
# itself of 2026-11-22-tray-show-and-baseline-fixes/baseline.ps1. Fail-fast. Its steps:
# 0. uv sync --frozen --offline --all-packages;
# 1. the record: HEAD (recorded, never compared with a pinned commit), git status and git
#    worktree list; baseline.sha, baseline-dirty.txt and baseline-dirty-hashes.json (every dirty
#    path outside this scope, by hash);
# 2. baseline-scope.json over §Files Modified (the 14 help images included), the "Read, never
#    changed" files and the register files (each existing path by hash, each new path absent,
#    the shared state files as {"kind": "shared", "sha256": ...}); the row-0 copies under
#    R/baseline-copies (the scope files and the 15 help files); baseline-eol.json;
#    baseline-pins.json (the hash of every §Test pins and "Read, never changed" file);
# 3. the free names: AC-171., AC-172., emphasis-frame, --color-emphasis and the five new test
#    ids only in this session's own files, the proposal, the grouping and 11-page-layout.md (the
#    two homes); D-1500 to D-1539 defined only in this plan folder and the grouping; D-1510 is the
#    first unused id;
# 4. the anchors of §Goal, each found exactly once by text (S2);
# 5. one host-load sample (host-wait.py; recorded, not fatal in row 0);
# 6. every plan-local selftest, then ruff format --check and ruff check on the plan's Python.
# The scope walk drops .mcp.json, mcp-token.txt, .claude.json, .env, .env.*,
# .claude/settings.local.json and .agent/fleet/hub before any stat or read. No Electron starts on
# the dev PC. Run from the repository root in pwsh.
param([switch]$SelftestsOnly)
$ErrorActionPreference = 'Stop'
$root = (git rev-parse --show-toplevel).Trim()
Set-Location $root
$plan = 'docs/execution/plans/2026-11-26-entry-emphasis-and-advanced'
$receipts = 'C:/Temp/av-kit/2026-11-26-entry-emphasis-and-advanced'
Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:RECEIPTS_DIR = 'C:/Temp/av-kit'
# Undated on purpose: a dated TEMP folder is the ancestor that TOOLING-PLAN-SLUG-ANCESTOR-MATCH reads.
$tmp = 'C:\Temp\av-kit\s105-tmp'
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

SLUG = "2026-11-26-entry-emphasis-and-advanced"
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


rck = load("eea_row_check", "row-check.py")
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


HOMES = ("docs/proposals/2026-11-26-entry-emphasis-and-advanced-mockup.html:", "docs/build-plan/11-page-layout.md:")
OWN = (*OWN_FILES, rck.GROUPING + ":")
FREE = ("AC-171.", "AC-172.", "emphasis-frame", "--color-emphasis", *(v for _, v in rck.IDS_APPENDED))
for name in FREE:
    hits = grep_lines(name, True)
    foreign = [ln for ln in hits if not ln.startswith((*OWN, *HOMES))]
    print(f"free name {name!r}: {len(hits) - len(foreign)} hit(s) in this session's files and homes, foreign {[ln[:140] for ln in foreign] or 'none'}")
    if foreign:
        problems.append(f"S2: {name} is already used outside this session's files")
D_ID = re.compile(r"D-(15[0-3][0-9])\b")
RANGE_END = re.compile(r"(?:\bto |\.\.|–|-)D-(15[0-3][0-9])\b")
# A use is a definition: a decision-log "id: D-15xx" entry or a "### D-15xx" heading. Any other
# line names a reserved id in passing, such as a review or a later reflection citing it.
DEFINES = re.compile(r"(?:\bid:\s*|^#+\s*)D-(15[0-3][0-9])\b")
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
    print("  D-1500..D-1539 cited in passing (not a use):", ln[:160])
print("D-1500..D-1539 defined outside this session's files:", [ln[:140] for ln in used] or "none")
if used:
    problems.append("S2: D-1500 to D-1539 are defined outside this session's files")
first_free = next(n for n in range(1500, 1540) if n not in own_ids)
print(f"D-1500..D-1539 defined in this session's files: {sorted(own_ids)}; first unused D-{first_free}")
if first_free != 1510:
    problems.append(f"S2: the first unused id is D-{first_free}, not D-1510")

# 4. the anchors of §Goal
DOWNLOADER = "ui/src/renderer/src/features/downloader/DownloaderPage.tsx"
ANCHORS = (
    (DOWNLOADER, '<div className="flex flex-wrap items-end gap-2">'),
    (DOWNLOADER, 'testId="add-advanced-toggle"'),
    (DOWNLOADER, '<div className="flex flex-col gap-3 pt-2">'),
    (DOWNLOADER, 'data-testid="cookie-profile"'),
    ("ui/src/renderer/src/features/transcript/TranscriptPage.tsx", '<div className="flex flex-wrap items-center gap-2">'),
    ("ui/src/renderer/src/components/help/HelpCard.tsx",
     '<section data-testid="help-card" className="border border-border rounded-md p-3 mb-4">'),
    (rck.STYLES, "@theme {"),
    (rck.STYLES, ":root:not(.dark) {"),
    (rck.STYLES, ".outline-btn:hover"),
    (rck.BEHAVIOR, "describe('MEU-46 DownloaderPage queue surface', () => {"),
)
for path, text in ANCHORS:
    n = pathlib.Path(path).read_bytes().decode("utf-8").count(text)
    print(f"anchor {path}: {text!r} found {n} time(s)")
    if n != 1:
        problems.append(f"S2: anchor {text!r} in {path} found {n} time(s), not once")
behavior = pathlib.Path(rck.BEHAVIOR).read_bytes().decode("utf-8").splitlines()
start = next((i for i, ln in enumerate(behavior) if rck.DESCRIBE in ln), None)
closer = next((i for i in range(start + 1, len(behavior)) if behavior[i] == "})"), None) if start is not None else None
print(f"anchor {rck.BEHAVIOR}: the MEU-46 describe opens at line {None if start is None else start + 1}, its `}})` at line {None if closer is None else closer + 1}")
if closer is None:
    problems.append("S2: the line that closes the MEU-46 describe is not found")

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
$snapSelftest = Join-Path $tmp ("eea-snapshot-selftest-{0}" -f [DateTime]::UtcNow.Ticks)
$selftests = @(
    @("$plan/row-check.py", '--selftest'),
    @("$plan/remote-check.py", '--selftest'),
    @("$plan/red-check.py", '--selftest'),
    @("$plan/eol-check.py", '--selftest'),
    @("$plan/identity.py", '--selftest'),
    @("$plan/host-wait.py", '--selftest'),
    @("$plan/snapshot-commit.py", '--selftest', $snapSelftest)
)
# issue-resolve.py, crlf.py and load-run.py have no --selftest, in their sources as here;
# ruff below covers them.
foreach ($s in $selftests) {
    $name = [IO.Path]::GetFileNameWithoutExtension($s[0])
    $argv = $py + $s
    & rtk proxy @argv *> "$receipts/eea-selftest-$name.txt"
    $code = $LASTEXITCODE
    Get-Content "$receipts/eea-selftest-$name.txt" -Tail 1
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
