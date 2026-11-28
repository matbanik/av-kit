---
date: "2026-11-28"
project: "2026-11-28-runtime-and-app-menu"
meu: "MEU-176"
status: "blocked"
action_required: "VALIDATE_AND_APPROVE"
template_version: "2.2"
verbosity: "standard"
plan_source: "docs/execution/plans/2026-11-28-runtime-and-app-menu/implementation-plan.md"
build_plan_section: "docs/build-plan/02-infrastructure.md §JS runtime download link (residual) (MEU-176, matrix 2.14)"
agent: "claude-code-local (Claude Opus 5.5)"
reviewer: "codex (H1-7 execution review)"
predecessor: "2026-11-28-runtime-and-app-menu-MEU-175-handoff.md"
---

# Handoff: 2026-11-28-runtime-and-app-menu-MEU-176-handoff

> **Status**: `blocked`
> **Action Required**: `VALIDATE_AND_APPROVE`

---

## Scope

**MEU**: MEU-176 `gui-js-runtime-download-link` (phase 2, matrix 2.14), from `SETTINGS-JS-RUNTIME-NO-DOWNLOAD-LINK` (grouping D-1602). This handoff is the second of three: [MEU-175](2026-11-28-runtime-and-app-menu-MEU-175-handoff.md) → MEU-176 → [MEU-179](2026-11-28-runtime-and-app-menu-MEU-179-handoff.md). The session's gate, shared departures and execution decisions are in the MEU-175 handoff.
**Build Plan Section**: `docs/build-plan/02-infrastructure.md` §JS runtime download link (residual), with its `Delivered (Session 107); its Electron E2E has not run` note (row 10), and the 06 Dependencies cell.
**Predecessor**: [2026-11-28-runtime-and-app-menu-MEU-175-handoff.md](2026-11-28-runtime-and-app-menu-MEU-175-handoff.md). Session 107 ran from `b4d11f3` (`baseline.sha`), and `HEAD` did not move.

**Status `blocked`.** The product change and its unit tests are done and pass. The two Electron E2E criteria (AC-176.4, AC-176.5) are written but have not run: the mini-air refused the E2E precondition (Node 24.21.0 where the repo pins 26.13.0; S7, task.md B-6 and B-9). MEU-176 stays `pending` and `SETTINGS-JS-RUNTIME-NO-DOWNLOAD-LINK` stays open until rows 6 and 9 run. The review is asked to judge the delivered part.

- **`COPY_LINK_GUIDANCE` (D-1623).** One piece, `features/settings/CopyLinkGuidance.tsx`, renders the guidance text, the URL as `font-mono select-all` text and a ghost `sm` Copy link button that calls `window.api.writeClipboardText(url)`. It takes `guidanceTestId`, `copyTestId`, `text` and `url` as props, so each id stays a literal in `SettingsPage.tsx`. The eSpeak NG row renders through it with its text, URL and ids unchanged.
- **`DENO_LINK_WHEN_MISSING`.** When no runtime is found, the runtime row shows `https://github.com/denoland/deno/releases` (`DENO_RELEASES_URL`) with Copy link (`deps-js-runtime-guidance`, `deps-js-runtime-copy-link-btn`). The app opens no URL (D-96): no `href`, `window.open` or `openExternal` in either row.
- **Residual (D-1627).** A `docs/gui-actions-index.md` row for the Deno Copy link is not added here: the audit's list is closed, and that shared doc belongs to no lane of this session.

**What Mat sees.** In Settings → Dependencies, when no JavaScript runtime is found, the row shows Deno's releases address with a Copy link button, as the eSpeak NG row does. Clicking it copies the address; the app opens no browser.

**Plan:** [implementation-plan.md](../../../docs/execution/plans/2026-11-28-runtime-and-app-menu/implementation-plan.md) §Single-statement contracts. **Execution authorization:** `USER_EXPLICIT`, 2026-11-28 ("execute session 107"), under the hand-over of 2026-11-18 ("make the decisions always the recommenations"). Receipts named by file name alone are in the session's receipts folder (the `2026-11-28-runtime-and-app-menu` folder under `RECEIPTS_DIR`).

---

## Acceptance Criteria

| AC | Type | Description | Source | Test(s) | Status |
|----|------|-------------|--------|---------|--------|
| AC-176.1 | unit (Vitest) | A missing runtime row shows `deps-js-runtime-guidance` with `https://github.com/denoland/deno/releases` as `select-all` text and a Copy link button `deps-js-runtime-copy-link-btn`; an available runtime: neither renders | Human-approved: Mat 2026-11-28 "there should be link to download like for eSpeak NG"; 02 Link row | `ui/tests/unit/settings-runtime-link.test.ts:166` | ✅ |
| AC-176.2 | unit (Vitest) | Copy link calls `writeClipboardText` once with exactly the URL; the row has no `a[href]`, and `window.open` is never called | Spec: 02 Not opened row (D-96) | `ui/tests/unit/settings-runtime-link.test.ts:184` | ✅ |
| AC-176.3 | unit (Vitest) | `EspeakRow` and `JsRuntimeRow` both render `CopyLinkGuidance`; the eSpeak guidance text, URL and ids are unchanged (AC-74.7 tests pass unchanged by hash) | Spec: 02 One pattern row; D-1623 | `ui/tests/unit/settings-runtime-link.test.ts:198`; AC-74.7 at `settings-tts-runtime.test.ts:222-302` | ✅ |
| AC-176.4 | E2E (main stage, mini-air) | Through the API seam with `js_runtime` missing, the row shows the URL and the Copy link button; with it available, neither | Spec: 02 Tests row | `ui/tests/e2e/settings.test.ts:948`, `:961` (written, not run) | INCOMPLETE (S7, B-6 and B-9) |
| AC-176.5 | E2E (gated stage, mini-air) | Copy link puts exactly the Deno URL on the system clipboard; a primed clipboard value is replaced | Spec: 02 Tests row ("Copy link copies it") | `ui/tests/e2e/copy-system-clipboard.test.ts:189` (written, not run) | INCOMPLETE (S7, B-6 and B-9; no gated outcome) |
| AC-74.7 (cross-ref) | pin | §Test pins: `ui/tests/unit/settings-tts-runtime.test.ts:222-302`, the eSpeak guidance, URL, Copy link and copied value, unchanged and passing | Local Canon | gate `pins-scan`, `ui-tests` | ✅ |
| AC-141.9 (cross-ref) | pin | §Test pins: `ui/tests/unit/settings-runtime.test.ts:200-219`, the missing sentences by `toContain`, unchanged and passing | Local Canon | gate `pins-scan`, `ui-tests` | ✅ |
| AC-141 (cross-ref, E2E fixture) | pin | `ui/tests/e2e/settings.test.ts:35`: the `AssetRows` fixture type widened so a test can give `js_runtime` (MEU-141's wire shape) a missing value; no assertion changes | Local Canon (plan step 3) | row 6 (lint, type-check) | ✅ (pin changed: fixture type) |
| `gui-actions-audit` (cross-ref) | pin | §Test pins: `gui-actions-audit.test.ts:48`, `:396` still find `tts-espeak-copy-link-btn` as a literal and the index row `settings:copy_espeak_link` | Local Canon | gate `ui-tests` | ✅ |
| AC-175, AC-179, AC-132 (cross-ref) | sibling | AC-175.5 (the dev sentence, same row) is MEU-175's; AC-179 and its AC-132.12 pin are MEU-179's; those handoffs carry their evidence | the plan | see those handoffs | cross-ref |

<!-- CACHE BOUNDARY -->

---

## Evidence

### FAIL_TO_PASS

Red is row 4 (`ram-row4-red.txt`: `Tests  4 failed (4)`; `ram-row4-red-check.txt`: `red-check: 1 receipt(s), runner vitest, 4 required test(s), 0 allowed pass(es) (--allow-pass), 0 expected pass(es) (--expect-pass), 0 step target(s), 0 problem(s)`); the fourth failure is MEU-175's AC-175.5. Green is row 7 (`ram-row7-green.txt`: `Test Files  5 passed (5)`, `Tests  67 passed (67)`). AC-176.4 and AC-176.5 have no Red: row 6's host run did not take place.

| Test | Red Output (hash/snippet) | Green Output | File:Line |
|------|---------------------------|--------------|-----------|
| AC-176.1 | `deps-js-runtime-guidance: expected null not to be null` | Row 7: `Tests  67 passed (67)` | `ui/tests/unit/settings-runtime-link.test.ts:166` |
| AC-176.2 | `deps-js-runtime-copy-link-btn: expected null not to be null` | Row 7 | `ui/tests/unit/settings-runtime-link.test.ts:184` |
| AC-176.3 | `CopyLinkGuidance.tsx exists: expected undefined to be type of 'function'` | Row 7 | `ui/tests/unit/settings-runtime-link.test.ts:198` |

D-1628: in Green the file failed at random, because its second render read the first render's cached dependencies from the shared `QueryClient`. The setup repair clears the client before each render; no assertion, title or fixture value changed, and the file was recorded again as Red row 7r (`ram-row7-redrecord.txt`: `red-record row 7r: ui/tests/unit/settings-runtime-link.test.ts 6cc523493ebe…`). The Red result stands: each test failed at its first assertion, before the second render.

### Mini-air runs

No host run took place. Both remote runs were refused at the host check, before a run id existed.

| Row | Run | Snapshot | Last line | Gated outcome |
|-----|-----|----------|-----------|---------------|
| 6 (Red) | none: refused | `2bc0d84` (`ram-snapshot-6.json`, `snapshot-commit verify: bound`) | `refused: prerequisite-missing: node-version` (`ram-row6-check.txt`) | none |
| 9 (Green) | none: refused | none built (row 6 is blocked, B-6) | `refused: prerequisite-missing: node-version` (`ram-row9-check.txt`) | none |

Both checks printed `prereq: node=v24.21.0 uv=True vcruntime=True ffmpeg=True ffprobe=True free_gb=364.1`. No line `e2e-remote: …` exists for either row.

**D-1301 tally record (`E2E-CLIPBOARD-PRIMER-EMPTY`).** This session adds no record: the gated stage did not run, so there is no outcome and no primer result. The tally stays at its last record, `3 of 5` from `r20261120T215925Z-9ac9adc`.

### Commands Executed

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-4-red-vitest", "command": "pwsh: Set-Location 'P:\\av-kit\\ui'; npx vitest run tests/unit/settings-runtime-link.test.ts (task.md row 4 Validation cell), then red-check.py, eslint and red-record; receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-row4-red.txt, ram-row4-red-check.txt, ram-row4-lint.txt, ram-row4-hashes.txt", "scope": "Row 4 Red: AC-175.5 and AC-176.1 to AC-176.3 fail on their assertions before any product edit", "phase": "red", "exit_code": 1, "result": "fail", "tested_state": "HEAD b4d11f3 (baseline.sha) plus rows 0 to 4", "output": "ram-row4-red.txt: Test Files  1 failed (1); Tests  4 failed (4). ram-row4-red-check.txt: 4 required test(s), 0 problem(s). ram-row4-hashes.txt: red-record row 4: ui/tests/unit/settings-runtime-link.test.ts fe5ca53af0db"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-6-e2e-red-host", "command": "rtk proxy uv run python tools/e2e_remote.py check --out C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-host-check-6.json (task.md row 6 Validation cell, after eslint, tsc, red-record --row 6 and snapshot-commit --verify, all exit 0); receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-row6-lint.txt, ram-row6-types.txt, ram-row6-hashes.txt, ram-row6-snapshot.txt, ram-row6-check.txt", "scope": "Row 6, host run 1 (E2E Red of AC-176.4 and AC-179.8): refused at the host precondition (S7, B-6)", "phase": "targeted", "exit_code": 25, "result": "blocked", "tested_state": "snapshot commit 2bc0d8496b299b3adcf0232b19f38255c6d4c7aa (parent b4d11f3); .node-version 26.13.0", "output": "ram-row6-snapshot.txt: snapshot-commit verify: bound. ram-row6-hashes.txt: red-record row 6: ui/tests/e2e/app-menu.test.ts 928905c95cb1; row-check red-record: 0 problem(s). ram-row6-check.txt: prereq: node=v24.21.0 uv=True vcruntime=True ffmpeg=True ffprobe=True free_gb=364.1; refused: prerequisite-missing: node-version"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-7-green-vitest", "command": "pwsh: Set-Location 'P:\\av-kit\\ui'; npx vitest --clearCache; npx vitest run on the row's five unit files, then eslint, row-check red-unchanged, pins-scan --check and eol-check (task.md row 7 Validation cell); receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-row7-clearcache.txt, ram-row7-green.txt, ram-row7-lint.txt, ram-row7-redrecord.txt, ram-row7-redhash.txt, ram-row7-pins.txt, ram-row7-eol.txt", "scope": "Row 7 Green: COPY_LINK_GUIDANCE, DENO_LINK_WHEN_MISSING and the dev sentence; AC-74.7 and AC-141.9 pins unchanged; the D-1628 setup repair recorded as Red row 7r", "phase": "green", "exit_code": 0, "result": "pass", "tested_state": "HEAD b4d11f3 (baseline.sha) plus rows 0 to 7", "output": "ram-row7-green.txt: Test Files  5 passed (5); Tests  67 passed (67). ram-row7-redrecord.txt: red-record row 7r: ui/tests/unit/settings-runtime-link.test.ts 6cc523493ebe; row-check red-record: 0 problem(s). ram-row7-redhash.txt: row-check red-unchanged: 0 problem(s). ram-row7-pins.txt: pins-scan --check: 0 problem(s). ram-row7-eol.txt: eol-check: 58 scope path(s), 0 problem(s)"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-9-e2e-green-host", "command": "rtk proxy uv run python tools/e2e_remote.py check --out C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-host-check-9.json (task.md row 9 cell's host step, run alone at H1-2 to record the block); receipt C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-row9-check.txt", "scope": "Row 9, host run 2 (E2E Green of AC-176.4, AC-176.5 and AC-179.8): refused at the host precondition (S7, B-9); no snapshot 9 built", "phase": "targeted", "exit_code": 25, "result": "blocked", "tested_state": "no snapshot 9 (row 6 is [B]); .node-version 26.13.0", "output": "ram-row9-check.txt: prereq: node=v24.21.0 uv=True vcruntime=True ffmpeg=True ffprobe=True free_gb=364.1; refused: prerequisite-missing: node-version"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-h1-2-session-gate", "command": "$env:ELECTRON_RUN_AS_NODE=$null; rtk proxy pwsh -NoProfile -File docs/execution/plans/2026-11-28-runtime-and-app-menu/session-gate.ps1 (task.md H1-2, run 3); output C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-session-gate.txt, step receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-D6-<step>.txt", "scope": "H1-2 session gate, run 3: identity, 19 static steps, 6 fresh full steps, remote-run-2, identity-after", "phase": "full", "exit_code": 3, "result": "blocked", "tested_state": "b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363", "output": "ram-session-gate.txt: every step exit=0 except 'remote-run-2 stage=full exit=1' (ram-snapshot-9.json not found: no snapshot 9, row 6 is [B]); 'remote-run-2 blocked reason=B-9 exit=1 (S7); the gate continues to identity-after'; 'identity-after stage=identity exit=0'; 'tested_state before=b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363 after=b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363'; 'session-gate: every step exit 0 except remote-run-2, blocked by B-9 (S7)'", "fresh": true, "snapshot": false}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-h1-2-full-stage", "command": "$env:ELECTRON_RUN_AS_NODE=$null; rtk proxy pwsh -NoProfile -File docs/execution/plans/2026-11-28-runtime-and-app-menu/session-gate.ps1 (task.md H1-2, run 3); output C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-session-gate.txt, step receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-D6-<step>.txt — its fresh full stage: ui-tests, py-tests, ui-build, openapi, state-render, issues-render", "scope": "H1-2 run 3, the fresh full stage (D-1630): every full step except remote-run-2, which B-9 blocks", "phase": "full", "exit_code": 0, "result": "pass", "tested_state": "b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363", "output": "ui-tests exit=0: Test Files  169 passed (169); Tests  1827 passed (1827). py-tests exit=0: 3417 passed, 37 warnings in 395.53s (0:06:35). ui-build exit=0: built in 4.40s. openapi exit=0 (no drift output). state-render exit=0: Drift check passed, SSOT loaded (180 MEUs, 12 phases). issues-render exit=0: OK: known-issues.md is up-to-date. identity-before and identity-after both report the tested_state.", "fresh": true, "snapshot": false}
```

The gate's step table, the identity recheck, H1-3, H1-4 and H1-5 are in the MEU-175 handoff's §Quality Gate Results.

---

## Changed Files

Counts are added / removed lines against `HEAD` `b4d11f3` (`git diff --numstat --ignore-cr-at-eol HEAD`), or, for a file that was already dirty at row 0, against its row 0 baseline copy; a new file's count is its line count.

| File | Change | Added / removed |
|------|--------|-----------------|
| `ui/src/renderer/src/features/settings/CopyLinkGuidance.tsx` | the shared piece | new, 38 |
| `ui/src/renderer/src/features/settings/SettingsPage.tsx` | `DENO_RELEASES_URL`; both rows through `CopyLinkGuidance`; MEU-175's sentence and MEU-179's Updates request | +51 / -25 (whole file) |
| `ui/tests/unit/settings-runtime-link.test.ts` | AC-175.5, AC-176.1 to AC-176.3; D-1628's `client.clear()` | new, 225 |
| `ui/tests/e2e/settings.test.ts` | `AssetRows` widened at `:35`; AC-176.4 tests at `:948`, `:961` | +49 / -2 |
| `ui/tests/e2e/copy-system-clipboard.test.ts` | AC-176.5 test at `:189` (gated stage) | +46 / -0 |
| `ui/tests/e2e/test-ids.ts` | `DEPS_JS_RUNTIME_GUIDANCE`, `DEPS_JS_RUNTIME_COPY_LINK_BTN` | +2 / -0 |
| `docs/build-plan/02-infrastructure.md` | this MEU's Delivered note (with MEU-175's) | +15 / -0 (both) |
| `docs/build-plan/06-gui.md` | the Dependencies cell adds the Deno Copy link | +1 / -1 |

Nothing is committed or staged.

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

`approved` at round 1 of loop `ram-execution-2026-11-28-runtime-and-app-menu`, `intent_achieved=yes`, 0 findings, 0 blocking (ledger `usage` 9,368,965; dispatch `ram-exec-r1`, exit 0, receipts `C:/Temp/av-kit/dispatch/ram-exec-r1/receipt.txt` and `ledger-record.txt`). The reviewer's `tested_state` matches the gate's and H1-6b's. The report is `.agent/context/handoffs/2026-11-28-runtime-and-app-menu-implementation-critical-review.md`. H1-7a: `OK: review_mode=execution; round 1 of 6; verdict=approved; open findings=0` (`review-state-check.txt`). H1-7b: `OK: approved at round 1 of 6, 0 open blocking findings` (`exec-review.txt`). The approval covers the delivered part only: the review records AC-176.4 and AC-176.5 as INCOMPLETE under S7 and does not promote MEU-176, which stays `pending` until rows 6 and 9 run.

---

## Deferred Items

| Item | Kind | Deferred-to | Basis |
|------|------|-------------|-------|
| AC-176.4 and AC-176.5 (Electron E2E) | INCOMPLETE | rows 6 and 9 rerun when the mini-air has Node 26.13.0 again; MEU-176 stays `pending` and `SETTINGS-JS-RUNTIME-NO-DOWNLOAD-LINK` open until they pass | S7; task.md B-6 and B-9 |
| A `gui-actions-index.md` row for the Deno Copy link | residual | a later session that owns the index | D-1627 |
| A D-1301 tally record for `E2E-CLIPBOARD-PRIMER-EMPTY` | not made | row 9's rerun | the gated stage did not run |

### Departures and their basis

- **Plan decisions** D-1620 to D-1627; this MEU's own are D-1623 and D-1627. **Execution decisions** D-1628 (this MEU's Green setup repair) and D-1629 (MEU-179's); see the MEU-175 handoff for the shared list. D-1630 (the gate's full stage recorded on its own under B-9) is the session's; see the same list.
- **The pin that changed here:** `ui/tests/e2e/settings.test.ts:35`, the `AssetRows` fixture type (plan step 3). The other changed pin, `tests/unit/test_fetch_deno.py:210-215`, is MEU-175's.
- **Not verified, not relied on:** the View zoom accelerators against Capture's chords, and the `about` role (both MEU-179's; see that handoff).

---

## Decision Log

None.

---

## History

| Event | Date | Agent | Detail |
|-------|------|-------|--------|
| Created | 2026-11-28 | claude-code-local (Claude Opus 5.5) | Handoff after the H1-2 gate, H1-3, H1-4 and H1-5 |
