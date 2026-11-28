"""MEU-175: a source run finds the repo's Deno (`DEV_DENO_FALLBACK`, `RUNTIME_ORDER_UNCHANGED`).

Every test points `wiring._REPO_ROOT` at a `tmp_path` tree, so no test sees this machine's
`packaging/deno-win64/deno.exe`, and `shutil.which` is patched on its module, so no test sees a
Deno on this machine's `PATH`. Each test holds its positive and its negative in one function, and
every failure is an assertion (red-check).
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

import avkit_api.wiring as wiring
from avkit_infra.youtube.js_runtime import JsRuntimeLocator

REPO_COPY = ("packaging", "deno-win64", "deno.exe")
DENO_STEP = "pwsh tools/fetch_deno_windows.ps1"


def _repo_copy(root: Path) -> Path:
    path = root.joinpath(*REPO_COPY)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"MZ")
    return path


def _unfrozen(monkeypatch: pytest.MonkeyPatch, root: Path) -> None:
    monkeypatch.delattr(wiring.sys, "frozen", raising=False)
    monkeypatch.setattr(wiring, "_REPO_ROOT", root, raising=False)


def _frozen_sibling(monkeypatch: pytest.MonkeyPatch, install: Path) -> Path:
    exe = install / "resources" / "avkit-backend" / "avkit-backend.exe"
    exe.parent.mkdir(parents=True)
    exe.write_bytes(b"MZ")
    monkeypatch.setattr(wiring.sys, "frozen", True, raising=False)
    monkeypatch.setattr(wiring.sys, "executable", str(exe))
    return (install / "resources" / "deno" / "deno.exe").resolve()


def test_ac_175_1_unfrozen_returns_the_repo_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "repo"
    copy = _repo_copy(root)
    _unfrozen(monkeypatch, root)
    assert wiring.bundled_deno() == copy

    copy.unlink()
    assert wiring.bundled_deno() is None, "an absent repo copy must give None"

    copy.mkdir()
    assert wiring.bundled_deno() is None, "a directory named deno.exe must give None"


def test_ac_175_2_repo_root_comes_from_the_package_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert hasattr(wiring, "_REPO_ROOT"), "wiring has no _REPO_ROOT"
    real_root = getattr(wiring, "_REPO_ROOT")
    assert real_root == Path(wiring.__file__).resolve().parents[4]
    assert (real_root / "pyproject.toml").is_file()
    assert (real_root / "packages").is_dir()

    root = tmp_path / "repo"
    copy = _repo_copy(root)
    cwd = tmp_path / "elsewhere"
    cwd_copy = _repo_copy(cwd)
    _unfrozen(monkeypatch, root)
    monkeypatch.chdir(cwd)
    found = wiring.bundled_deno()
    assert found == copy
    assert found != cwd_copy, "the working directory's copy must never be returned"


def test_ac_175_3_frozen_keeps_the_sibling(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = tmp_path / "repo"
    copy = _repo_copy(root)
    _unfrozen(monkeypatch, root)
    # Control: the same tree, unfrozen, gives the repo copy, so the frozen check below is live.
    assert wiring.bundled_deno() == copy

    sibling = _frozen_sibling(monkeypatch, tmp_path / "install")
    found = wiring.bundled_deno()
    assert found == sibling
    assert found != copy, "the repo copy must never be returned when frozen"


def test_ac_175_4_order_setting_bundled_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "repo"
    copy = _repo_copy(root)
    on_path = tmp_path / "bin" / "deno.exe"
    on_path.parent.mkdir()
    on_path.write_bytes(b"MZ")
    chosen = tmp_path / "chosen" / "deno.exe"
    chosen.parent.mkdir()
    chosen.write_bytes(b"MZ")
    which: dict[str, str | None] = {"deno": str(on_path)}
    monkeypatch.setattr(shutil, "which", lambda name, *a, **k: which.get(name))
    _unfrozen(monkeypatch, root)

    found = JsRuntimeLocator(lambda: str(chosen), wiring.bundled_deno()).resolve()
    assert found is not None
    assert (found.source, found.path) == ("setting", chosen)

    found = JsRuntimeLocator(lambda: None, wiring.bundled_deno()).resolve()
    assert found is not None
    assert (found.source, found.path) == ("bundled", copy), "the repo copy must beat PATH"

    copy.unlink()
    found = JsRuntimeLocator(lambda: None, wiring.bundled_deno()).resolve()
    assert found is not None
    assert (found.source, found.path) == ("path", on_path)

    which["deno"] = None
    assert JsRuntimeLocator(lambda: None, wiring.bundled_deno()).resolve() is None


def _build_from_source_block(readme: str) -> list[str]:
    """The command lines of the first fenced block under `## Build from source`."""
    lines = readme.splitlines()
    try:
        start = lines.index("## Build from source")
    except ValueError:
        return []
    block: list[str] = []
    inside = False
    for line in lines[start + 1 :]:
        if line.startswith("## "):
            break
        if line.startswith("```"):
            if inside:
                break
            inside = True
            continue
        if inside:
            block.append(line.strip())
    return block


def _lists_deno_step(readme: str) -> bool:
    """True when the block runs the Deno step after `uv sync --all-packages` and before `cd ui`."""
    block = _build_from_source_block(readme)
    needed = ("uv sync --all-packages", DENO_STEP, "cd ui")
    if not all(step in block for step in needed):
        return False
    sync, deno, ui = (block.index(step) for step in needed)
    return sync < deno < ui


def test_ac_175_6_readme_lists_the_deno_step() -> None:
    fence = "```"
    without = f"## Build from source\n\n{fence}powershell\nuv sync --all-packages\ncd ui\n{fence}\n"
    assert not _lists_deno_step(without), "the helper must refuse a text without the step"
    late = without.replace("cd ui\n", f"cd ui\n{DENO_STEP}\n")
    assert not _lists_deno_step(late), "the helper must refuse the step after cd ui"
    good = without.replace("cd ui\n", f"{DENO_STEP}\ncd ui\n")
    assert _lists_deno_step(good)

    readme = (Path(wiring.__file__).resolve().parents[4] / "README.md").read_text(encoding="utf-8")
    assert _build_from_source_block(readme), "README.md has no Build from source block"
    assert _lists_deno_step(readme), f"README.md §Build from source lacks `{DENO_STEP}`"
