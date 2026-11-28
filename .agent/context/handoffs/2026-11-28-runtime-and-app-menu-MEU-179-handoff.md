---
date: "2026-11-28"
project: "2026-11-28-runtime-and-app-menu"
meu: "MEU-179"
status: "blocked"
action_required: "VALIDATE_AND_APPROVE"
template_version: "2.2"
verbosity: "standard"
plan_source: "docs/execution/plans/2026-11-28-runtime-and-app-menu/implementation-plan.md"
build_plan_section: "docs/build-plan/07-distribution.md §App menu update entry (residual) (MEU-179, matrix 7.12)"
agent: "claude-code-local (Claude Opus 5.5)"
reviewer: "codex (H1-7 execution review)"
predecessor: "2026-11-28-runtime-and-app-menu-MEU-176-handoff.md"
---

# Handoff: 2026-11-28-runtime-and-app-menu-MEU-179-handoff

> **Status**: `blocked`
> **Action Required**: `VALIDATE_AND_APPROVE`

---

## Scope

**MEU**: MEU-179 `app-menu-update-entry` (phase 7, matrix 7.12), from `APP-MENU-NO-UPDATE-ENTRY` (grouping D-1605). This handoff is the third of three: [MEU-175](2026-11-28-runtime-and-app-menu-MEU-175-handoff.md) → [MEU-176](2026-11-28-runtime-and-app-menu-MEU-176-handoff.md) → MEU-179. The session's gate, shared departures and execution decisions are in the MEU-175 handoff.
**Build Plan Section**: `docs/build-plan/07-distribution.md` §App menu update entry (residual), with its `Delivered (Session 107); its Electron E2E has not run` note (row 10).
**Predecessor**: [2026-11-28-runtime-and-app-menu-MEU-176-handoff.md](2026-11-28-runtime-and-app-menu-MEU-176-handoff.md). Session 107 ran from `b4d11f3` (`baseline.sha`), and `HEAD` did not move.

**Status `blocked`.** The product change and its unit tests are done and pass. The Electron E2E criterion (AC-179.8) is written but has not run: the mini-air refused the E2E precondition (Node 24.21.0 where the repo pins 26.13.0; S7, task.md B-6 and B-9). MEU-179 stays `pending` and `APP-MENU-NO-UPDATE-ENTRY` stays open until rows 6 and 9 run. The review is asked to judge the delivered part.

- **`APP_MENU_TEMPLATE`.** `ui/src/main/app-menu.ts` exports a pure `buildAppMenuTemplate({ onAbout, onCheckForUpdates })`: the roles `fileMenu`, `editMenu`, `viewMenu`, `windowMenu`, then `help` with `about-av-kit` "About av-kit" and `check-for-updates` "Check for updates", with no accelerator. `installAppMenu` sets it once.
- **`MENU_CHECK` (D-1625).** Check for updates is always enabled. Its click restores, shows and focuses the main window, sends `menu-open-updates`, then calls `appUpdater?.check()`, the same call as `update-check` (D-1548). The controller's own guard keeps a `disabled` or busy state.
- **`MENU_ABOUT` (D-1624).** About av-kit shows an info box with `av-kit` and `Version <app.getVersion()>`. Under `AVKIT_E2E=1` it records the options to `globalThis.__AVKIT_E2E_MENU__.aboutCalls` and shows nothing.
- **`MENU_PUSH_CHANNEL` and `OPEN_UPDATES` (D-1626).** `menu-open-updates` is a main-to-renderer push, not a renderer channel (still 25). Preload exposes `onMenuOpenUpdates` just before `pasteCaptureImage`. In the renderer, `features/settings/updates-open.ts` navigates to `/settings` when elsewhere and reveals the `updates` section; a request that arrives before Settings mounts is held and taken once on mount, and a route change away drops it.
- **`TRAY_UNCHANGED`.** `ui/src/main/capture-tray.ts` keeps its bytes.

**What Mat sees.** The window's menu bar has File, Edit, View, Window and Help. Help has About av-kit (a box with the version) and Check for updates, which brings the window forward, opens Settings at Updates and starts the same check as the Settings button. In a dev run the check stays off, and Settings says updates run in the installed app.

**Plan:** [implementation-plan.md](../../../docs/execution/plans/2026-11-28-runtime-and-app-menu/implementation-plan.md) §Single-statement contracts. **Execution authorization:** `USER_EXPLICIT`, 2026-11-28 ("execute session 107"), under the hand-over of 2026-11-18 ("make the decisions always the recommenations"). Receipts named by file name alone are in the session's receipts folder (the `2026-11-28-runtime-and-app-menu` folder under `RECEIPTS_DIR`).

---

## Acceptance Criteria

| AC | Type | Description | Source | Test(s) | Status |
|----|------|-------------|--------|---------|--------|
| AC-179.1 | unit (Vitest) | The template is exactly `fileMenu`, `editMenu`, `viewMenu`, `windowMenu`, `help`; Help has exactly `about-av-kit` "About av-kit" and `check-for-updates` "Check for updates", in that order | Human-approved: Mat 2026-11-28 "…next to the Window dropdown menu in About dropdown"; 07 Menu and Help rows | `ui/tests/unit/app-menu.test.ts:156` | ✅ |
| AC-179.2 | unit (Vitest) | No Help item has an `accelerator`, and no template entry names a chord of `CHORD_TABLE` or `F1` | Spec: 07 Chords row | `ui/tests/unit/app-menu.test.ts:178` | ✅ |
| AC-179.3 | unit (Vitest) | Check for updates restores, shows and focuses the main window, sends `menu-open-updates` once, then calls `check()` once; `disabled` stays `disabled`; with no controller it still sends and does not throw | Spec: 07 Check row (D-1548); D-1625 | `ui/tests/unit/app-menu.test.ts:192` | ✅ |
| AC-179.4 | unit (Vitest) | About calls `showMessageBox` with title `About av-kit`, message `av-kit`, detail `Version <app.getVersion()>`; under `AVKIT_E2E=1` it records the options and calls no dialog | Spec: 07 Help and Result rows; D-1624 | `ui/tests/unit/app-menu.test.ts:227` | ✅ |
| AC-179.5 | unit (Vitest) | A push on `/settings` reveals `updates` through the received event; a push elsewhere navigates to `/settings`, and `SettingsPage` on mount takes the held request once; a route change away before mount drops it | Spec: 07 Result row; D-1626 | `ui/tests/unit/menu-open-updates.test.ts:145` | ✅ |
| AC-179.6 | unit (Vitest) | `MENU_OPEN_UPDATES_CHANNEL` is `'menu-open-updates'` and not in `RENDERER_TO_MAIN_CHANNELS` (25); `onMenuOpenUpdates` is in `API_KEYS` just before `pasteCaptureImage` | D-1626; AC-132.12 | `ui/tests/unit/menu-open-updates.test.ts:205` | ✅ |
| AC-179.7 | unit (Vitest, source) | `index.ts` calls `installAppMenu` once, after the main window is created; `capture-tray.ts` matches its baseline SHA-256 | Spec: 07 Scope row | `ui/tests/unit/app-menu.test.ts:251`; gate `tray-unchanged` | ✅ |
| AC-179.8 | E2E (main stage, mini-air) | In a dev run: the menu has the four roles and the two Help items; from Download, `check-for-updates` shows Settings with `updates-settings` in view, "Updates run in the installed app" and `settings-update-check` disabled; `about-av-kit` records one call with `Version <app.getVersion()>` | Spec: 07 Tests row | `ui/tests/e2e/app-menu.test.ts:56`, `:78`, `:107` (written, not run) | INCOMPLETE (S7, B-6 and B-9) |
| AC-132.12 (cross-ref) | pin | §Test pins: `ui/tests/unit/capture-paste-main.test.ts:469-474`, `pasteCaptureImage` last in `API_KEYS`, unchanged and passing | Local Canon | gate `pins-scan`, `ui-tests` | ✅ |
| Channel count (cross-ref) | pin | §Test pins: `ipc-strict-census.test.ts:64`, `clipboard-image-main.test.ts:101`, `login-item-ipc.test.ts:50-51`, `mcp-prompt-ipc.test.ts:71` keep `RENDERER_TO_MAIN_CHANNELS` at 25; `update-ipc.test.ts:10`, `:96`; `app-shell-wiring.test.ts:36`, `:172`; `capture-tray.test.ts`, all unchanged and passing | Local Canon | gate `pins-scan`, `ui-tests` | ✅ |
| AC-74, AC-141, AC-175, AC-176 (cross-ref) | sibling | AC-74.7, AC-141.9 and AC-141.13 pins and AC-175 are MEU-175's and MEU-176's; those handoffs carry their evidence | the plan | see those handoffs | cross-ref |

<!-- CACHE BOUNDARY -->

---

## Evidence

### FAIL_TO_PASS

Red is row 5 (`ram-row5-red.txt`: `Test Files  2 failed (2)`, `Tests  7 failed (7)`; `ram-row5-red-check.txt`: `red-check: 1 receipt(s), runner vitest, 7 required test(s), 0 allowed pass(es) (--allow-pass), 0 expected pass(es) (--expect-pass), 0 step target(s), 0 problem(s)`). Green is row 8 (`ram-row8-green.txt`: `Test Files  9 passed (9)`, `Tests  89 passed (89)`). AC-179.8 has no Red: row 6's host run did not take place.

| Test | Red Output (hash/snippet) | Green Output | File:Line |
|------|---------------------------|--------------|-----------|
| AC-179.1 | `app-menu exports buildAppMenuTemplate: expected 'undefined' to be 'function'` | Row 8: `Tests  89 passed (89)` | `ui/tests/unit/app-menu.test.ts:156` |
| AC-179.2 | same | Row 8 | `ui/tests/unit/app-menu.test.ts:178` |
| AC-179.3 | same | Row 8 | `ui/tests/unit/app-menu.test.ts:192` |
| AC-179.4 | same | Row 8 | `ui/tests/unit/app-menu.test.ts:227` |
| AC-179.5 | `updates-open.ts exists: expected undefined…` | Row 8 | `ui/tests/unit/menu-open-updates.test.ts:145` |
| AC-179.6 | `MENU_OPEN_UPDATES_CHANNEL: expected undefined to be 'menu-open-updates'` | Row 8 | `ui/tests/unit/menu-open-updates.test.ts:205` |
| AC-179.7 | `app-menu exports buildAppMenuTemplate: expected 'undefined' to be 'function'` | Row 8 | `ui/tests/unit/app-menu.test.ts:251` |

D-1629: in Green, `menu-open-updates.test.ts` failed at random, because a `SettingsPage` mounted by one test stayed mounted and took the next test's event. The teardown repair unmounts it after each test; no assertion, title or fixture value changed, and the file was recorded again as Red row 8r (`ram-row8-redrecord.txt`: `red-record row 8r: ui/tests/unit/menu-open-updates.test.ts 6d9f643316bc…`; `app-menu.test.ts` stays `28064ea47bf7…`). The Red result stands: each test failed at its first assertion, before any mount.

### Mini-air runs

No host run took place. Both remote runs were refused at the host check, before a run id existed.

| Row | Run | Snapshot | Last line | Gated outcome |
|-----|-----|----------|-----------|---------------|
| 6 (Red) | none: refused | `2bc0d84` (`ram-snapshot-6.json`, `snapshot-commit verify: bound`) | `refused: prerequisite-missing: node-version` (`ram-row6-check.txt`) | none |
| 9 (Green) | none: refused | none built (row 6 is blocked, B-6) | `refused: prerequisite-missing: node-version` (`ram-row9-check.txt`) | none |

Both checks printed `prereq: node=v24.21.0 uv=True vcruntime=True ffmpeg=True ffprobe=True free_gb=364.1`. No line `e2e-remote: …` exists for either row. AC-179.8 has no gated stage.

### Commands Executed

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-5-red-vitest", "command": "pwsh: Set-Location 'P:\\av-kit\\ui'; npx vitest run tests/unit/app-menu.test.ts tests/unit/menu-open-updates.test.ts (task.md row 5 Validation cell), then red-check.py, eslint and red-record; receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-row5-red.txt, ram-row5-red-check.txt, ram-row5-lint.txt, ram-row5-hashes.txt", "scope": "Row 5 Red: AC-179.1 to AC-179.7 fail on their assertions before any product edit", "phase": "red", "exit_code": 1, "result": "fail", "tested_state": "HEAD b4d11f3 (baseline.sha) plus rows 0 to 5", "output": "ram-row5-red.txt: Test Files  2 failed (2); Tests  7 failed (7). ram-row5-red-check.txt: 7 required test(s), 0 problem(s). ram-row5-hashes.txt: red-record row 5: ui/tests/unit/app-menu.test.ts 28064ea47bf7, ui/tests/unit/menu-open-updates.test.ts 1b59f9446684; row-check red-record: 0 problem(s)"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-8-green-vitest", "command": "pwsh: Set-Location 'P:\\av-kit\\ui'; npx vitest --clearCache; npx vitest run on the row's nine unit files, then eslint, tsc, row-check red-unchanged, pins-scan --check, row-check tray-unchanged and eol-check (task.md row 8 Validation cell); receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-row8-clearcache.txt, ram-row8-green.txt, ram-row8-lint.txt, ram-row8-types.txt, ram-row8-redrecord.txt, ram-row8-redhash.txt, ram-row8-pins.txt, ram-row8-tray.txt, ram-row8-eol.txt", "scope": "Row 8 Green: APP_MENU_TEMPLATE, MENU_CHECK, MENU_ABOUT, MENU_PUSH_CHANNEL, OPEN_UPDATES and TRAY_UNCHANGED; the channel-count and AC-132.12 pins unchanged; the D-1629 teardown repair recorded as Red row 8r", "phase": "green", "exit_code": 0, "result": "pass", "tested_state": "HEAD b4d11f3 (baseline.sha) plus rows 0 to 8", "output": "ram-row8-green.txt: Test Files  9 passed (9); Tests  89 passed (89). ram-row8-redrecord.txt: red-record row 8r: ui/tests/unit/menu-open-updates.test.ts 6d9f643316bc; row-check red-record: 0 problem(s). ram-row8-redhash.txt: row-check red-unchanged: 0 problem(s). ram-row8-tray.txt: tray-unchanged ui/src/main/capture-tray.ts: now 2e22510c3233912e, row 0 2e22510c3233912e; row-check tray-unchanged: 0 problem(s). ram-row8-eol.txt: eol-check: 58 scope path(s), 0 problem(s)"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "ram-6-e2e-red-host", "command": "rtk proxy uv run python tools/e2e_remote.py check --out C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-host-check-6.json (task.md row 6 Validation cell, after eslint, tsc, red-record --row 6 and snapshot-commit --verify, all exit 0); receipts C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/ram-row6-hashes.txt, ram-row6-snapshot.txt, ram-row6-check.txt", "scope": "Row 6, host run 1 (E2E Red of AC-176.4 and AC-179.8): refused at the host precondition (S7, B-6)", "phase": "targeted", "exit_code": 25, "result": "blocked", "tested_state": "snapshot commit 2bc0d8496b299b3adcf0232b19f38255c6d4c7aa (parent b4d11f3); .node-version 26.13.0", "output": "ram-row6-hashes.txt: red-record row 6: ui/tests/e2e/app-menu.test.ts 928905c95cb1. ram-row6-snapshot.txt: snapshot-commit verify: bound. ram-row6-check.txt: prereq: node=v24.21.0 uv=True vcruntime=True ffmpeg=True ffprobe=True free_gb=364.1; refused: prerequisite-missing: node-version"}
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

Counts are added / removed lines against `HEAD` `b4d11f3` (`git diff --numstat --ignore-cr-at-eol HEAD`); a new file's count is its line count.

| File | Change | Added / removed |
|------|--------|-----------------|
| `ui/src/main/app-menu.ts` | the template, Check, About and install | new, 92 |
| `ui/src/renderer/src/features/settings/updates-open.ts` | the held request, the event and the hook | new, 38 |
| `ui/src/main/index.ts` | `installAppMenu` once after the main window | +4 / -1 |
| `ui/src/main/ipc.ts` | `MENU_OPEN_UPDATES_CHANNEL` (a push) | +3 / -0 |
| `ui/src/main/preload.ts` | `onMenuOpenUpdates` before `pasteCaptureImage` | +10 / -0 |
| `ui/src/renderer/src/env.d.ts` | the `onMenuOpenUpdates` type | +1 / -0 |
| `ui/src/renderer/src/components/layout/AppShell.tsx` | `useMenuOpenUpdates()` | +2 / -0 |
| `ui/src/renderer/src/features/settings/SettingsPage.tsx` | the Updates request on mount and by event (with MEU-175's and MEU-176's changes) | +51 / -25 (whole file) |
| `ui/tests/unit/app-menu.test.ts` | AC-179.1 to AC-179.4, AC-179.7 | new, 274 |
| `ui/tests/unit/menu-open-updates.test.ts` | AC-179.5, AC-179.6; D-1629's unmount | new, 221 |
| `ui/tests/e2e/app-menu.test.ts` | AC-179.8 (written, not run) | new, 129 |
| `docs/build-plan/07-distribution.md` | this MEU's Delivered note | +9 / -0 |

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

`approved` at round 1 of loop `ram-execution-2026-11-28-runtime-and-app-menu`, `intent_achieved=yes`, 0 findings, 0 blocking (ledger `usage` 9,368,965; dispatch `ram-exec-r1`, exit 0, receipts `C:/Temp/av-kit/dispatch/ram-exec-r1/receipt.txt` and `ledger-record.txt`). The reviewer's `tested_state` matches the gate's and H1-6b's. The report is `.agent/context/handoffs/2026-11-28-runtime-and-app-menu-implementation-critical-review.md`. H1-7a: `OK: review_mode=execution; round 1 of 6; verdict=approved; open findings=0` (`review-state-check.txt`). H1-7b: `OK: approved at round 1 of 6, 0 open blocking findings` (`exec-review.txt`). The approval covers the delivered part only: the review records AC-179.8 as INCOMPLETE under S7 and does not promote MEU-179, which stays `pending` until rows 6 and 9 run.

---

## Deferred Items

| Item | Kind | Deferred-to | Basis |
|------|------|-------------|-------|
| AC-179.8 (Electron E2E) | INCOMPLETE | rows 6 and 9 rerun when the mini-air has Node 26.13.0 again; MEU-179 stays `pending` and `APP-MENU-NO-UPDATE-ENTRY` open until it passes | S7; task.md B-6 and B-9 |
| Whether the View zoom accelerators or Capture's Ctrl+=/-/0 handler wins | not verified | unchanged from today's default menu, which has the same View roles | plan §Sources, not measured |
| Whether `MenuItem.click()` ignores `enabled`; how the `about` role behaves on Windows | not verified, not relied on | the item is always enabled (D-1625); About is a custom item (D-1624) | plan §Sources and :518 |

### Departures and their basis

- **Plan decisions** D-1620 to D-1627; this MEU's own are D-1624, D-1625 and D-1626. **Execution decisions** D-1628 (MEU-176's) and D-1629 (this MEU's Green teardown repair); see the MEU-175 handoff for the shared list. D-1630 (the gate's full stage recorded on its own under B-9) is the session's; see the same list.
- **No pin changed here.** The channel-count, AC-132.12, `update-ipc`, `app-shell-wiring` and tray pins pass unchanged (`ram-row8-pins.txt`, `ram-row8-tray.txt`).

---

## Decision Log

None.

---

## History

| Event | Date | Agent | Detail |
|-------|------|-------|--------|
| Created | 2026-11-28 | claude-code-local (Claude Opus 5.5) | Handoff after the H1-2 gate, H1-3, H1-4 and H1-5 |
