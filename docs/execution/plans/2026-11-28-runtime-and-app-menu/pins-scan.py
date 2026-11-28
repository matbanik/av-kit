"""Session 107 §Test pins scan (task row 0 and the --check rows; implementation-plan.md §Test pins).

A copy of Session 106's (2026-11-26-app-auto-update/pins-scan.py), with this plan's files and
names. Session 106 grew enumerated lists (channels, preload keys, sections) and allowed count
changes; this plan grows no list (the new channel is a push, the new preload key comes before
``pasteCaptureImage``, the channel counts stay 25), so the count rule and the list scan are gone.

With no argument it records, into ``baseline-pins.json`` beside this file, every pinned file with
its SHA-256 and its mode:

* ``unchanged``: the §Test pins rows whose "This plan" cell says unchanged (``eol-check.PINS``):
  the file must stay byte-identical;
* ``grows``: the four test files the plan's rows 2 and 6 change (``GROWS``).

``--check`` passes when each ``unchanged`` file is its baseline copy and each ``grows`` file
differs from its baseline copy only by:

* inserted lines that hold a name of this plan (``PLAN_NAMES``) or only brackets, punctuation
  and blanks;
* an inserted block that holds a test title of this plan (``test('AC-175.``, ``AC-176.`` or
  ``AC-179.``): a new test of this plan, its body included;
* a replaced line that holds a name of this plan and keeps every word of the old line in order
  (an import list that gains a name);
* a replaced block whose old lines all stay, in order, among the new ones; the extra lines follow
  the insert rules;
* the named lines (``ALLOW``): ``tests/unit/test_fetch_deno.py:210-215`` (row 2's setup repair;
  the file must still hold ``assert wiring.bundled_deno() is None`` as often as at row 0) and
  ``ui/tests/e2e/settings.test.ts:35`` (row 6's ``AssetRows`` widening; ``type AssetRows`` stays).

Removed lines outside ``ALLOW`` and any other change are S5. ``--selftest`` runs the fixtures.
"""

from __future__ import annotations

import difflib
import hashlib
import importlib.util
import json
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
COPIES = pathlib.Path("C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/baseline-copies")
OUT = HERE / "baseline-pins.json"


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


PINS: dict[str, str] = _load("ram_eol_check_pins", "eol-check.py").PINS
FETCH_DENO = "tests/unit/test_fetch_deno.py"
SETTINGS_E2E = "ui/tests/e2e/settings.test.ts"
CLIPBOARD_E2E = "ui/tests/e2e/copy-system-clipboard.test.ts"
TEST_IDS = "ui/tests/e2e/test-ids.ts"
GROWS = (FETCH_DENO, SETTINGS_E2E, CLIPBOARD_E2E, TEST_IDS)
#: path -> (first, last) baseline line numbers a row may replace, and the text that must stay as
#: often as at row 0.
ALLOW: dict[str, tuple[int, int, str]] = {
    FETCH_DENO: (210, 215, "assert wiring.bundled_deno() is None"),
    SETTINGS_E2E: (35, 35, "type AssetRows"),
}

#: The names this plan adds (§Single-statement contracts, the AC titles, the new ids).
PLAN_NAMES = (
    "AC-175.",
    "AC-176.",
    "AC-179.",
    "test_ac_175_",
    "_REPO_ROOT",
    "fetch_deno_windows.ps1",
    "https://github.com/denoland/deno/releases",
    "DENO_RELEASES_URL",
    "CopyLinkGuidance",
    "deps-js-runtime-guidance",
    "deps-js-runtime-copy-link-btn",
    "DEPS_JS_RUNTIME_GUIDANCE",
    "DEPS_JS_RUNTIME_COPY_LINK_BTN",
    "menu-open-updates",
    "MENU_OPEN_UPDATES",
    "onMenuOpenUpdates",
    "useMenuOpenUpdates",
    "requestOpenUpdates",
    "takeHeldOpenUpdates",
    "installAppMenu",
    "buildAppMenuTemplate",
    "check-for-updates",
    "__AVKIT_E2E_MENU__",
    "aboutCalls",
)
PUNCT = re.compile(r"^[\s\[\]{}(),;:]*$")
WORD = re.compile(r"[A-Za-z0-9_$.-]+")
PLAN_TEST = re.compile(r"""\b(?:test|it)(?:\.\w+)?\(\s*['"`]AC-17[569]\.\d+ """)
FOREIGN_TEST = re.compile(r"""\b(?:test|it)(?:\.\w+)?\(\s*['"`](?!AC-17[569]\.\d+ )""")


def record(root: pathlib.Path = ROOT, out: pathlib.Path = OUT) -> dict:
    files: dict[str, dict] = {}
    for path in sorted({*PINS, *GROWS}):
        p = root / path
        digest = hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "absent"
        files[path] = {"mode": "grows" if path in GROWS else "unchanged", "sha256": digest}
    data = {"files": files}
    out.write_bytes((json.dumps(data, indent=2) + "\n").encode("utf-8"))
    for path, info in files.items():
        print(f"pins-scan {path}: {info['mode']} {info['sha256'][:16]}")
    absent = [p for p, i in files.items() if i["sha256"] == "absent"]
    print(f"pins-scan: recorded {len(files)} file(s), {len(absent)} absent: {absent or 'none'}")
    if absent:
        print("pins-scan: a pinned file is absent at row 0 (S2)")
        raise SystemExit(1)
    return data


def _lines(raw: bytes) -> list[str]:
    return raw.decode("utf-8").replace("\r\n", "\n").split("\n")


def _named(line: str) -> bool:
    return any(n in line for n in PLAN_NAMES)


def _grows(old: str, new: str) -> bool:
    if not _named(new):
        return False
    it = iter(WORD.findall(new))
    return all(w in it for w in WORD.findall(old))


def _subsequence(old: list[str], new: list[str]) -> list[str] | None:
    """The lines of ``new`` that are not ``old`` kept in order, or None when ``old`` is not kept."""
    extra: list[str] = []
    k = 0
    for line in new:
        if k < len(old) and line == old[k]:
            k += 1
        else:
            extra.append(line)
    return extra if k == len(old) else None


def _block_ok(lines: list[str]) -> bool:
    """Inserted lines: each named or punctuation, or the block adds a test of this plan only."""
    if all(_named(x) or PUNCT.match(x) for x in lines):
        return True
    return any(PLAN_TEST.search(x) for x in lines) and not any(
        FOREIGN_TEST.search(x) for x in lines
    )


def diff_problems(path: str, base: bytes, now: bytes, mode: str) -> list[str]:
    if base == now:
        return []
    if mode != "grows":
        return [f"{path}: changed, but the plan keeps it unchanged (must stay byte-identical)"]
    a, b = _lines(base), _lines(now)
    allow = ALLOW.get(path)
    problems: list[str] = []
    ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    for tag, i1, i2, j1, j2 in ops:
        if tag == "equal":
            continue
        if allow:
            lo, hi, _ = allow
            touched = range(i1 + 1, i2 + 1) if i2 > i1 else range(i1 + 1, i1 + 1)
            inside = all(lo <= n <= hi for n in touched) and lo <= i1 + 1 <= hi + 1
            if inside:
                print(f"pins-scan note {path}:{i1 + 1}-{max(i2, i1 + 1)} allowed lines ({tag})")
                continue
        if tag == "insert":
            if not _block_ok(b[j1:j2]):
                for k in range(j1, j2):
                    if not (_named(b[k]) or PUNCT.match(b[k])):
                        problems.append(
                            f"{path}:{k + 1} added line holds no name of this plan: "
                            f"{b[k].strip()[:90]}"
                        )
            continue
        if tag == "delete":
            problems.append(f"{path}:{i1 + 1}-{i2} lines removed")
            continue
        # replace
        if i2 - i1 == j2 - j1 and all(_grows(a[i1 + k], b[j1 + k]) for k in range(i2 - i1)):
            for k in range(i2 - i1):
                print(f"pins-scan note {path}:{i1 + k + 1} grows: {b[j1 + k].strip()[:90]}")
            continue
        extra = _subsequence(a[i1:i2], b[j1:j2])
        if extra is not None and _block_ok(extra):
            print(f"pins-scan note {path}:{i1 + 1}-{i2} kept, {len(extra)} line(s) added")
            continue
        problems.append(f"{path}:{i1 + 1}-{i2} changed beyond the plan's named lines")
    if allow:
        keep = allow[2]
        before = base.decode("utf-8").count(keep)
        after = now.decode("utf-8").count(keep)
        if after != before:
            problems.append(f"{path}: {keep!r} held {before} time(s) at row 0, now {after}")
    return problems


def check(
    root: pathlib.Path = ROOT, copies: pathlib.Path = COPIES, rec: pathlib.Path = OUT
) -> list[str]:
    files = json.loads(rec.read_text(encoding="utf-8"))["files"]
    problems: list[str] = []
    if set(files) != {*PINS, *GROWS}:
        problems.append("baseline-pins.json does not list exactly this plan's pinned files")
    for path, info in sorted(files.items()):
        base_p, now_p = copies / path, root / path
        if not base_p.is_file() or not now_p.is_file():
            problems.append(f"{path}: missing from the baseline copies or the tree")
            continue
        base = base_p.read_bytes()
        if hashlib.sha256(base).hexdigest() != info["sha256"]:
            problems.append(f"{path}: the baseline copy does not match baseline-pins.json")
            continue
        now = now_p.read_bytes()
        got = diff_problems(path, base, now, info["mode"])
        state = "unchanged" if base == now else ("ok" if not got else "S5")
        print(f"pins-scan --check {path}: {info['mode']}, {state}")
        problems += got
    return problems


def selftest() -> int:
    base = (
        "import { A, B } from './x'\r\n"
        "type AssetRows = Record<string, { available: boolean }>\r\n"
        "test('AC-62.1 old', async () => {\r\n"
        "  expect(x).toHaveLength(25)\r\n"
        "})\r\n"
    )
    new_test = (
        "\r\ntest('AC-176.4 the missing runtime row shows the Deno URL and Copy link', () => {\r\n"
        "  await page.goto('/settings')\r\n  expect(row).toBeVisible()\r\n})\r\n"
    )
    cases = [
        ("unchanged passes", "f.ts", base, base, "grows", True),
        ("new plan test passes", "f.ts", base, base + new_test, "grows", True),
        (
            "added named line passes",
            "f.ts",
            base,
            base + "export const DEPS_JS_RUNTIME_GUIDANCE = 'deps-js-runtime-guidance'\r\n",
            "grows",
            True,
        ),
        (
            "import gains a name passes",
            "f.ts",
            base,
            base.replace("{ A, B }", "{ A, B, DEPS_JS_RUNTIME_COPY_LINK_BTN }"),
            "grows",
            True,
        ),
        (
            "foreign test fails",
            "f.ts",
            base,
            base + new_test.replace("AC-176.4", "AC-62.9"),
            "grows",
            False,
        ),
        (
            "plan test beside a foreign test fails",
            "f.ts",
            base,
            base + new_test + new_test.replace("AC-176.4", "AC-62.9"),
            "grows",
            False,
        ),
        ("added foreign line fails", "f.ts", base, base + "const other = 1\r\n", "grows", False),
        ("count change fails", "f.ts", base, base.replace("25", "26"), "grows", False),
        (
            "changed assertion fails",
            "f.ts",
            base,
            base.replace("toHaveLength", "toBe"),
            "grows",
            False,
        ),
        ("removed line fails", "f.ts", base, base.replace("})\r\n", ""), "grows", False),
        ("unchanged mode refuses any change", "f.ts", base, base + new_test, "unchanged", False),
        ("unchanged mode passes identical", "f.ts", base, base, "unchanged", True),
        (
            "settings :35 widened passes",
            SETTINGS_E2E,
            "a\n" * 34 + "type AssetRows = Record<string, X>\n" + "b\n",
            "a\n" * 34 + "type AssetRows = Record<string, X | Y>\n" + "b\n",
            "grows",
            True,
        ),
        (
            "settings :35 dropped fails",
            SETTINGS_E2E,
            "a\n" * 34 + "type AssetRows = Record<string, X>\n" + "b\n",
            "a\n" * 34 + "type Rows = Record<string, X | Y>\n" + "b\n",
            "grows",
            False,
        ),
        (
            "settings :34 changed fails",
            SETTINGS_E2E,
            "a\n" * 34 + "type AssetRows = Record<string, X>\n" + "b\n",
            "a\n" * 33 + "c\n" + "type AssetRows = Record<string, X>\n" + "b\n",
            "grows",
            False,
        ),
    ]
    fetch = "".join(f"line {n}\n" for n in range(1, 209)) + (
        "\n"
        "def test_ac_141_13_bundled_deno_is_none_when_not_frozen(monkeypatch) -> None:\n"
        "    import avkit_api.wiring as wiring\n"
        "\n"
        '    assert hasattr(wiring, "bundled_deno")\n'
        '    monkeypatch.delattr(wiring.sys, "frozen", raising=False)\n'
        "    assert wiring.bundled_deno() is None\n"
        "\n"
        "line 217\n"
    )
    repaired = fetch.replace(
        "(monkeypatch) -> None:\n",
        "(\n    monkeypatch, tmp_path\n) -> None:\n",
    ).replace(
        '    monkeypatch.delattr(wiring.sys, "frozen", raising=False)\n',
        '    monkeypatch.delattr(wiring.sys, "frozen", raising=False)\n'
        '    monkeypatch.setattr(wiring, "_REPO_ROOT", tmp_path, raising=False)\n',
    )
    cases += [
        ("test_fetch_deno 210-215 repair passes", FETCH_DENO, fetch, repaired, "grows", True),
        (
            "test_fetch_deno assertion changed fails",
            FETCH_DENO,
            fetch,
            repaired.replace("is None", "is not None"),
            "grows",
            False,
        ),
        (
            "test_fetch_deno line 217 changed fails",
            FETCH_DENO,
            fetch,
            repaired.replace("line 217", "line 217 changed"),
            "grows",
            False,
        ),
        (
            "test_fetch_deno line 5 changed fails",
            FETCH_DENO,
            fetch,
            repaired.replace("line 5\n", "line five\n"),
            "grows",
            False,
        ),
    ]
    bad = 0
    for name, path, a, b, mode, want in cases:
        got = diff_problems(path, a.encode(), b.encode(), mode)
        ok = (not got) == want
        bad += 0 if ok else 1
        print(f"selftest {'ok ' if ok else 'BAD'} {name}: {got}")
    with tempfile.TemporaryDirectory() as d:
        root, copies = pathlib.Path(d) / "tree", pathlib.Path(d) / "copies"
        for top in (root, copies):
            for path in {*PINS, *GROWS}:
                (top / path).parent.mkdir(parents=True, exist_ok=True)
                (top / path).write_bytes(b"x\n")
        rec = pathlib.Path(d) / "pins.json"
        record(root, rec)
        ok = not check(root, copies, rec)
        (root / next(iter(PINS))).write_bytes(b"x\ny\n")
        ok = ok and len(check(root, copies, rec)) == 1
        bad += 0 if ok else 1
        print(f"selftest {'ok ' if ok else 'BAD'} record then check, then an unchanged pin edited")
    total = len(cases) + 1
    print(f"pins-scan selftest: {total - bad}/{total} ok")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        return selftest()
    if argv == ["--check"]:
        problems = check()
        for p in problems:
            print("PROBLEM:", p)
        print(f"pins-scan --check: {len(problems)} problem(s)")
        return 1 if problems else 0
    if not argv:
        record()
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
