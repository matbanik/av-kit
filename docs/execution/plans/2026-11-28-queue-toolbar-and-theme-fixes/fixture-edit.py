"""Session 108 fixture edit (task row 3; implementation-plan.md §MEU-178 item 3, D-1668).

Rewrites only the ``header`` string of ``ui/tests/unit/fixtures/queue-slot-baseline.json`` (CRLF),
by bytes. The toolbar root ``<div class=\\"relative inline-flex self-start ml-auto\\">...</div>``
must be found exactly once, as the last child of the header root. It moves to just after the
root's open tag, wrapped in
``<div data-testid=\\"queue-toolbar-line\\" class=\\"queue-toolbar-strip basis-full\\">...</div>``,
with its own class ``relative inline-flex self-start``. No other byte changes; the other three
keys stay byte-identical (checked through ``json.loads`` as well).

    uv run --no-sync python <PLAN>/fixture-edit.py --out R/qtt-fixture-expected.json
    uv run --no-sync python <PLAN>/fixture-edit.py --check     # print the edit; write nothing
    uv run --no-sync python <PLAN>/fixture-edit.py --selftest  # on a temp copy of the fixture

Only ``--out`` writes the fixture, and only when the fixture still holds its row-0 bytes
(``R/baseline-copies``); a fixture that already holds the edited bytes is reported and left as
it is. ``--out`` also writes the record (the sha256 before and after and the two header
strings) that ``row-check.py fixture`` and ``red-unchanged`` read with the fixture itself.
``row-check.py fixture`` imports ``transform``.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = "2026-11-28-queue-toolbar-and-theme-fixes"
RECEIPTS = pathlib.Path("C:/Temp/av-kit") / SLUG
FIXTURE = "ui/tests/unit/fixtures/queue-slot-baseline.json"
KEYS = ("pending", "doneWithMenu", "inFlight", "header")

HEADER_KEY = b'  "header": "'
ROOT_OPEN = (
    b'<div data-testid=\\"queue-header-row\\" '
    b'class=\\"flex flex-wrap items-center gap-x-4 gap-y-2\\">'
)
TOOLBAR_OPEN = b'<div class=\\"relative inline-flex self-start ml-auto\\">'
TOOLBAR_OPEN_NEW = b'<div class=\\"relative inline-flex self-start\\">'
LINE_OPEN = b'<div data-testid=\\"queue-toolbar-line\\" class=\\"queue-toolbar-strip basis-full\\">'
DIV_CLOSE = b"</div>"


class Refusal(Exception):
    pass


def _header_span(raw: bytes) -> tuple[int, int]:
    """The byte span of the header value (between its quotes)."""
    if raw.count(HEADER_KEY) != 1:
        raise Refusal(f'the "header" key line appears {raw.count(HEADER_KEY)} time(s), not once')
    start = raw.index(HEADER_KEY) + len(HEADER_KEY)
    i = start
    while True:
        j = raw.index(b'"', i)
        backslashes = 0
        k = j - 1
        while raw[k] == 0x5C:
            backslashes += 1
            k -= 1
        if backslashes % 2 == 0:
            return start, j
        i = j + 1


def _matching_close(text: bytes, open_at: int) -> int:
    """The index just past the ``</div>`` that closes the ``<div`` at ``open_at``."""
    depth = 0
    i = open_at
    while i < len(text):
        if text.startswith(b"<div", i) and text[i + 4 : i + 5] in (b" ", b">"):
            depth += 1
            i += 4
        elif text.startswith(DIV_CLOSE, i):
            depth -= 1
            i += len(DIV_CLOSE)
            if depth == 0:
                return i
        else:
            i += 1
    raise Refusal("the toolbar root's closing </div> is not found")


def transform(raw: bytes) -> bytes:
    """The fixture with the header edited; raises Refusal when the bytes are not as planned."""
    start, end = _header_span(raw)
    header = raw[start:end]
    if not header.startswith(ROOT_OPEN):
        raise Refusal("the header does not start with the queue-header-row root open tag")
    if header.count(TOOLBAR_OPEN) != 1:
        raise Refusal(f"the toolbar root appears {header.count(TOOLBAR_OPEN)} time(s), not once")
    if LINE_OPEN in header or b"queue-toolbar-line" in header:
        raise Refusal("the header already holds the toolbar line")
    t_open = header.index(TOOLBAR_OPEN)
    t_close = _matching_close(header, t_open)
    if header[t_close:] != DIV_CLOSE:
        raise Refusal("the toolbar root is not the last child of the header root")
    if _matching_close(header, 0) != len(header):
        raise Refusal("the header root does not close at the end of the header string")
    toolbar = TOOLBAR_OPEN_NEW + header[t_open + len(TOOLBAR_OPEN) : t_close]
    rest = header[len(ROOT_OPEN) : t_open]
    new_header = ROOT_OPEN + LINE_OPEN + toolbar + DIV_CLOSE + rest + DIV_CLOSE
    out = raw[:start] + new_header + raw[end:]
    _verify(raw, out)
    return out


def _verify(before: bytes, after: bytes) -> None:
    a = json.loads(before.decode("utf-8"))
    b = json.loads(after.decode("utf-8"))
    if list(a) != list(KEYS) or list(b) != list(KEYS):
        raise Refusal(f"the keys are {list(a)} and {list(b)}, not {list(KEYS)}")
    for key in KEYS[:-1]:
        if a[key] != b[key]:
            raise Refusal(f"the {key} string changed")
    root_open = ROOT_OPEN.replace(b"\\", b"").decode()
    line_open = LINE_OPEN.replace(b"\\", b"").decode()
    t_old = TOOLBAR_OPEN.replace(b"\\", b"").decode()
    t_new = TOOLBAR_OPEN_NEW.replace(b"\\", b"").decode()
    h_old, h_new = a["header"], b["header"]
    i = h_old.index(t_old)
    toolbar_old = h_old[i : -len("</div>")]
    want = (
        root_open
        + line_open
        + t_new
        + toolbar_old[len(t_old) :]
        + "</div>"
        + h_old[len(root_open) : i]
        + "</div>"
    )
    if h_new != want:
        raise Refusal("the parsed header is not the planned move")
    if "ml-auto" in h_new:
        raise Refusal("the edited header still holds ml-auto")
    if before.count(b"\r\n") != after.count(b"\r\n") or after.count(b"\n") != after.count(b"\r\n"):
        raise Refusal("the line endings changed")


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _header(raw: bytes) -> str:
    return json.loads(raw.decode("utf-8"))["header"]


def record(before: bytes, after: bytes) -> dict[str, str]:
    return {
        "fixture": FIXTURE,
        "before_sha256": _sha(before),
        "after_sha256": _sha(after),
        "header_before": _header(before),
        "header_after": _header(after),
    }


def run(root: pathlib.Path, copies: pathlib.Path, out: pathlib.Path | None) -> int:
    path = root / FIXTURE
    now = path.read_bytes()
    base_p = copies / FIXTURE
    if not base_p.is_file():
        print(f"fixture-edit: no row-0 copy at {base_p}")
        return 1
    base = base_p.read_bytes()
    try:
        want = transform(base)
    except Refusal as exc:
        print(f"fixture-edit: refused: {exc}")
        return 1
    print(f"fixture-edit: row-0 sha256 {_sha(base)}")
    print(f"fixture-edit: edited sha256 {_sha(want)} ({len(base)} -> {len(want)} bytes)")
    if now == want:
        state = "already edited"
    elif now == base:
        state = "row-0 bytes"
    else:
        print("fixture-edit: refused: the fixture is neither its row-0 bytes nor the edited bytes")
        return 1
    print(f"fixture-edit: the fixture now holds its {state}")
    if out is None:
        print("fixture-edit: --check writes nothing")
        return 0
    if now == base:
        path.write_bytes(want)
        print(f"fixture-edit: wrote {FIXTURE}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(record(base, want), indent=2, ensure_ascii=False) + "\n").encode())
    print(f"fixture-edit: recorded {out}")
    return 0


def source_bytes() -> bytes:
    """The row-0 copy when the baseline made one (row 3 edits the live fixture), else the file."""
    copy = RECEIPTS / "baseline-copies" / FIXTURE
    return (copy if copy.is_file() else ROOT / FIXTURE).read_bytes()


def selftest() -> int:
    real = source_bytes()
    live = (ROOT / FIXTURE).read_bytes()
    fails: list[str] = []
    with tempfile.TemporaryDirectory() as d:
        tmp = pathlib.Path(d)

        def case(name: str, raw: bytes, want_ok: bool) -> None:
            try:
                transform(raw)
                ok = True
                why = ""
            except Refusal as exc:
                ok, why = False, f" -- {exc}"
            good = ok == want_ok
            print(
                f"selftest {'ok ' if good else 'BAD'} {name}: {'edited' if ok else 'refused'}{why}"
            )
            if not good:
                fails.append(name)

        case("the fixture edits", real, True)
        edited = transform(real)
        case("an edited fixture is refused", edited, False)
        case("no toolbar root is refused", real.replace(b"ml-auto", b"mr-auto"), False)
        two = real.replace(TOOLBAR_OPEN, TOOLBAR_OPEN + b"</div>" + TOOLBAR_OPEN, 1)
        case("a doubled toolbar root is refused", two, False)
        moved = real.replace(ROOT_OPEN, ROOT_OPEN + b"<div>x</div>", 1).replace(
            b'</div></div></div>"\r\n}', b'</div></div><span></span></div>"\r\n}', 1
        )
        case("a toolbar root that is not last is refused", moved, False)
        key = b'"pending": "<div class=\\"flex'
        case("the edit keeps the other keys", real.replace(key, key + b" x", 1), True)
        h = json.loads(edited)["header"]
        checks = {
            "the line wrapper follows the root open tag": h.startswith(
                '<div data-testid="queue-header-row" class="flex flex-wrap items-center gap-x-4 '
                'gap-y-2"><div data-testid="queue-toolbar-line" class="queue-toolbar-strip '
                'basis-full"><div class="relative inline-flex self-start">'
            ),
            "no ml-auto is left": "ml-auto" not in h,
            "the selection header follows the line": '</div></div><div class="flex items-center '
            'gap-2 px-1 py-1.5 text-sm text-fg-muted" data-testid="queue-selection-header"' in h,
            "the header ends with the processor chip and the root close": h.endswith(
                "</span></span></div>"
            ),
            "CRLF kept": edited.count(b"\r\n") == real.count(b"\r\n") == 6,
            "only the header line changed": edited.split(b"\r\n")[:4] == real.split(b"\r\n")[:4]
            and edited.split(b"\r\n")[5:] == real.split(b"\r\n")[5:],
        }
        for name, ok in checks.items():
            print(f"selftest {'ok ' if ok else 'BAD'} {name}")
            if not ok:
                fails.append(name)
        # run(): writes only the temp copy, only with --out, only from the row-0 bytes. Both temp
        # copies start from the row-0 bytes, not the live fixture, which row 3 edits (D-1689).
        root, copies = tmp / "root", tmp / "copies"
        for base in (root, copies):
            (base / FIXTURE).parent.mkdir(parents=True, exist_ok=True)
            (base / FIXTURE).write_bytes(real)
        steps = (
            ("--check writes nothing", None, real),
            ("--out writes the edit", tmp / "rec.json", edited),
            ("--out again leaves it", tmp / "rec2.json", edited),
        )
        for name, out, want in steps:
            ok = run(root, copies, out) == 0
            good = ok and (root / FIXTURE).read_bytes() == want
            print(f"selftest {'ok ' if good else 'BAD'} run: {name}")
            if not good:
                fails.append(name)
        rec = json.loads((tmp / "rec.json").read_text(encoding="utf-8"))
        if rec["after_sha256"] != _sha(edited):
            fails.append("record sha")
        (root / FIXTURE).write_bytes(real + b" ")
        third = run(root, copies, tmp / "rec3.json") == 1 and not (tmp / "rec3.json").exists()
        print(f"selftest {'ok ' if third else 'BAD'} run: a third state is refused")
        if not third:
            fails.append("run: a third state is refused")
    if (ROOT / FIXTURE).read_bytes() != live:
        fails.append("the real fixture changed")
    print(f"fixture-edit selftest: {len(fails)} failure(s) {fails}")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        return selftest()
    if argv == ["--check"]:
        return run(ROOT, RECEIPTS / "baseline-copies", None)
    if len(argv) == 2 and argv[0] == "--out":
        return run(ROOT, RECEIPTS / "baseline-copies", pathlib.Path(argv[1]))
    print("usage: fixture-edit.py --out FILE | --check | --selftest")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
