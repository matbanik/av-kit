---
date: "2026-11-28"
project: "2026-11-28-runtime-and-app-menu"
meu: "MEU-175"
status: "complete"
action_required: "VALIDATE_AND_APPROVE"
template_version: "2.2"
verbosity: "standard"
plan_source: "docs/execution/plans/2026-11-28-runtime-and-app-menu/implementation-plan.md"
build_plan_section: "docs/build-plan/02-infrastructure.md §Dev JS runtime (residual) (MEU-175, matrix 2.13)"
agent: "claude-code-local (Claude Opus 5.5)"
reviewer: "codex (H1-7 execution review)"
predecessor: "2026-11-26-entry-emphasis-and-advanced-MEU-172-handoff.md"
---

# Handoff: 2026-11-28-runtime-and-app-menu-MEU-175-handoff

> **Status**: `complete`
> **Action Required**: `VALIDATE_AND_APPROVE`

---

## Scope

**MEU**: MEU-175 `infra-dev-js-runtime` (phase 2, matrix 2.13), from `DEV-APP-NO-JS-RUNTIME` (grouping D-1601), grouped as Session 107 with MEU-176 and MEU-179 (D-1610). This handoff is the first of three: MEU-175 → [MEU-176](2026-11-28-runtime-and-app-menu-MEU-176-handoff.md) → [MEU-179](2026-11-28-runtime-and-app-menu-MEU-179-handoff.md). It also carries the session's shared records: the gate, the departures and the execution decisions.
**Build Plan Section**: `docs/build-plan/02-infrastructure.md` §Dev JS runtime (residual), with its `Delivered (Session 107)` note (row 10).
**Predecessor**: [2026-11-26-entry-emphasis-and-advanced-MEU-172-handoff.md](2026-11-26-entry-emphasis-and-advanced-MEU-172-handoff.md). Session 107 ran from `b4d11f3` (`baseline.sha`), and `HEAD` did not move.

- **`DEV_DENO_FALLBACK`.** When the backend is not frozen, `wiring.bundled_deno()` returns `<repo>/packaging/deno-win64/deno.exe` if that path is a file, else `None`. The repo is `_REPO_ROOT = Path(__file__).resolve().parents[4]`, a module constant found from the package file, never from the working directory. The frozen branch is unchanged.
- **`RUNTIME_ORDER_UNCHANGED` (D-1620).** `JsRuntimeLocator` and its order (setting, bundled, `PATH`) are unchanged. The repo copy enters as the `bundled` argument, so it reports `source: "bundled"` with its own path. The API model, the OpenAPI document and the UI type are unchanged.
- **`DEV_RUNTIME_GUIDANCE` (D-1621).** The missing runtime row adds "In a source checkout, run tools/fetch_deno_windows.ps1." after its two sentences (built with MEU-176's Green, row 7, because it is the same row). README §Build from source lists `pwsh tools/fetch_deno_windows.ps1` after `uv sync --all-packages`.
- **`NO_NEW_FAILURE_TEXT` (D-1622).** A failed extraction keeps today's error text; `adapter.py` and `download.py` are unchanged.
- **Records.** MEU-175 is `ready_for_review`; `DEV-APP-NO-JS-RUNTIME` is resolved; 02 §Dev JS runtime (residual) carries the Delivered note.

**What Mat sees.** Started from a source checkout after `pwsh tools/fetch_deno_windows.ps1`, the dev app finds the repo's Deno by itself: Settings → Dependencies shows the JavaScript runtime as available from the bundled copy, and YouTube downloads work with no setting. If the file is missing, the runtime row says how to get it.

**Mat's manual step.** Browser cookie mode with a real browser profile in the dev app is Mat's check. No agent reads a cookie or a browser profile, so row 3 ran with cookie mode `none` only.

**Plan:** [implementation-plan.md](../../../docs/execution/plans/2026-11-28-runtime-and-app-menu/implementation-plan.md) §Single-statement contracts. **Execution authorization:** `USER_EXPLICIT`, 2026-11-28 ("execute session 107"), under the hand-over of 2026-11-18 ("make the decisions always the recommenations"). The plan review approved loop `ram-plan-2026-11-28-runtime-and-app-menu` at round 1 (`.agent/context/handoffs/2026-11-28-runtime-and-app-menu-plan-critical-review.md`). Receipts named by file name alone are in the session's receipts folder (the `2026-11-28-runtime-and-app-menu` folder under `RECEIPTS_DIR`).

---

## Acceptance Criteria

| AC | Type | Description | Source | Test(s) | Status |
|----|------|-------------|--------|---------|--------|
| AC-175.1 | unit (pytest) | Not frozen and `<root>/packaging/deno-win64/deno.exe` a file: `bundled_deno()` returns that path; absent, or a directory of that name: `None` | Spec: 02 `dev-js-runtime-residual` Fallback row | `tests/unit/test_dev_deno_fallback.py:44` | ✅ |
| AC-175.2 | unit (pytest) | `_REPO_ROOT` is `Path(wiring.__file__).resolve().parents[4]` and holds `pyproject.toml` and `packages/`; the result does not change with the working directory | Spec: 02 Fallback row ("from the package file, not the cwd") | `tests/unit/test_dev_deno_fallback.py:59` | ✅ |
| AC-175.3 | unit (pytest) | Frozen: the sibling `…/deno/deno.exe` is returned even when the repo copy exists | Spec: 02 Fallback row; AC-141.13 | `tests/unit/test_dev_deno_fallback.py:79` | ✅ |
| AC-175.4 | unit (pytest) | Through `JsRuntimeLocator`: a set path wins over the repo copy; with no setting the repo copy resolves as `source == "bundled"`; `PATH` only when neither exists | Spec: 02 Order row (D-540); D-1620 | `tests/unit/test_dev_deno_fallback.py:92` | ✅ |
| AC-175.5 | unit (Vitest) | A missing runtime row shows "In a source checkout, run tools/fetch_deno_windows.ps1." after its two sentences; an available runtime: absent | Spec: 02 Dev guidance row; D-1621 | `ui/tests/unit/settings-runtime-link.test.ts:151` | ✅ |
| AC-175.6 | unit (pytest) | README §Build from source lists `pwsh tools/fetch_deno_windows.ps1` between `uv sync --all-packages` and `cd ui` | Spec: 02 Dev guidance row | `tests/unit/test_dev_deno_fallback.py:156` | ✅ |
| AC-175.7 | script (live) | The dev backend from a clone reports `js_runtime.available` true, `source` `bundled`, a path ending `packaging\deno-win64\deno.exe`, and one no-cookie extraction completes | Spec: 02 Tests row; Mat's report (D-1601) | `dev-backend-check.py` (plan folder), row 3: `ram-row3-live.txt` | ✅ |
| AC-141.13 (cross-ref) | pin | §Test pins: `tests/unit/test_fetch_deno.py:210-215`, unfrozen `bundled_deno()` is `None`. Setup repair only: the test gains `tmp_path` and points `_REPO_ROOT` at it; its `is None` assertion is unchanged (M-7 carve-out, plan step 2) | Local Canon | row 2 `ram-row2-green.txt`; gate `py-tests` | ✅ (pin changed by setup) |
| AC-141.9, AC-74.7 (cross-ref) | pin | §Test pins: `settings-runtime.test.ts:200-219` and `settings-tts-runtime.test.ts:222-302` pass unchanged with the added sentence | Local Canon | gate `pins-scan`, `ui-tests` | ✅ |
| AC-132 (cross-ref) | sibling | AC-132.12 and the channel census are MEU-179's pins (see that handoff) | the plan | see the MEU-179 handoff | cross-ref |
| AC-176, AC-179 (cross-ref) | sibling | This plan's AC-176 and AC-179 criteria belong to MEU-176 and MEU-179; their handoffs carry their evidence, and this handoff claims none of them | the plan | see those handoffs | cross-ref |

<!-- CACHE BOUNDARY -->

---

## Evidence

### FAIL_TO_PASS

Red for AC-175.1 to AC-175.4 and AC-175.6 is row 1 (`ram-row1-red.txt`: `5 failed in 11.67s`; `ram-row1-red-check.txt`: `red-check: 1 receipt(s), runner pytest, 5 required test(s), 0 allowed pass(es) (--allow-pass), 0 expected pass(es) (--expect-pass), 0 step target(s), 0 problem(s)`); Green is row 2 (`ram-row2-green.txt`: `43 passed in 7.30s`). AC-175.5 failed at row 4's Red (`ram-row4-red.txt`: `Tests  4 failed (4)`) and passed at row 7 (`ram-row7-green.txt`: `Tests  67 passed (67)`). AC-175.7 is a live check with no Red.

| Test | Red Output (hash/snippet) | Green Output | File:Line |
|------|---------------------------|--------------|-----------|
| AC-175.1 | `assert None == …/repo/packaging/deno-win64/deno.exe` | Row 2: `43 passed in 7.30s` | `tests/unit/test_dev_deno_fallback.py:44` |
| AC-175.2 | `wiring has no _REPO_ROOT` | Row 2 | `tests/unit/test_dev_deno_fallback.py:59` |
| AC-175.3 | `assert None == …` | Row 2 | `tests/unit/test_dev_deno_fallback.py:79` |
| AC-175.4 | `the repo copy must beat PATH` | Row 2 | `tests/unit/test_dev_deno_fallback.py:92` |
| AC-175.6 | `README.md §Build from source lacks pwsh tools/fetch_deno_windows.ps1` | Row 2 | `tests/unit/test_dev_deno_fallback.py:156` |
| AC-175.5 | `the dev sentence: expected … to contain 'In a source checkout…'` (row 4) | Row 7: `Tests  67 passed (67)` | `ui/tests/unit/settings-runtime-link.test.ts:151` |

The Red files are byte-equal to their records (gate `red-unchanged`); `settings-runtime-link.test.ts` was recorded again as Red row 7r after D-1628's setup repair.

### Live check (row 3, AC-175.7)

`dev-backend-check.py` started the dev backend from the clone with a fresh scratch app-data folder and the default cookie mode `none`. `GET /health/dependencies` returned `js_runtime` `available: true`, `name: deno`, `version: 2.9.8`, `source: bundled`, `solver: true`, with the path `packaging\deno-win64\deno.exe` under the clone (`ram-row3-health.json`). One extraction of the public 19 s video `jNQXAC9IVRw` (360p, audio only) ended `status: Done`, `file_size: 252182` (`ram-row3-job.json`). Last line (`ram-row3-live.txt`): `dev-backend: ok source=bundled path=P:\av-kit\packaging\deno-win64\deno.exe status=completed`. The script's selftest: `dev-backend selftest: 4 case(s), 0 wrong: []` (`ram-row3-selftest.txt`).

### Commands Executed

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-0-baseline", "command": "$env:ELECTRON_RUN_AS_NODE=$null; rtk proxy pwsh -NoProfile -File docs/execution/plans/2026-11-28-runtime-and-app-menu/baseline.ps1 *> C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-baseline.txt (task.md row 0 Validation cell)", "scope": "Row 0: baseline.sha, the baseline scope, pins, line endings and dirty-file records before any edit", "phase": "static", "exit_code": 0, "result": "pass", "tested_state": "HEAD b4d11f3 (baseline.sha), before row 1", "output": "ram-baseline.txt: baseline step ruff-check exit=0; baseline: all steps exit 0"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-1-red-pytest", "command": "rtk proxy uv run pytest tests/unit/test_dev_deno_fallback.py (task.md row 1 Validation cell), then red-check.py; receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-row1-red.txt, ram-row1-red-check.txt, ram-row1-hashes.txt, ram-row1-ruff.txt, ram-row1-format.txt", "scope": "Row 1 Red: AC-175.1 to AC-175.4 and AC-175.6 fail on their assertions before any product edit", "phase": "red", "exit_code": 1, "result": "fail", "tested_state": "HEAD b4d11f3 (baseline.sha) plus rows 0 and 1", "output": "ram-row1-red.txt: 5 failed in 11.67s. ram-row1-red-check.txt: 5 required test(s), 0 problem(s). ram-row1-hashes.txt: red-record row 1: tests/unit/test_dev_deno_fallback.py 9ee4117ea438. ram-row1-ruff.txt: All checks passed!"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-2-green-pytest", "command": "rtk proxy uv run pytest tests/unit/test_dev_deno_fallback.py tests/unit/test_fetch_deno.py tests/integration/test_js_runtime_wiring.py tests/e2e/test_api_js_runtime.py -v, then ruff check, pyright, export_openapi.py --check openapi.committed.json, row-check red-unchanged, pins-scan --check, eol-check, fail-fast (task.md row 2 Validation cell); receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-row2-green.txt, ram-row2-types.txt, ram-row2-ruff.txt, ram-row2-openapi.txt, ram-row2-pins.txt, ram-row2-redhash.txt, ram-row2-eol.txt", "scope": "Row 2 Green: DEV_DENO_FALLBACK, RUNTIME_ORDER_UNCHANGED, README step; the test_fetch_deno.py:210-215 setup repair", "phase": "green", "exit_code": 0, "result": "pass", "tested_state": "HEAD b4d11f3 (baseline.sha) plus rows 0 to 2", "output": "ram-row2-green.txt: 43 passed in 7.30s. ram-row2-types.txt: 0 errors, 0 warnings, 0 informations. ram-row2-ruff.txt: All checks passed!. ram-row2-openapi.txt: no output, exit 0 (the fail-fast cell went on to the later steps). ram-row2-pins.txt: pins-scan --check: 0 problem(s). ram-row2-redhash.txt: row-check red-unchanged: 0 problem(s). ram-row2-eol.txt: eol-check: 58 scope path(s), 0 problem(s)"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-3-dev-backend-live", "command": "rtk proxy uv run python docs/execution/plans/2026-11-28-runtime-and-app-menu/dev-backend-check.py (task.md row 3 Validation cell); receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-row3-live.txt, ram-row3-health.json, ram-row3-job.json, ram-row3-selftest.txt", "scope": "Row 3, AC-175.7: the dev backend from the clone finds the repo Deno as bundled, and one no-cookie extraction completes", "phase": "runtime", "exit_code": 0, "result": "pass", "tested_state": "HEAD b4d11f3 (baseline.sha) plus rows 0 to 3", "output": "ram-row3-live.txt: dev-backend: ok source=bundled path=P:\\av-kit\\packaging\\deno-win64\\deno.exe status=completed. ram-row3-health.json: js_runtime available true, name deno, version 2.9.8, source bundled, solver true. ram-row3-job.json: jNQXAC9IVRw status Done, file_size 252182. ram-row3-selftest.txt: dev-backend selftest: 4 case(s), 0 wrong: []"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-10-canon-records", "command": "canon-edit.py, issue-resolve.py --issue DEV-APP-NO-JS-RUNTIME, meu_status.py update MEU-175 ready_for_review and render, crlf.py and the known-issues render (task.md row 10 Validation cell, run as run-row10.ps1 then run-row10b.ps1); receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-row10-canon.txt, ram-row10-issue.txt, ram-row10-update.txt, ram-row10-render-write.txt, ram-row10-render.txt, ram-row10-issues-render.txt, ram-row10-register.txt, ram-row10-status.txt, ram-row10-status-pending.txt", "scope": "Row 10: the three canon notes and the 06 cell, DEV-APP-NO-JS-RUNTIME resolved, MEU-175 ready_for_review, MEU-176 and MEU-179 pending (rows 6 and 9 [B])", "phase": "static", "exit_code": 0, "result": "pass", "tested_state": "HEAD b4d11f3 (baseline.sha) plus rows 0 to 10", "output": "ram-row10-canon.txt: 02-infrastructure.md 2 edit(s), 06-gui.md 1 edit(s), 07-distribution.md 1 edit(s); row-check canon: 0 problem(s). ram-row10-issue.txt: issue-resolve: 0 problem(s). ram-row10-update.txt: Updated MEU-175 -> ready_for_review. ram-row10-render.txt: drift check passed (180 MEUs). ram-row10-issues-render.txt: Rendered known-issues.md: 42 lines. ram-row10-status.txt: MEU-175 ready_for_review. ram-row10-status-pending.txt: MEU-176 and MEU-179 pending"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-h1-2-session-gate", "command": "$env:ELECTRON_RUN_AS_NODE=$null; rtk proxy pwsh -NoProfile -File docs/execution/plans/2026-11-28-runtime-and-app-menu/session-gate.ps1 (task.md H1-2, run 3); output C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-session-gate.txt, step receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-D6-<step>.txt", "scope": "H1-2 session gate, run 3: identity, 19 static steps, 6 fresh full steps, remote-run-2, identity-after", "phase": "full", "exit_code": 3, "result": "blocked", "tested_state": "b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363", "output": "ram-session-gate.txt: every step exit=0 except 'remote-run-2 stage=full exit=1' (ram-snapshot-9.json not found: no snapshot 9, row 6 is [B]); 'remote-run-2 blocked reason=B-9 exit=1 (S7); the gate continues to identity-after'; 'identity-after stage=identity exit=0'; 'tested_state before=b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363 after=b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363'; 'session-gate: every step exit 0 except remote-run-2, blocked by B-9 (S7)'", "fresh": true, "snapshot": false}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-h1-2-full-stage", "command": "$env:ELECTRON_RUN_AS_NODE=$null; rtk proxy pwsh -NoProfile -File docs/execution/plans/2026-11-28-runtime-and-app-menu/session-gate.ps1 (task.md H1-2, run 3); output C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-session-gate.txt, step receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-D6-<step>.txt — its fresh full stage: ui-tests, py-tests, ui-build, openapi, state-render, issues-render", "scope": "H1-2 run 3, the fresh full stage (D-1630): every full step except remote-run-2, which B-9 blocks", "phase": "full", "exit_code": 0, "result": "pass", "tested_state": "b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363", "output": "ui-tests exit=0: Test Files  169 passed (169); Tests  1827 passed (1827). py-tests exit=0: 3417 passed, 37 warnings in 395.53s (0:06:35). ui-build exit=0: built in 4.40s. openapi exit=0 (no drift output). state-render exit=0: Drift check passed, SSOT loaded (180 MEUs, 12 phases). issues-render exit=0: OK: known-issues.md is up-to-date. identity-before and identity-after both report the tested_state.", "fresh": true, "snapshot": false}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-h1-2-identity-recheck", "command": "uv run python docs/execution/plans/2026-11-28-runtime-and-app-menu/identity.py --state-only > C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-identity-recheck-h1-2.txt", "scope": "H1-2: the D6 state re-derived after the gate", "phase": "static", "exit_code": 0, "result": "pass", "tested_state": "b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363", "output": "ram-identity-recheck-h1-2.txt: b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363 (equal to the gate's before and after)"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-h1-3-render-status", "command": "rtk proxy uv run python tools/meu_status.py render --check > C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-render-check.txt; row-check.py status <MEU> ready_for_review, once per MEU (C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-h13-status-MEU-175.txt, -MEU-176.txt, -MEU-179.txt; joined in C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-h13-status.txt)", "scope": "H1-3: SSOT render and status, split by S7 (MEU-176 and MEU-179 stay pending)", "phase": "static", "exit_code": 0, "result": "pass", "tested_state": "b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363", "output": "ram-render-check.txt: Drift check passed, SSOT loaded (180 MEUs, 12 phases), rendered regions match on-disk content. status MEU-175: ready_for_review; row-check status: 0 problem(s). MEU-176 and MEU-179: 'is pending, not ready_for_review' (exit 1 each), the expected result while rows 6 and 9 are [B]."}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-h1-4-openapi", "command": "rtk proxy uv run python tools/export_openapi.py --check openapi.committed.json > C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-openapi-check.txt", "scope": "H1-4: OpenAPI drift against the final tree (S5, D-1620)", "phase": "static", "exit_code": 0, "result": "pass", "tested_state": "b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363", "output": "ram-openapi-check.txt: no drift output, exit 0"}
```

### Quality Gate Results

H1-2 ran `session-gate.ps1` three times. Run 1 stopped at `py-lint` (E501 in `canon-edit.py`'s generated EDITS) and run 2 at `task-contract` (the B-6 and B-9 `Reason:` lines and B-9's missing record); both were fixed without touching a product or test file (Departures). Run 3 is the gate of record: it ended exit 3 by design under B-9 (`session-gate.ps1:84-123`), with the last line `session-gate: every step exit 0 except remote-run-2, blocked by B-9 (S7)`. Its output is `ram-session-gate.txt` (the H1-2 cell names `ram-gate-h1.txt`), and each step's receipt is `ram-D6-<step>.txt`.

| Step | Stage | Exit | Decisive line |
|------|-------|------|---------------|
| `identity-before` | identity | 0 | tested_state b4d11f31…+d2eba340… |
| `ui-types` | static | 0 | `tsc --noEmit`, no errors |
| `ui-lint` | static | 0 | `eslint src/ tests/ --max-warnings 0`, no problems |
| `py-types` | static | 0 | `0 errors, 0 warnings, 0 informations` |
| `py-lint` | static | 0 | `All checks passed!` |
| `py-format` | static | 0 | `12 files already formatted` |
| `task-contract` | static | 0 | `OK: 28 row(s)`, 26 fully checked, 2 exempt (H1-5, H2-1) |
| `scope-paths` | static | 0 | `row-check scope-paths: 0 problem(s)` |
| `line-endings` | static | 0 | `eol-check: 58 scope path(s), 0 problem(s)` |
| `pins-scan` | static | 0 | `pins-scan --check: 0 problem(s)` |
| `red-unchanged` | static | 0 | rows 1, 6, 7r, 8r ok; `0 problem(s)` |
| `tray-unchanged` | static | 0 | `row-check tray-unchanged: 0 problem(s)` |
| `canon` | static | 0 | `row-check canon: 0 problem(s)` |
| `row-check-selftest` | static | 0 | `24/24 ok` |
| `pins-scan-selftest` | static | 0 | `20/20 ok` |
| `run-check-selftest` | static | 0 | `29/29 ok` |
| `red-check-selftest` | static | 0 | `165 fixture(s) (43 positive, 122 negative), 0 wrong` |
| `eol-check-selftest` | static | 0 | `32 case(s), 0 wrong` |
| `identity-selftest` | static | 0 | `0 failure(s)` |
| `snapshot-selftest` | static | 0 | `0 failure(s)` |
| `ui-tests` | full | 0 | `Test Files  169 passed (169)`; `Tests  1827 passed (1827)` |
| `py-tests` | full | 0 | `3417 passed, 37 warnings in 395.53s` |
| `ui-build` | full | 0 | `built in 4.40s` |
| `openapi` | full | 0 | no drift output |
| `state-render` | full | 0 | `Drift check passed` |
| `issues-render` | full | 0 | `OK: known-issues.md is up-to-date` |
| `remote-run-2` | full | 1 | blocked by B-9 (S7): `ram-snapshot-9.json` not found, no snapshot 9 because row 6 is blocked, B-6 |
| `identity-after` | identity | 0 | `tested_state before=… after=…`, equal |

`tested_state` is `b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363` before the gate, after it, and in the H1-2 recheck. D-1630 records the six fresh full steps as their own pass record, `ram-h1-2-full-stage`, beside the blocked whole-gate record. H1-3: `render --check` passed, MEU-175 is `ready_for_review`, MEU-176 and MEU-179 stay `pending`. H1-4: no OpenAPI drift. H1-5: the template and the newest peer handoff (MEU-171's) were read (`ram-h15-source-read.txt`).

---

## Changed Files

Counts are added / removed lines against `HEAD` `b4d11f3` (`git diff --numstat --ignore-cr-at-eol HEAD`), or, for a file that was already dirty at row 0, against its row 0 baseline copy; a new file's count is its line count. Line endings were measured as bytes by the gate's `line-endings` step.

| File | Change | Added / removed |
|------|--------|-----------------|
| `packages/api/src/avkit_api/wiring.py` | `_REPO_ROOT` and the unfrozen branch of `bundled_deno()` | +12 / -2 |
| `tests/unit/test_fetch_deno.py` | `:210-217`: the test takes `tmp_path` and sets `wiring._REPO_ROOT` to it (setup repair; assertion unchanged) | +4 / -1 |
| `README.md` | §Build from source: `pwsh tools/fetch_deno_windows.ps1` | +1 / -0 |
| `tests/unit/test_dev_deno_fallback.py` | AC-175.1 to AC-175.4 and AC-175.6 | new, 167 |
| `ui/src/renderer/src/features/settings/SettingsPage.tsx` | the dev sentence (AC-175.5), with MEU-176's and MEU-179's edits | +51 / -25 (whole file) |
| `docs/build-plan/02-infrastructure.md` | the two Delivered notes, this MEU's and MEU-176's (row 10) | +15 / -0 (both) |
| `.agent/context/known-issues.yaml`, `.agent/context/known-issues.md` | `DEV-APP-NO-JS-RUNTIME` resolved, then rendered | +7 / -2; +3 / -4 |
| `.agent/context/meu-status.yaml`, `.agent/context/meu-registry.md`, `docs/BUILD_PLAN.md` | MEU-175 `ready_for_review`, then rendered | +4 / -4; +1 / -1; +1 / -1 |
| `.agent/context/current-focus.md` | the Session 107 entry (H1-3) | +3 / -0 |

The plan folder's own scripts are new and untracked with the plan. Nothing is committed or staged.

---

## Codex Validation Report

### Recheck Protocol

1. Read Scope + AC table
2. Verify each AC against Evidence section (file:line, not memory)
3. Independently probe the claimed behavior and compare decisive output
4. Verify the full gate is fresh and matches current D6 inputs; rerun if changed or unproven
5. Record findings below

### Findings

| # | Severity | Blocking | Kind | Finding | File:Line | Recommendation | Status |
|---|----------|----------|------|---------|-----------|----------------|--------|

### Verdict

`approved` at round 1 of loop `ram-execution-2026-11-28-runtime-and-app-menu`, `intent_achieved=yes`, 0 findings, 0 blocking (ledger `usage` 9,368,965; dispatch `ram-exec-r1`, exit 0, receipts `C:/Temp/av-kit/dispatch/ram-exec-r1/receipt.txt` and `ledger-record.txt`). The reviewer's `tested_state` matches the gate's and H1-6b's. The report is `.agent/context/handoffs/2026-11-28-runtime-and-app-menu-implementation-critical-review.md`. H1-7a: `OK: review_mode=execution; round 1 of 6; verdict=approved; open findings=0` (`review-state-check.txt`). H1-7b: `OK: approved at round 1 of 6, 0 open blocking findings` (`exec-review.txt`).

---

## Deferred Items

| Item | Kind | Deferred-to | Basis |
|------|------|-------------|-------|
| Browser cookie mode with a real profile in the dev app | manual check | Mat | Plan §Out of Scope; no agent reads a cookie or a profile |
| AC-176.4, AC-176.5 and AC-179.8 (Electron E2E) | INCOMPLETE | rows 6 and 9 rerun when the mini-air has Node 26.13.0 again | S7; task.md B-6 and B-9 |
| The View zoom accelerators against Capture's Ctrl+=/-/0 handler | not verified | — | Plan §Spec Sufficiency: unchanged from today's default menu; not measured |
| The `about` role's Windows behaviour and whether `MenuItem.click()` checks `enabled` | not verified | — | Plan §Research References; neither is relied on |
| Commit and push | out-of-scope | — | Only on Mat's direction (H2) |

### Departures and their basis

These cover the whole session; the MEU-176 and MEU-179 handoffs list only their own.

- **Plan decisions D-1620 to D-1627** (in the plan's YAML, all `autonomous` under Mat's hand-over). D-1620: the repo copy reports `source: "bundled"`. D-1621: the dev sentence and the README step. D-1622: no new failure text. D-1623: one `CopyLinkGuidance` piece for both rows. D-1624: About is a native message box. D-1625: Check for updates keeps a `disabled` or busy state. D-1626: the menu opens Updates through a push and a held request. D-1627: the `gui-actions-index.md` row for the Deno Copy link is a residual.
- **Execution decisions D-1628 and D-1629** (appended to the plan's YAML, `stage: execution`, `autonomous`, M-7 carve-out). D-1628: row 7's `settings-runtime-link.test.ts` failed at random in Green because its second render read the first render's cached dependencies; the setup repair calls `client.clear()` before each render, and the file was recorded again as Red row 7r. D-1629: row 8's `menu-open-updates.test.ts` failed at AC-179.5 because RTL `cleanup()` unmounted the hook with the Settings page; the teardown repair unmounts only the Settings render, and the file was recorded again as Red row 8r. Neither changed an assertion, a title or a fixture value.
- **Execution decision D-1630** (appended to the plan's YAML, `stage: execution`, `autonomous`). Under B-9 the gate ends exit 3 by design, so no whole-gate record can be a full pass. Each handoff records the whole gate as `blocked` (exit 3) and the six fresh full steps, each exit 0 at the same `tested_state`, as their own pass record `ram-h1-2-full-stage`. B, stopping for Mat, would hold MEU-175, which needs no E2E, on the mini-air's Node install.
- **The pins that changed.** `tests/unit/test_fetch_deno.py:210-215` (setup repair, this MEU) and `ui/tests/e2e/settings.test.ts:35` (the `AssetRows` fixture type widened for `js_runtime`, MEU-176's row 6). No other §Test pins file changed (gate `pins-scan`).
- **S7: rows 6 and 9 `[B]`.** The mini-air refused the E2E precondition: `prereq: node=v24.21.0 …` and `refused: prerequisite-missing: node-version` (`ram-row6-check.txt`, `ram-row9-check.txt`). A fleet install on 2026-11-28 at 10:05 replaced Node 26.13.0 with 24.21.0; the repo pins 26.13.0 (`.node-version`). The fleet owns that install, so the session did not reinstall over it. AC-176.4, AC-176.5 and AC-179.8 are INCOMPLETE; MEU-176 and MEU-179 stay `pending`, and `SETTINGS-JS-RUNTIME-NO-DOWNLOAD-LINK` and `APP-MENU-NO-UPDATE-ENTRY` stay open.
- **Row 10's cell, adapted under its `[B]` rule.** The cell set and checked all three MEUs at `ready_for_review` and resolved all three issues; with rows 6 and 9 `[B]` it set only MEU-175 and resolved only `DEV-APP-NO-JS-RUNTIME`, and it added the `meu_status.py update` and `render` steps the cell lacked. `issue-resolve.py` first exited 2 because the cell passed no `--issue`; the run resumed from the register step with `--issue DEV-APP-NO-JS-RUNTIME` (`run-row10b.ps1`), and `canon-edit.py` did not run twice.
- **`canon-edit.py`'s EDITS block was rewrapped** after gate run 1's `py-lint` (E501): the strings became implicit concatenations, and a script proved the dict's value unchanged before writing.
- **The Vitest module cache.** Before a Green that adds a file found by `import.meta.glob`, the row ran `npx vitest --clearCache` (`ram-row7-clearcache.txt`, `ram-row8-clearcache.txt`); without it a stale cached glob result hid the new file.
- **How the rows ran.** Each row ran its `task.md` Validation cell through pwsh with `ELECTRON_RUN_AS_NODE` cleared. No Electron launched on the dev PC. Row 3 used a scratch app-data folder and cookie mode `none`; no user data was read.
- **Line endings.** `crlf.py` wrote `known-issues.yaml` and `known-issues.md` as CRLF on disk, by design; `current-focus.md` keeps CRLF on disk. Every other file kept its own endings, and new files are LF.

---

## Decision Log

None.

---

## History

| Event | Date | Agent | Detail |
|-------|------|-------|--------|
| Created | 2026-11-28 | claude-code-local (Claude Opus 5.5) | Handoff after the H1-2 gate, H1-3, H1-4 and H1-5 |
