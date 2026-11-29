---
date: "2026-11-28"
project: "2026-11-28-queue-toolbar-and-theme-fixes"
meu: "MEU-177"
status: "complete"
action_required: "VALIDATE_AND_APPROVE"
template_version: "2.2"
verbosity: "standard"
plan_source: "docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/implementation-plan.md"
build_plan_section: "docs/build-plan/11-page-layout.md §Downloader add status position (residual) (MEU-177, matrix 11.17)"
agent: "claude-code-local (Claude Opus 5.5)"
reviewer: "codex (H1-7 execution review)"
predecessor: "2026-11-28-runtime-and-app-menu-MEU-179-handoff.md"
---

# Handoff: 2026-11-28-queue-toolbar-and-theme-fixes-MEU-177-handoff

> **Status**: `complete`
> **Action Required**: `VALIDATE_AND_APPROVE`

---

## Scope

**MEU**: MEU-177 `gui-downloader-add-status-position` (phase 11, matrix 11.17), from `DOWNLOADER-ADD-STATUS-BELOW-ADVANCED` (triage D-1603, Mat's request), grouped as Session 108 with MEU-178 and MEU-180 (D-1610). This handoff is the first of three: MEU-177 → [MEU-178](2026-11-28-queue-toolbar-and-theme-fixes-MEU-178-handoff.md) → [MEU-180](2026-11-28-queue-toolbar-and-theme-fixes-MEU-180-handoff.md). It also carries the session's shared records: the E2E runs, the gate, the departures and the execution decisions.
**Build Plan Section**: `docs/build-plan/11-page-layout.md` §Downloader add status position (residual), with its `Delivered (Session 108).` note (`11-page-layout.md:267`).
**Predecessor**: [2026-11-28-runtime-and-app-menu-MEU-179-handoff.md](2026-11-28-runtime-and-app-menu-MEU-179-handoff.md). Session 108 ran from `10ca8eb` (`baseline.sha`), and `HEAD` did not move.

- **`STATUS_PLACE` (D-1671).** The Downloader's add status slot, the `add-status` line and the `error-banner`, moved as one unchanged block of 16 lines from after the add form to inside it, between the options row (`quality-select`) and the Advanced `Disclosure`. It sits outside `download-url-section` (the emphasis frame) and outside the Advanced panel.
- **`STATUS_SLOT_KEPT`.** No id was added or removed; the slot keeps `hidden` when empty, and `error-banner` keeps `role="alert"` and `text-error`.
- **The gap test (D-1667).** `downloader-advanced-gap.test.ts` finds the slot as the parent of `add-status` in `measure()`, and AC-159.5's two position lines now say the status sits on the form and above the toggle, because the slot moved. `row-check.py gap-diff` proves no other line changed.
- **Records.** MEU-177 is `ready_for_review`; `DOWNLOADER-ADD-STATUS-BELOW-ADVANCED` is resolved (row 8, finished under D-1686); 11 carries the Delivered note.

**What Mat sees.** On the Downloader page, after Add, the progress or error line appears right under the URL row's options and above the Advanced button, at both window sizes, with Advanced open or closed.

**Plan:** [implementation-plan.md](../../../docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/implementation-plan.md) §Single-statement contracts. **Execution authorization:** `USER_EXPLICIT`, 2026-11-28 ("execute session 108"), under the hand-over of 2026-11-18 ("make the decisions always the recommenations"); E2E host by Mat, 2026-11-28 ("use DELL-7020 fleet member to run E2E testing"). The plan review approved (`.agent/context/handoffs/2026-11-28-queue-toolbar-and-theme-fixes-plan-critical-review.md`). Receipts named by file name alone are in the session's receipts folder (the `2026-11-28-queue-toolbar-and-theme-fixes` folder under `RECEIPTS_DIR`).

---

## Acceptance Criteria

| AC | Type | Description | Source | Test(s) | Status |
|----|------|-------------|--------|---------|--------|
| AC-177.1 | unit (Vitest) | `STATUS_PLACE`: the slot holding `add-status` is inside the add form, after `quality-select` and before `add-advanced-toggle`, inside neither `download-url-section` nor the Advanced panel | Human-approved: 11 Place row (Mat 2026-11-28); triage D-1603; D-1502 | `ui/tests/unit/downloader-page.behavior.test.ts:1743` | ✅ |
| AC-177.2 | unit (Vitest), guard | `STATUS_SLOT_KEPT`: empty slot `hidden` with both placeholders; after an empty Add, `error-banner` has `role="alert"` and `text-error`; every baseline `DOWNLOADER_TEST_IDS` id kept. Passed at Red | Local Canon: 11 Kept row (D-1177) | `ui/tests/unit/downloader-page.behavior.test.ts:1763` | ✅ |
| AC-177.3 | Electron E2E | 1280 x 800, Advanced closed and open: the slot's bottom at or above `add-advanced-toggle`'s top, its top at or below the options row's bottom | Human-approved: 11 Place row; Mat 2026-11-16 | `ui/tests/e2e/downloader-add-status-position.test.ts:104` | ✅ |
| AC-177.4 | Electron E2E | The same at 700 x 650 | As AC-177.3 | `ui/tests/e2e/downloader-add-status-position.test.ts:109` | ✅ |
| AC-177.5 | check | The gap test differs only in `measure()`'s slot lookup, the `toggle` box and AC-159.5's two lines; AC-159.2 to AC-159.5 and AC-172.7 to AC-172.9 pass in row 11 | Local Canon: 11 Gap and Panel rows | gate `gap-diff`; row 11 run | ✅ |
| AC-177.6 | check | 11 §Downloader add status position ends with a `Delivered (Session 108).` note naming `STATUS_PLACE`, D-1671 and the gap-test change; no other byte changes | Local Canon | gate `canon`; `docs/build-plan/11-page-layout.md:267` | ✅ |
| AC-159.5 (cross-ref) | changed expectation | The gap test's AC-159.5 position lines changed with their reason (D-1667); failed at Red, passes in rows 7 and 11 | D-1667 | `ui/tests/e2e/downloader-advanced-gap.test.ts:351` | ✅ |
| AC-178 (cross-ref) | sibling | The AC-178 criteria belong to MEU-178; its handoff carries their evidence | the plan | see the MEU-178 handoff | cross-ref |
| AC-180 (cross-ref) | sibling | The AC-180 criteria belong to MEU-180; its handoff carries their evidence | the plan | see the MEU-180 handoff | cross-ref |
| AC-20 (cross-ref) | pin family | The Downloader ids and class rules: `ui/tests/unit/downloader-page.test.ts`, byte-identical to the baseline and passing | the plan §Test pins | gate `pins-unchanged`, `ui-tests` | ✅ |
| AC-51, AC-65, AC-81 (cross-ref) | pin family | The `test-ids.ts` registry prefix, byte for byte: `ui/tests/unit/layout-primitives.test.ts` and `capture-action-row.test.ts`, unchanged and passing; `test-ids.ts` only gains `QUEUE_TOOLBAR_LINE` after the prefix | the plan §Test pins | gate `pins-unchanged`, `ids-kept`, `ui-tests` | ✅ |
| AC-126 (cross-ref) | pin family | The light accent floor: `ui/tests/unit/light-accent-contrast.test.ts`, unchanged and passing with the new light error colour | the plan §Test pins | gate `pins-unchanged`, `ui-tests` | ✅ |
| §Test pins (cross-ref) | pin | `ui/tests/unit/downloader-page.test.ts`, `layout-primitives.test.ts`, `capture-action-row.test.ts`, `ui/tests/e2e/downloader-advanced-affordance.test.ts` and `entry-emphasis.test.ts` are byte-identical to the baseline and pass | the plan §Test pins | gate `pins-unchanged`, `ui-tests`; row 11 run | ✅ |

<!-- CACHE BOUNDARY -->

---

## Evidence

### FAIL_TO_PASS

AC-177.1 failed at row 1 (`qtt-row1-red.txt`: `Tests  1 failed | 70 passed (71)`, with the AC-177.2 guard passing) and passes at row 5 (`qtt-row5-unit.txt`: `Test Files  7 passed (7)`, `Tests  142 passed (142)`). AC-177.3, AC-177.4 and AC-159.5 failed at row 4's Red on DELL-7020 and pass in rows 7 and 11. AC-177.2 is a guard and is not listed.

| Test | Red Output (hash/snippet) | Green Output | File:Line |
|------|---------------------------|--------------|-----------|
| AC-177.1 | Row 1: `AssertionError: expected false to be true` (the slot is not inside the form) | Row 5: `Tests  142 passed (142)` | `ui/tests/unit/downloader-page.behavior.test.ts:1743` |
| AC-177.3 | Row 4: `toBeLessThanOrEqual`, expected <= 309.14… (the slot below Advanced) | Rows 7 and 11: passed | `ui/tests/e2e/downloader-add-status-position.test.ts:104` |
| AC-177.4 | Row 4: `toBeLessThanOrEqual` | Rows 7 and 11: passed | `ui/tests/e2e/downloader-add-status-position.test.ts:109` |
| AC-159.5 | Row 4: `toBeLessThanOrEqual` (the changed position line) | Rows 7 and 11: passed | `ui/tests/e2e/downloader-advanced-gap.test.ts:351` |

The Red files are byte-equal to their records (gate `red-unchanged`).

### E2E runs (DELL-7020)

| Row | Snapshot | Tool's last line (`qtt-row<N>-run.txt`) | Check | Outcome |
|-----|----------|------------------------------------------|-------|---------|
| 4 (Red) | `6b2b7d6`, 11 paths | `e2e-remote: new-failures exit=40 run=r20261129T002507Z-6b2b7d6` | `remote-check red: 19 problem(s)`, all on the 8 host rows | Every planned Red failed by an expect; guards passed (D-1685) |
| 7 (interim) | `4c82d19`, 15 paths | `e2e-remote: new-failures exit=40 run=r20261129T004250Z-4c82d19` | `remote-check interim: 19 problem(s)`, the same 8 host rows | MEU-177 and MEU-180 titles pass; MEU-178 titles and AC-52.6 still fail as planned (D-1669) |
| 11 (Green) | `9094ca3`, 22 paths, bound | `e2e-remote: new-failures exit=40 run=r20261129T005550Z-9094ca3` | `remote-check green: 2 problem(s)`, both from the 8 host rows; `host-parity: 0 problem(s)` | tests 307, expected 299, unexpected 2, skipped 6; every planned title passed (D-1685, D-1688) |

All three runs ran on DELL-7020 (D-1684), not the mini-air the H1-6 cell names: the mini-air's host check refused `node-version` (exit 25) before rows 4 and 7. The run folder is the `run=` value above, under the e2e-remote receipts root. The 8 host rows are the same in all three runs, with the same status and first error: `capture-picker.test.ts` "region picker confirm publishes and registers the capture" and "the sidecar stub writes a real PNG when told to confirm" (unexpected; the picker stub exits 2147516547 because DELL-7020 has no .NET runtime), and six clipboard specs skipped because `known-failures.json` gates them only for the `mini-air` label (`capture-system-clipboard.test.ts` AC-88.12 and AC-132.23; `copy-system-clipboard.test.ts` C1-5, AC-71.15 (b), AC-71.15 (d) and AC-176.5). No file of this plan holds any of them. Each snapshot carried only this plan's `ui/` paths, so none carried a path of another session (D-1670); `snapshot-commit verify: bound` for each.

### Commands Executed

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "qtt-0-baseline", "command": "$env:ELECTRON_RUN_AS_NODE=$null; rtk proxy pwsh -NoProfile -File docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/baseline.ps1 *> C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-baseline.txt (task.md row 0 Validation cell)", "scope": "Row 0: baseline.sha, the scope, pins, line endings, dirty-file hashes and the strip choice before any edit", "phase": "static", "exit_code": 0, "result": "pass", "tested_state": "HEAD 10ca8eb (baseline.sha), before row 1", "output": "qtt-baseline.txt: HEAD 10ca8eb recorded, 20 dirty paths (all this session's), 0 outside scope, 89 scope paths, 37 pins; selftests row-check 79/79, remote-check 33/33, red-check 159, eol-check 24; ruff clean; strip-choice.txt A (D-1661)"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "qtt-1-red-unit", "command": "$env:ELECTRON_RUN_AS_NODE=$null; vitest run tests/unit/downloader-page.behavior.test.ts, then red-check.py and appended-only (task.md row 1 Validation cell); receipts C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row1-red.txt", "scope": "Row 1 Red: AC-177.1 fails by assertion; the AC-177.2 guard passes", "phase": "red", "exit_code": 1, "result": "fail", "tested_state": "HEAD 10ca8eb (baseline.sha) plus rows 0 and 1", "output": "qtt-row1-red.txt: Tests  1 failed | 70 passed (71); red-check 0 problems; red-record hash ccc232eb…"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "qtt-5-green-unit", "command": "$env:ELECTRON_RUN_AS_NODE=$null; vitest run on the row 5 files, typecheck, lint, appended-only, red-unchanged, pins-unchanged, ids-kept, eol-check (task.md row 5 Validation cell); receipts C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row5-unit.txt", "scope": "Row 5 Green: STATUS_PLACE by a byte move of the slot block", "phase": "green", "exit_code": 0, "result": "pass", "tested_state": "HEAD 10ca8eb (baseline.sha) plus rows 0 to 5", "output": "qtt-row5-unit.txt: Test Files  7 passed (7); Tests  142 passed (142); typecheck and lint 0; every row-check 0 problem(s)"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "qtt-4-e2e-red", "command": "$env:ELECTRON_RUN_AS_NODE=$null; AVKIT_E2E_HOST_CONFIG=~/.config/av-kit/e2e-host-dell-7020.json; snapshot-commit.py, then the e2e-remote run on DELL-7020 and remote-check.py red (task.md row 4 Validation cell, host per D-1684); receipts C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row4-run.txt, C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row4-remote-check.txt, C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row4-snapshot.json", "scope": "Row 4 Red on DELL-7020: the new E2E specs and the three changed expectations fail by an expect before any product edit; AC-178.9 and AC-159.2 to AC-159.4 pass", "phase": "red", "exit_code": 1, "result": "fail", "tested_state": "HEAD 10ca8eb (baseline.sha) plus rows 0 to 3; snapshot 6b2b7d6 (11 paths, all this plan's ui/tests files)", "output": "qtt-row4-run.txt: e2e-remote: new-failures exit=40 run=r20261129T002507Z-6b2b7d6. AC-177.3, AC-177.4, AC-178.8 (8), AC-178.10 (4), AC-180.6, AC-159.5 and AC-52.6 (both files) failed by an expect; AC-178.9 passed 4 times. qtt-row4-remote-check.txt: remote-check red: 19 problem(s), all on the 8 DELL-7020 host rows (D-1685)"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "qtt-7-e2e-interim", "command": "$env:ELECTRON_RUN_AS_NODE=$null; AVKIT_E2E_HOST_CONFIG=~/.config/av-kit/e2e-host-dell-7020.json; snapshot-commit.py, then the e2e-remote run on DELL-7020 and remote-check.py interim (task.md row 7 Validation cell, host per D-1684); receipts C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row7-run.txt, C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row7-remote-check.txt, C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row7-snapshot.json", "scope": "Row 7 interim on DELL-7020, on the snapshot with the MEU-177 and MEU-180 Greens: their E2E titles pass; the MEU-178 titles and AC-52.6 still fail as planned (D-1669)", "phase": "runtime", "exit_code": 1, "result": "fail", "tested_state": "HEAD 10ca8eb (baseline.sha) plus rows 0 to 6; snapshot 4c82d19 (15 paths, all this plan's ui/ files)", "output": "qtt-row7-run.txt: e2e-remote: new-failures exit=40 run=r20261129T004250Z-4c82d19. AC-177.3, AC-177.4, AC-159.2 to AC-159.5, AC-180.6, AC-171.7 to AC-171.9 and AC-172.7 to AC-172.9 passed. remote-check interim: 19 problem(s), all on the same 8 host rows with row 4's statuses; passed under D-1685"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "qtt-11-e2e-green", "command": "$env:ELECTRON_RUN_AS_NODE=$null; AVKIT_E2E_HOST_CONFIG=~/.config/av-kit/e2e-host-dell-7020.json; snapshot-commit.py, then the e2e-remote run on DELL-7020 and remote-check.py green (task.md row 11 Validation cell, host per D-1684); receipts C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row11-run.txt, C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row11-remote-check.txt, C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row11-snapshot.json; then docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/host-parity.py --run-receipt C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row11-run.txt --snapshot C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row11-snapshot.json --baseline-receipt C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-row4-run.txt (gate step e2e-remote, D-1688)", "scope": "Row 11 Green on DELL-7020: every planned E2E title passes; the only rows outside are the 8 host rows of row 4, unchanged", "phase": "runtime", "exit_code": 0, "result": "pass", "tested_state": "HEAD 10ca8eb (baseline.sha) plus rows 0 to 10; snapshot 9094ca3a688a8b6d43da8339958bc312dfe3ef90 (22 paths, all this plan's ui/ files), bound", "output": "qtt-row11-run.txt: e2e-remote: new-failures exit=40 run=r20261129T005550Z-9094ca3; tests 307, expected 299, unexpected 2, skipped 6. AC-177.3, AC-177.4, AC-159.2 to AC-159.5, AC-180.6, AC-178.8 (8), AC-178.9 (4), AC-178.10 (4), AC-52.6 (4), AC-155.12, AC-155.15, AC-171.7 to AC-171.9, AC-172.7 to AC-172.9 passed; transcript-queue.test.ts 11 tests, 0 not passed. host-parity: 8 new row(s) checked against the baseline run; host-parity: 0 problem(s)"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "qtt-h1-2-session-gate", "command": "$env:ELECTRON_RUN_AS_NODE=$null; rtk proxy pwsh -NoProfile -File docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/session-gate.ps1 (task.md H1-2, run 3); output C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-gate-h1.txt, step receipts C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-D6-<step>.txt", "scope": "H1-2 session gate, run 3: identity before, 31 static steps, targeted Vitest, 6 fresh full steps (ui-tests, ui-build, state-render, issues-render, e2e-remote, snapshot-bound), identity after", "phase": "full", "exit_code": 0, "result": "pass", "tested_state": "10ca8ebf0fcf8fd32c722c5104e8496f10d1d38a+2626677b741431dc4c45c654c7d7d8af91e5afe0a0953653a87207fa93838055", "output": "qtt-gate-h1.txt: 40 steps exit 0; targeted Test Files 24 passed (24), Tests 393 passed (393); ui-tests Test Files 171 passed (171), Tests 1842 passed (1842); e2e-remote host-parity: 0 problem(s); snapshot-commit verify: bound; tested_state before = after; last line session-gate: all steps exit 0", "fresh": true, "snapshot": false}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "qtt-h1-3-render-status", "command": "rtk proxy uv run python tools/meu_status.py render --check *> C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-render-check.txt; meu_status.py get MEU-177, MEU-178, MEU-180 (receipts C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-h13-status-177.txt, -178.txt, -180.txt)", "scope": "H1-3: SSOT render and the three MEU statuses", "phase": "static", "exit_code": 0, "result": "pass", "tested_state": "10ca8ebf0fcf8fd32c722c5104e8496f10d1d38a+2626677b741431dc4c45c654c7d7d8af91e5afe0a0953653a87207fa93838055", "output": "qtt-render-check.txt: Drift check passed — SSOT loaded (180 MEUs, 12 phases), rendered regions match on-disk content; MEU-177, MEU-178 and MEU-180 status ready_for_review"}
```

```json
{"schema_version": "evidence.v1", "cwd": "P:/av-kit", "check_id": "qtt-h1-4-api-skip", "command": "rtk proxy uv run python docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/row-check.py api-skip *> C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-api-skip.txt", "scope": "H1-4: no written path under packages/ or mcp-server/, so OpenAPI, pytest and the mcp-server tests are skipped", "phase": "static", "exit_code": 0, "result": "pass", "tested_state": "10ca8ebf0fcf8fd32c722c5104e8496f10d1d38a+2626677b741431dc4c45c654c7d7d8af91e5afe0a0953653a87207fa93838055", "output": "qtt-api-skip.txt: api-skip: 59 written path(s), 0 under packages/, mcp-server/; row-check api-skip: 0 problem(s)"}
```

### Quality Gate Results

H1-2 ran `session-gate.ps1` three times. Run 1 stopped at `home-path`: D-1684's text named the DELL-7020 host config by its full home path; it now reads `~/.config/av-kit/e2e-host-dell-7020.json`. Run 2 stopped at `fixture-edit-selftest`: its `run()` cases copied the live fixture, which row 3 edits, into their row-0 temp folders (D-1689). Both fixes touched only plan files. Run 3 is the gate of record: 40 steps exit 0, last line `session-gate: all steps exit 0`. Its output is `qtt-gate-h1.txt`, and each step's receipt is `qtt-D6-<step>.txt`.

| Step | Stage | Exit | Decisive line |
|------|-------|------|---------------|
| `identity-before` | identity | 0 | tested_state 10ca8ebf…+2626677b… |
| `ui-types`, `ui-lint` | static | 0 | no errors; no problems |
| `task-contract` | static | 0 | `OK: 30 row(s)`, 28 fully checked, 2 exempt (H1-5, H2-1) |
| `scope-paths` | static | 0 | `scope: 58 changed, 58 in scope, 0 note(s)` |
| `line-endings` | static | 0 | `eol-check: 75 scope path(s), 0 problem(s)` |
| `home-path` | static | 0 | `check_home_path: ok files=3207 allowlisted=60 nul=45` |
| `pins-unchanged`, `red-unchanged`, `appended-only` | static | 0 | `0 problem(s)` each |
| `strip` | static | 0 | dark 10.358 / 7.984 / 4.190 / 1.290, light 12.418 / 10.073 / 4.304 / 1.091 (label / hover / edge / step) |
| `error-token` | static | 0 | light `#b91c1c` 5.991 on `--color-bg`, 6.470 on `--color-surface-0`, 5.492 on `--color-emphasis`; dark line row-0 bytes |
| `gap-diff`, `ac52-diff`, `fixture` | static | 0 | `0 problem(s)` each; the AC-52.6 line inverted once per file; fixture `e8cc64f6…` as planned |
| `transcript-unchanged`, `ids-kept`, `help-images` | static | 0 | `0 problem(s)` each; `help-images: 0 other changed image(s)` |
| `canon`, `register` | static | 0 | `row-check canon: 0 problem(s)`; `row-check register: 0 problem(s)` |
| the 10 plan selftests | static | 0 | row-check, remote-check, host-parity, fixture-edit, eol-check, host-wait, identity, load-run, red-check, snapshot: 0 wrong |
| `py-format`, `py-lint` | static | 0 | `13 files already formatted`; `All checks passed!` |
| `targeted` | targeted | 0 | `Test Files  24 passed (24)`; `Tests  393 passed (393)` |
| `ui-tests` | full | 0 | `Test Files  171 passed (171)`; `Tests  1842 passed (1842)` |
| `ui-build` | full | 0 | `built in 4.23s` |
| `state-render`, `issues-render` | full | 0 | `Drift check passed`; `OK: known-issues.md is up-to-date` |
| `e2e-remote` | full | 0 | `host-parity: 8 new row(s) checked against the baseline run`; `host-parity: 0 problem(s)` |
| `snapshot-bound` | full | 0 | `snapshot-commit verify: bound` |
| `identity-after` | identity | 0 | `tested_state before=… after=…`, equal |

`tested_state` is `10ca8ebf0fcf8fd32c722c5104e8496f10d1d38a+2626677b741431dc4c45c654c7d7d8af91e5afe0a0953653a87207fa93838055` before the gate, after it, and when H1-3 re-derived it. Skipped with their reasons: pytest, the `mcp-server` tests and OpenAPI (H1-4: no written path under `packages/` or `mcp-server/`), and the dev PC's `test:e2e` (grouping D-1612; the E2E ran on DELL-7020). No step excuses a failing test by name. H1-3: `render --check` passed and all three MEUs are `ready_for_review`. H1-5: the template and the newest peer handoffs (Session 107's MEU-179 and MEU-175) were read.

---

## Changed Files

Counts are added / removed lines against `HEAD` `10ca8eb` (`git diff --numstat --ignore-cr-at-eol HEAD`); a new file's count is its line count. Row 0's dirty paths were only this plan's files, its plan review and the mockup.

| File | Change | Added / removed |
|------|--------|-----------------|
| `ui/src/renderer/src/features/downloader/DownloaderPage.tsx` | MEU-177: the status slot moved between the options row and Advanced | +16 / -16 |
| `ui/src/renderer/src/components/queue/QueueToolbar.tsx` | MEU-178: root `relative inline-flex self-start`, `TOOLBAR_START` | +3 / -3 |
| `ui/src/renderer/src/components/queue/QueueHeaderRow.tsx` | MEU-178: the `queue-toolbar-line` strip first, then the selection header | +13 / -7 |
| `ui/src/renderer/src/styles.css` | MEU-178: two strip tokens per theme and `.queue-toolbar-strip`; MEU-180: light `--color-error` `#b91c1c` | +12 / -1 |
| `ui/src/renderer/src/components/help/HelpCard.tsx` | MEU-180: `text-muted` → `text-fg-muted` | +3 / -3 |
| `ui/src/renderer/src/lib/theme.ts` | MEU-180: `BOOT_USER_WINS` | +14 / -2 |
| `ui/src/renderer/src/assets/help/{downloader,convert}-{dark,light}.webp`, `manifest.json` | Row 10 retake | 4 binary; +6 / -6 |
| `ui/tests/unit/downloader-page.behavior.test.ts` | AC-177.1, AC-177.2 (one appended block) | +73 / -0 |
| `ui/tests/unit/queue-toolbar-strip.test.ts` | AC-178.1 to AC-178.5 | new, 291 |
| `ui/tests/unit/theme-text-and-boot.test.tsx` | AC-180.1 to AC-180.3, AC-180.5 | new, 344 |
| `ui/tests/unit/fixtures/queue-slot-baseline.json` | AC-55.2 header (D-1668) | +1 / -1 |
| `ui/tests/e2e/downloader-add-status-position.test.ts` | AC-177.3, AC-177.4 | new, 112 |
| `ui/tests/e2e/queue-toolbar-start.test.ts` | AC-178.8 to AC-178.10 | new, 370 |
| `ui/tests/e2e/theme-boot-answer.test.ts` | AC-180.6 | new, 128 |
| `ui/tests/e2e/downloader-advanced-gap.test.ts` | `measure()`'s slot lookup and AC-159.5's position lines (D-1667) | +9 / -5 |
| `ui/tests/e2e/download-queue.test.ts`, `convert-queue.test.ts` | AC-52.6, one inverted line each (D-1667) | +1 / -1 each |
| `ui/tests/e2e/test-ids.ts` | `QUEUE_TOOLBAR_LINE` | +2 / -0 |
| `docs/build-plan/11-page-layout.md`, `10-queue-card-ui.md`, `06-gui.md` | the three `Delivered (Session 108).` notes | +7 / -0; +8 / -0; +9 / -0 |
| `.agent/context/known-issues.yaml`, `known-issues.md` | five issues resolved, then rendered | +30 / -5; +3 / -8 |
| `.agent/context/meu-status.yaml`, `meu-registry.md`, `docs/BUILD_PLAN.md` | the three MEUs `ready_for_review`, then rendered | +12 / -12; +3 / -3; +1 / -1 |
| `.agent/context/grouping/2026-11-28-dev-runtime-and-ui-polish-session-grouping.md` | the Session 108 row | +1 / -1 |
| `.agent/context/current-focus.md` | the Session 108 entry (H1-3) | +3 / -0 |

The plan folder's scripts, the plan review and the mockup are new and untracked with the plan. Nothing is committed or staged.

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

`approved` at round 1 of loop `qtt-execution-2026-11-28-queue-toolbar-and-theme-fixes`, `intent_achieved=yes`, 0 findings, 0 blocking (ledger `usage` 11,816,181; dispatch `qtt-exec-r1`, exit 0, receipts `C:/Temp/av-kit/dispatch/qtt-exec-r1/receipt.txt` and `ledger-record.txt`). The reviewer's `tested_state` matches the gate's and H1-6b's. Its own probes covered the moved slot bytes, the strip tokens and floors, the fixture transform, the help images, `BOOT_USER_WINS` and `CLASS_TOKEN_CHECK` in memory, and a negative host-parity case that rejects one failed title of this plan's own files. The report is `.agent/context/handoffs/2026-11-28-queue-toolbar-and-theme-fixes-implementation-critical-review.md`. H1-7a: `OK: review_mode=execution; round 1 of 6; verdict=approved; open findings=0` (`review-state-check.txt`). H1-7b: `OK: approved at round 1 of 6, 0 open blocking findings` (`exec-review.txt`).

---

## Deferred Items

| Item | Kind | Deferred-to | Basis |
|------|------|-------------|-------|
| DELL-7020 host parity: a gated `known-failures.json` entry for the `dell-7020` label and the .NET 8 Desktop Runtime on DELL-7020 | finding | Mat | D-1685: this session neither edits `known-failures.json` nor installs a runtime on a fleet machine |
| Commit and push | out-of-scope | — | Only on Mat's direction (H2) |

### Departures and their basis

- **Plan decisions D-1660 to D-1673** (in the plan's YAML). D-1661 is human: Mat's go, "execute session 108", named no candidate, so the plan reads it as A, the emphasis band. The others are `autonomous` under Mat's hand-over of 2026-11-18 ("make the decisions always the recommenations"). D-1669: three E2E runs from snapshots, Red (row 4), interim (row 7) and Green (row 11). D-1670: the paths listed under Lane Ownership; the snapshots carried only this plan's `ui/` files (rows 4, 7 and 11: 11, 15 and 22 paths), so no path of another session. D-1672: the session runs as the grouping's P3 while the registry rows say P2; the bands are not edited, and the discrepancy is reported here for Mat.
- **Execution decisions D-1680 to D-1689** (appended to the plan's YAML, `stage: execution`). D-1680: the class-token scan skips `white` and `black` with `transparent`, `current` and `inherit`. D-1681: `eol-check.py` lets a moved line keep its row-0 ending. D-1682: row 6's `fail-only` ran by hand on the same receipt, because the cell exits on the full suite's planned non-zero code first. D-1683: row 8 held MEU-177's status and the two E2E-proved issues while the E2E was blocked. D-1684 (human: Mat, 2026-11-28, "use DELL-7020 fleet member to run E2E testing"): rows 4, 7 and 11 run on DELL-7020 with a portable Node 26.13.0 (SHA-256 checked) and ffmpeg under the host's E2E root; the fleet Node is untouched. D-1685: the 8 DELL-7020 host rows are accepted when they repeat with the same status, and become a finding. D-1686: row 8's held part was finished after rows 4 and 7. D-1687: the 10 note was rewritten to the outcome before row 12. D-1688: the gate's `e2e-remote` step applies D-1685 through `host-parity.py`, which names no test. D-1689: the selftest fix of gate run 2, with the home-path fix of run 1.
- **Host.** The H1-6 cell names the mini-air for rows 4, 7 and 11; they ran on DELL-7020 under D-1684, because the mini-air's Node is 24.21.0 (B-4, B-7).
- **How the rows ran.** Each row ran its `task.md` Validation cell through pwsh with `ELECTRON_RUN_AS_NODE` cleared. The only Electron on the dev PC was row 10's `help:shots` (D-1665). No user data, cookie or browser profile was read.
- **Line endings.** `known-issues.yaml`, `known-issues.md`, the three build-plan files and `current-focus.md` keep CRLF; a moved line in a mixed-ending product file keeps its own ending (D-1681); new files are LF (gate `line-endings`).
- **D-1671 and the gap test (this MEU).** The slot block moved unchanged, with no new id; tests find it as the parent of `add-status`. The gap test's `measure()` lookup and AC-159.5's two position lines changed because the slot's place changed, which is what Mat asked for ("the progress message needs to be above the Advanced button"); `gap-diff` proves nothing else changed, and AC-159.2 to AC-159.4 pass unchanged in all three runs.

---

## Decision Log

None.

---

## History

| Event | Date | Agent | Detail |
|-------|------|-------|--------|
| Created | 2026-11-28 | claude-code-local (Claude Opus 5.5) | Handoff after the H1-2 gate, H1-3, H1-4 and H1-5 |
