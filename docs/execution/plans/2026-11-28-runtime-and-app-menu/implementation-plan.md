---
project: "2026-11-28-runtime-and-app-menu"
date: "2026-11-28"
source: "docs/build-plan/02-infrastructure.md §Residuals registered 2026-11-28; docs/build-plan/07-distribution.md §app-menu-update-entry-residual"
grouping_source: ".agent/context/grouping/2026-11-28-dev-runtime-and-ui-polish-session-grouping.md"
meus: ["MEU-175", "MEU-176", "MEU-179"]
status: "draft"
template_version: "2.3"
---

# Implementation Plan: the dev app finds the repo's Deno, the runtime row links to Deno's releases, and the app menu has About and Check for updates

> **Project:** `2026-11-28-runtime-and-app-menu` (Session 107 of the 2026-11-28 grouping, P2)
> **Build Plan Section(s):** `docs/build-plan/02-infrastructure.md:677-709` (anchors `dev-js-runtime-residual`, `js-runtime-download-link-residual`); `docs/build-plan/07-distribution.md:463-481` (anchor `app-menu-update-entry-residual`); matrix rows 2.13, 2.14 and 7.12 (`docs/build-plan/build-priority-matrix.md:37`, `:38`, `:108`)
> **Status:** draft. `plan_to_exec_gate: human`. Execution approval (S1, written at row 0 on 2026-11-28): the plan review approved this plan at round 1 (loop `s107-plan-2026-11-28-runtime-and-app-menu`, `.agent/context/handoffs/2026-11-28-runtime-and-app-menu-plan-critical-review.md`, no findings; its two non-blocking notes are carried into rows 1 and 8); Mat gave the word to execute on 2026-11-28, 'execute session 107' (`b1d467ba/fdf05870-e932-4aee-8d72-a2f48fa85552`). Execution commits nothing and pushes nothing.

**Run parameters:** decisions=hdp · commit_plan=false · exec_after_plan=false · commit_exec=false · push=never · authorization=b1d467ba/f90b9c50-dc1c-485e-85ac-c824051aaa99 (Mat, 2026-11-28: "create the plans in parallel"), after the grouping ordered in b1d467ba/764163c3-33a1-4ac9-9813-0ceda40500ef and its scoping review in b1d467ba/4163e37c-4e52-43f7-9445-8b5a7129aa7f.

Decisions are autonomous under USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. M-class items (security, credentials, publishing, irreversible) stay open rows for Mat; this plan has none open of its own (§Decision Log).

## Goal

**Goal anchor:** a developer who runs the app from a clone gets the repo's Deno without setting a path, the Settings row that says no runtime was found tells the user where to get Deno, and the window's menu bar has a Help menu with About av-kit and Check for updates.

**Why.** Three registered issues from Mat's checks on 2026-11-28:

- `DEV-APP-NO-JS-RUNTIME` (D-1601, `.agent/context/known-issues.yaml:6951`): the dev app finds no JavaScript runtime, so adding a video in cookie mode fails in the dev run, the path Mat checks by hand. The workaround (grouping `:68`) is to set the Deno path to `packaging/deno-win64/deno.exe`.
- `SETTINGS-JS-RUNTIME-NO-DOWNLOAD-LINK` (D-1602, `known-issues.yaml:7062`): Mat, 2026-11-28, "there should be link to download like for eSpeak NG".
- `APP-MENU-NO-UPDATE-ENTRY` (D-1605, `known-issues.yaml:7026`): Mat, 2026-11-28, "What happened to the udpdate feature? I don't see any update option. Usuaull it should be next to the Window dropdown menu in About dropdown".

**What the code and the sources show** (plan-time reads at `HEAD` `b4d11f3`, 2026-11-28):

- `packages/api/src/avkit_api/wiring.py:120-124` (CRLF): `bundled_deno()` returns `None` when `sys.frozen` is unset, else `Path(sys.executable).resolve().parent.parent / "deno" / "deno.exe"`. `:164` builds `JsRuntimeLocator(lambda: settings.get("downloader", "deno_path"), bundled_deno())`. `Path(wiring.__file__).resolve().parents[4]` is `P:\av-kit` (checked at plan time). `packaging/deno-win64/deno.exe` exists on the dev PC and is git-ignored (`.gitignore:36`, D-649); `tools/fetch_deno_windows.ps1:8` pins Deno 2.9.8 by SHA.
- `packages/infrastructure/src/avkit_infra/youtube/js_runtime.py:21` (LF): `JsRuntimeSource = Literal["setting", "bundled", "path"]`; `:63-94` the order setting, bundled, `PATH` (Human-approved, grouping D-540). `packages/api/src/avkit_api/schemas/health.py:44-58` `JsRuntimeOut.source` and `SettingsPage.tsx:82-89` `JsRuntimeDependency` carry the same three values.
- `tests/unit/test_fetch_deno.py:210-215` asserts `wiring.bundled_deno() is None` when not frozen. On the dev PC that test would see the real repo copy after the change, so its setup gains a fake repo root (setup repair, row 2, the assertion unchanged). `tests/integration/test_js_runtime_wiring.py:89-91` and `tests/e2e/test_api_js_runtime.py:66-68` replace `wiring.bundled_deno` and are not affected.
- `README.md:199-213` (CRLF) §Build from source lists `uv sync --all-packages`, `npm install`, `npm run build:picker`, `npm run dev`, and no Deno step.
- `ui/src/renderer/src/features/settings/SettingsPage.tsx` (CRLF): `:93` `ESPEAK_RELEASES_URL`; `:143-165` `JsRuntimeRow` (`li data-testid="deps-js-runtime-row"`, the missing sentence "No JavaScript runtime found: yt-dlp runs without one, and some YouTube formats may be missing. Set a Deno path, or install Deno 2.3 or later."); `:167-202` `EspeakRow` with the guidance `div data-testid="tts-espeak-guidance"`, a `font-mono select-all` URL span and the ghost `Copy link` button `tts-espeak-copy-link-btn` that calls `window.api.writeClipboardText(URL)`; `:137-141` is EspeakRow's JSDoc, standing above `JsRuntimeRow`; `:1229` mounts `JsRuntimeRow` only when `depsQuery.data?.js_runtime`; `:427-442` the `SETTINGS_EVENTS` listener effect; `:447` `focusSection` calls `revealSection`.
- `ui/src/main/index.ts` (CRLF, 779 lines): no `Menu` import (`:8`); `:512-513` `deps.appUpdater`; `:533-543` `app.whenReady()` then `startAppUpdater`; `:544-557` the main `BrowserWindow`; `:650-656` `startCaptureTray`. The app sets no application menu, so Electron's default menu shows (File, Edit, View, Window, Help with Electron's links). `ui/src/main/capture-tray.ts` is the only `Menu` user and exposes `__AVKIT_E2E_TRAY__` under `AVKIT_E2E=1` (`:49-53`).
- `ui/src/main/app-updater.ts:417-423`: `check()` runs a check only when `enabled && !busy()` and returns the state; `:214` `enabled = deps.isPackaged || deps.seam !== null`, so in a dev run the state is `disabled` and `check()` changes nothing. `ipc.ts:511-514` `update-check` calls `deps.appUpdater.check()`.
- `ui/src/main/ipc.ts` (CRLF) `:20-46` `RENDERER_TO_MAIN_CHANNELS` (25, pinned by `toHaveLength(25)` in four tests); `:49` `UPDATE_STATE_CHANNEL`, a main-to-renderer push. `preload.ts` (CRLF) `API_KEYS` `:3-32` end with `'pasteCaptureImage'`, which AC-132.12 (`capture-paste-main.test.ts:469-474`) requires last.
- `ui/src/renderer/src/lib/shell-nav.ts` (LF): `navigateShell`, `currentRoute`, `createHeldRequest` (HELD_REQUEST, MEU-158, D-1175). `features/settings/settings-commands.ts:25-53` uses it for F1 (`HELP_HOLD`).
- `ui/src/renderer/src/features/settings/UpdatesCard.tsx` (LF): section `data-testid="updates-settings"`, `data-settings-section="updates"`; in the `disabled` state it reads "Updates run in the installed app" and `settings-update-check` is disabled.

## Context Tool Decision

```yaml
context_tool_decision:
  phase: planning
  eligible_tools: []
  decision: not_applicable
  eligibility_basis: "graphify-out/ and ui/graphify-out/ are absent (2026-11-28). The surfaces were read directly at plan time: wiring.py, js_runtime.py, the health schema, SettingsPage.tsx, UpdatesCard.tsx, the main process (index.ts, ipc.ts, preload.ts, app-updater.ts, capture-tray.ts), shell-nav.ts and the pinned tests."
  human_message_reference: null
```

## Harness, driver and reviewer route

- Driver: Claude Code (`.agent/docs/harness-profiles.md`); the Claude block of `.agent/context/harness.local.md` applies.
- Commands: PROFILE D6 argv (`.agent/docs/commands.md`) through `rtk proxy` with the receipt pattern. Vitest runs from pwsh with `Set-Location 'P:\av-kit\ui'`, never from the Bash tool. `ELECTRON_RUN_AS_NODE` is cleared in every cell.
- Electron runs only on the mini-air host through `tools/e2e_remote.py` (run book `.agent/docs/e2e-remote-host.md`; grouping D-1612, USER_EXPLICIT 2026-11-26 'use fleet member mini air for E2E testing during execution'). No row starts Electron on the dev PC.
- Independent review: Codex through `tools/Invoke-CodexDispatch.ps1` (task H1-7), with `AGENT_MODEL_REGISTRY_HOME=P:/.agent`. Fallback reviewer: Mat. The implementer never authors a verdict.

## Handoff Set

- `.agent/context/handoffs/2026-11-28-runtime-and-app-menu-MEU-175-handoff.md`
- `.agent/context/handoffs/2026-11-28-runtime-and-app-menu-MEU-176-handoff.md`
- `.agent/context/handoffs/2026-11-28-runtime-and-app-menu-MEU-179-handoff.md`
- Rolling reviews: `.agent/context/handoffs/2026-11-28-runtime-and-app-menu-plan-critical-review.md` and `.agent/context/handoffs/2026-11-28-runtime-and-app-menu-implementation-critical-review.md`
- Reflection: `docs/execution/reflections/2026-11-28-runtime-and-app-menu-reflection.md`

## Work Packages

| ID | Work | depends_on | context_strategy | durable_outputs |
|---|---|---|---|---|
| WP0 | Baseline, plan-local checkers | — | shared | `baseline.*`, the copied scripts |
| WP1 | MEU-175: the unfrozen fallback, the test setup repair, the README step, the dev-backend script | WP0 | shared | `wiring.py`, `test_dev_deno_fallback.py`, `README.md`, `dev-backend-check.py` receipt |
| WP2 | MEU-176: one shared copy-link piece, the runtime row's link and dev sentence | WP0 | shared | `CopyLinkGuidance.tsx`, `SettingsPage.tsx` |
| WP3 | MEU-179: the app menu module, its wiring, the open-Updates push and its renderer hook | WP0 | compact_continue | `app-menu.ts`, `index.ts`, `ipc.ts`, `preload.ts`, `updates-open.ts` |
| WP4 | Electron E2E on mini-air: Red on the specs, then Green | WP1, WP2, WP3 | shared | two run ids, `ram-row6-*`, `ram-row9-*` |
| WP5 | Canon, the three issues, status, closeout | WP4 | shared | 02, 06, 07 texts; the issues; the handoffs |

## Lane Ownership

The grouping's `owns` list for `runtime-and-app-menu` (tier 1; Session 108 is tier 2 and shares `06-gui.md`, executing after this session):

```yaml
owns:
  - packages/api/src/avkit_api/wiring.py
  - packages/infrastructure/src/avkit_infra/youtube/js_runtime.py
  - packages/core/src/avkit_core/services/health.py
  - packages/api/src/avkit_api/schemas/health.py
  - openapi.committed.json
  - README.md
  - ui/src/renderer/src/features/settings/
  - ui/src/main/
  - docs/build-plan/02-infrastructure.md
  - docs/build-plan/06-gui.md
  - docs/build-plan/07-distribution.md
  - docs/execution/plans/2026-11-28-runtime-and-app-menu/
```

Under D-1620 (A) this plan changes none of `js_runtime.py`, `services/health.py`, `schemas/health.py` or `openapi.committed.json`; they stay in the list because the grouping named them for option B.

**Paths this plan needs that the list does not name** (tests, one shell mount, one type file, and the closeout files every session writes):

- `ui/src/renderer/src/components/layout/AppShell.tsx` (CRLF): one call that mounts the menu's open-Updates listener (`useMenuOpenUpdates()`), next to the window listeners at `:216`. No other line changes.
- `ui/src/renderer/src/env.d.ts` (CRLF): the optional `onMenuOpenUpdates?` member next to `onUpdateState?` (`:89`).
- Tests: `tests/unit/test_dev_deno_fallback.py` (new), `tests/unit/test_fetch_deno.py` (setup repair of `:210-215`), `ui/tests/unit/settings-runtime-link.test.ts` (new), `ui/tests/unit/app-menu.test.ts` (new), `ui/tests/unit/menu-open-updates.test.ts` (new), `ui/tests/e2e/settings.test.ts`, `ui/tests/e2e/copy-system-clipboard.test.ts`, `ui/tests/e2e/app-menu.test.ts` (new), `ui/tests/e2e/test-ids.ts`.
- Closeout and registry (shared with other sessions, edited only through their tools or by bytes after a fresh read): `.agent/context/known-issues.yaml` and `.md`, `.agent/context/meu-status.yaml`, `.agent/context/meu-registry.md`, `docs/BUILD_PLAN.md` (rendered), `.agent/context/current-focus.md`, `docs/execution/metrics.md`, the handoffs, reviews and reflection of §Handoff Set.

## User Review Required

- **Mat's manual check (not an agent row):** after Green, the dev app (`npm run dev`) adds a video in cookie mode with a real browser. No agent reads a cookie, a browser profile or a cookie file. The agent's proof is the no-cookie extraction of row 3 and the health receipt.
- No decision of this plan is Mat's (§Decision Log); the carried D-1200, D-1543 and D-1544 stay his and are untouched here.
- The first installed release that carries the menu is Mat's to publish (nothing here tags, uploads or changes the version).

## Proposed Changes

### Single-statement contracts

- **DEV_DENO_FALLBACK** (MEU-175): `wiring.bundled_deno()` returns the frozen sibling `…/deno/deno.exe` when `sys.frozen` is set (unchanged); when it is not set, it returns `_REPO_ROOT / "packaging" / "deno-win64" / "deno.exe"` if that path is a file, else `None`, where `_REPO_ROOT = Path(__file__).resolve().parents[4]` is a module constant found from the package file, never from the working directory.
- **RUNTIME_ORDER_UNCHANGED** (MEU-175): `JsRuntimeLocator` and its order (setting, bundled, `PATH`) are unchanged; the repo copy enters only as the `bundled` argument, so it reports `source: "bundled"` with its own path (D-1620).
- **DEV_RUNTIME_GUIDANCE** (MEU-175): the missing runtime row keeps its two sentences and adds one: "In a source checkout, run tools/fetch_deno_windows.ps1." README §Build from source gains the line `pwsh tools/fetch_deno_windows.ps1` after `uv sync --all-packages` (D-1621).
- **NO_NEW_FAILURE_TEXT** (MEU-175): a failed extraction keeps today's error text (D-1622); `adapter.py` and `download.py` are not changed.
- **COPY_LINK_GUIDANCE** (MEU-176): one component `features/settings/CopyLinkGuidance.tsx` renders the guidance text, the URL as `font-mono select-all` text and a ghost `sm` `Copy link` button that calls `window.api.writeClipboardText(url)`; it takes `guidanceTestId`, `copyTestId`, `text` and `url` as props, so each id stays a literal in `SettingsPage.tsx`. `EspeakRow` renders through it with its text, URL and ids unchanged (D-1623).
- **DENO_LINK_WHEN_MISSING** (MEU-176): `JsRuntimeRow` renders `CopyLinkGuidance` with `DENO_RELEASES_URL = "https://github.com/denoland/deno/releases"`, `guidanceTestId="deps-js-runtime-guidance"` and `copyTestId="deps-js-runtime-copy-link-btn"` only when `available` is false; the app opens no URL (D-96): no `href`, `window.open` or `openExternal` in either row.
- **APP_MENU_TEMPLATE** (MEU-179): `ui/src/main/app-menu.ts` exports a pure `buildAppMenuTemplate({ onAbout, onCheckForUpdates })` that returns `[{ role: 'fileMenu' }, { role: 'editMenu' }, { role: 'viewMenu' }, { role: 'windowMenu' }, { role: 'help', submenu: [{ id: 'about-av-kit', label: 'About av-kit', click }, { id: 'check-for-updates', label: 'Check for updates', click }] }]`, with no `accelerator` on either Help item, and `installAppMenu(menu, deps)` that calls `Menu.setApplicationMenu(Menu.buildFromTemplate(template))` once.
- **MENU_CHECK** (MEU-179): Check for updates is always enabled; its click restores the main window if minimized, shows and focuses it, sends `MENU_OPEN_UPDATES_CHANNEL` (`'menu-open-updates'`, no payload) to it, then calls `deps.appUpdater?.check()`, the same controller call as `update-check` (D-1548); the controller's own guard keeps a `disabled` or busy state unchanged (D-1625).
- **MENU_ABOUT** (MEU-179): About av-kit calls `dialog.showMessageBox(mainWindow, { type: 'info', title: 'About av-kit', message: 'av-kit', detail: 'Version ' + app.getVersion(), buttons: ['OK'] })`; under `AVKIT_E2E=1` it pushes those options to `globalThis.__AVKIT_E2E_MENU__.aboutCalls` and shows nothing (D-1624).
- **MENU_PUSH_CHANNEL** (MEU-179): `MENU_OPEN_UPDATES_CHANNEL` is a main-to-renderer push like `UPDATE_STATE_CHANNEL`; it is not added to `RENDERER_TO_MAIN_CHANNELS` (still 25); preload exposes `onMenuOpenUpdates(cb): () => void` as the key just before `pasteCaptureImage` (D-1626).
- **OPEN_UPDATES** (MEU-179): `features/settings/updates-open.ts` exports `requestOpenUpdates()` and `useMenuOpenUpdates()`. A push begins a held request keyed `/settings` (`createHeldRequest((key) => currentRoute() === key)`), navigates to `/settings` when elsewhere, and dispatches a cancelable `av-kit:settings:open-updates` event; a mounted `SettingsPage` takes it (`preventDefault`) and reveals the `updates` section through `focusSection('updates')`; an unreceived request is held, and `SettingsPage` takes it once on mount (`takeHeldOpenUpdates()`) and reveals the section. A route change away from `/settings` before mount drops it.
- **TRAY_UNCHANGED** (MEU-179): `ui/src/main/capture-tray.ts` keeps its bytes (baseline SHA-256).

### MEU-175 `infra-dev-js-runtime` steps

1. Red (row 1): `tests/unit/test_dev_deno_fallback.py` (LF) with AC-175.1 to AC-175.4 and AC-175.6; every test sets `wiring._REPO_ROOT` to a `tmp_path` tree, never to the real repo.
2. Green (row 2): `wiring.py` (CRLF, edited by bytes with `newline=""`): `_REPO_ROOT` and the unfrozen branch of `bundled_deno()`; `test_fetch_deno.py:210-215` gains `tmp_path` and `monkeypatch.setattr(wiring, "_REPO_ROOT", tmp_path)` (setup repair; its assertion `is None` is unchanged, named here per M-7's carve-out); README.md (CRLF) gains the step.
3. Live check (row 3): `dev-backend-check.py` (plan folder) starts `uv run python -m avkit_api --token <random> --mcp-token <random> --port 0 --app-data <R/dev-app-data>` (a fresh folder; cookie mode is the default `none`), waits for `AVKIT_READY port=…`, records `GET /health/dependencies` (`js_runtime.available`, `source`, `path`, `version`), sets `downloader.path` to `R/dev-download` through `PUT /settings/downloader`, adds `https://www.youtube.com/watch?v=jNQXAC9IVRw` (19 s, public) with `quality: "360p"` and `audio_only: true`, starts the queue and polls `GET /downloads/{id}` for at most 180 s. Last line `dev-backend: ok source=bundled path=<…> status=completed`, or `dev-backend: INCOMPLETE VERIFICATION <reason>` (exit 3) when the network or YouTube blocks it. It stops only the process it started (by pid), deletes nothing outside `R/`, and never sets a cookie mode.
4. The missing-row sentence (AC-175.5) is built in MEU-176's Green (row 7), because it is the same row.

### MEU-176 `gui-js-runtime-download-link` steps

1. Red (row 4): `ui/tests/unit/settings-runtime-link.test.ts` (LF) with AC-175.5, AC-176.1 to AC-176.3; it renders `SettingsPage` with the fetch mock of `settings-runtime.test.ts:98-103`.
2. Green (row 7): `CopyLinkGuidance.tsx` (LF, new); `SettingsPage.tsx` (CRLF): `DENO_RELEASES_URL` next to `ESPEAK_RELEASES_URL`, the JSDoc at `:137-141` moved above `EspeakRow`, `JsRuntimeRow` and `EspeakRow` render the component. `settings-tts-runtime.test.ts:222-302` (AC-74.7) and `settings-runtime.test.ts:200-219` (AC-141.9) pass unchanged.
3. E2E (row 6 Red, row 9 Green): `settings.test.ts` widens `AssetRows` (`:35`) so a test can give `js_runtime` a missing value (a fixture type, no assertion changes), and adds the AC-176.4 tests; `copy-system-clipboard.test.ts` (gated) adds AC-176.5; `test-ids.ts` gains the two ids.

### MEU-179 `app-menu-update-entry` steps

1. Red (row 5): `ui/tests/unit/app-menu.test.ts` (AC-179.1 to AC-179.4, AC-179.7) with a fake `Menu`, `dialog`, window and controller, in the shape of `capture-tray.test.ts`; `ui/tests/unit/menu-open-updates.test.ts` (AC-179.5, AC-179.6).
2. Green (row 8): `app-menu.ts` (LF, new); `index.ts` (CRLF): `installAppMenu` right after `mainWindow = window` (`:557`), with `onCheckForUpdates` reading `deps.appUpdater` at click time; `ipc.ts` (CRLF): `MENU_OPEN_UPDATES_CHANNEL` after `UPDATE_STATE_CHANNEL`; `preload.ts` (CRLF): the key and its listener in the `onUpdateState` pattern (`:96-103`); `env.d.ts`; `updates-open.ts` (LF, new); `SettingsPage.tsx` takes the request; `AppShell.tsx` mounts the hook.
3. E2E (row 6 Red, row 9 Green): `ui/tests/e2e/app-menu.test.ts` (AC-179.8), launched with no update feed seam, so the controller is `disabled`.

### Test pins

| File:line | What it pins | This plan |
|---|---|---|
| `tests/unit/test_fetch_deno.py:210-215` | unfrozen `bundled_deno()` is `None` | setup repair only (fake root), assertion unchanged (row 2) |
| `ui/tests/unit/settings-runtime.test.ts:200-219` | AC-141.9 missing sentences, `toContain` | unchanged; the added sentence is safe |
| `ui/tests/unit/settings-tts-runtime.test.ts:222-302` | AC-74.7 eSpeak guidance, URL, `Copy link`, copied value | unchanged, must pass |
| `ui/tests/unit/gui-actions-audit.test.ts:48`, `:396` | `tts-espeak-copy-link-btn` as a literal in the settings sources, index row `settings:copy_espeak_link` | unchanged: the id stays a literal prop in `SettingsPage.tsx` |
| `ui/tests/unit/ipc-strict-census.test.ts:64`, `clipboard-image-main.test.ts:101`, `login-item-ipc.test.ts:50-51`, `mcp-prompt-ipc.test.ts:71` | `RENDERER_TO_MAIN_CHANNELS` length 25 | unchanged: the new channel is a push |
| `ui/tests/unit/capture-paste-main.test.ts:469-474` | AC-132.12 `pasteCaptureImage` last in `API_KEYS` | unchanged: the new key goes before it |
| `ui/tests/unit/update-ipc.test.ts:10`, `:96` | preload keys by `toContain` | unchanged |
| `ui/tests/unit/app-shell-wiring.test.ts:172` | exactly one `addEventListener('keydown'` | unchanged: the hook adds no keydown listener |
| `ui/tests/unit/app-shell-wiring.test.ts:36` | a `window.api` mock without the new key | unchanged: the hook calls `window.api.onMenuOpenUpdates?.(…)` |
| `ui/tests/unit/capture-tray.test.ts` | the tray menu | unchanged; `capture-tray.ts` bytes unchanged |
| `ui/tests/e2e/settings.test.ts:35` | `AssetRows` type | widened (fixture type, row 6) |

### Boundary Inventory

| Surface | Schema Owner | Field Constraints | Extra-Field Policy |
|---|---|---|---|
| `GET /health/dependencies` `js_runtime` | `schemas/health.py:44-58` `JsRuntimeOut` | `source` stays `setting`, `bundled`, `path` or `null` | unchanged; no new field (D-1620) |
| `MENU_OPEN_UPDATES_CHANNEL` push | `ipc.ts` | no payload | the listener ignores any argument |
| `onMenuOpenUpdates` preload key | `preload.ts`, `env.d.ts` | `(cb: () => void) => () => void` | — |
| `av-kit:settings:open-updates` window event | `updates-open.ts` | `CustomEvent`, cancelable, no detail | — |
| `__AVKIT_E2E_MENU__` | `app-menu.ts` | `{ aboutCalls: MessageBoxOptions[] }`, only when `AVKIT_E2E=1` | absent otherwise |

### Acceptance Criteria

| AC | Type | Description | Source | Negative Test |
|---|---|---|---|---|
| AC-175.1 | unit (pytest) | Not frozen and `<root>/packaging/deno-win64/deno.exe` a file: `bundled_deno()` returns that path. | Spec: 02 `dev-js-runtime-residual` Fallback row | the file absent, or a directory of that name: `None` |
| AC-175.2 | unit (pytest) | `_REPO_ROOT` is `Path(wiring.__file__).resolve().parents[4]` and holds `pyproject.toml` and `packages/`; the result does not change with the working directory. | Spec: 02 Fallback row ("from the package file, not the cwd") | `chdir` to a `tmp_path` holding its own `packaging/deno-win64/deno.exe`: not returned |
| AC-175.3 | unit (pytest) | Frozen: the sibling `…/deno/deno.exe` is returned even when the repo copy exists. | Spec: 02 Fallback row; AC-141.13 | the repo copy is never returned when frozen |
| AC-175.4 | unit (pytest) | Through `JsRuntimeLocator`: a set path wins over the repo copy; with no setting the repo copy resolves as `source == "bundled"` with its path; `PATH` is used only when neither exists. | Spec: 02 Order row (Human-approved, D-540); D-1620 | a `PATH` Deno present with the repo copy present: the repo copy wins |
| AC-175.5 | unit (Vitest) | A missing runtime row shows "In a source checkout, run tools/fetch_deno_windows.ps1." after its two sentences. | Spec: 02 Dev guidance row; D-1621 | an available runtime: the sentence is absent |
| AC-175.6 | unit (pytest) | README §Build from source lists `pwsh tools/fetch_deno_windows.ps1` between `uv sync --all-packages` and `cd ui`. | Spec: 02 Dev guidance row | the helper refuses a README text without the line |
| AC-175.7 | script (live) | The dev backend from a clone reports `js_runtime.available` true, `source` `bundled`, a path ending `packaging\deno-win64\deno.exe`, and one no-cookie extraction completes. | Spec: 02 Tests row; Mat's report (D-1601) | a network or YouTube block ends `INCOMPLETE VERIFICATION` and never counts as a pass |
| AC-176.1 | unit (Vitest) | A missing runtime row shows `deps-js-runtime-guidance` with `https://github.com/denoland/deno/releases` as `select-all` text and a `Copy link` button `deps-js-runtime-copy-link-btn`. | Human-approved: Mat 2026-11-28 "there should be link to download like for eSpeak NG"; 02 Link row | an available runtime: neither the URL nor the button renders |
| AC-176.2 | unit (Vitest) | `Copy link` calls `writeClipboardText` once with exactly the URL; the row has no `a[href]`, and `window.open` is never called. | Spec: 02 Not opened row (D-96) | a spy on `window.open` stays uncalled |
| AC-176.3 | unit (Vitest) | `EspeakRow` and `JsRuntimeRow` both render `CopyLinkGuidance`; the eSpeak guidance text, URL and ids are unchanged (AC-74.7 tests pass unchanged by hash). | Spec: 02 One pattern row; D-1623 | `gui-actions-audit` still finds `tts-espeak-copy-link-btn` as a literal |
| AC-176.4 | E2E (main stage, mini-air) | Through the API seam with `js_runtime` missing, the row shows the URL and the Copy link button; with it available, neither. | Spec: 02 Tests row | the available case |
| AC-176.5 | E2E (gated stage, mini-air) | Copy link puts exactly the Deno URL on the system clipboard. | Spec: 02 Tests row ("Copy link copies it") | a primed clipboard value is replaced; INCOMPLETE when the gated stage does not run |
| AC-179.1 | unit (Vitest) | The template is exactly `fileMenu`, `editMenu`, `viewMenu`, `windowMenu`, `help`; Help has exactly `about-av-kit` "About av-kit" and `check-for-updates` "Check for updates", in that order. | Human-approved: Mat 2026-11-28 "…next to the Window dropdown menu in About dropdown"; 07 Menu and Help rows | a fifth top-level entry or a missing role fails |
| AC-179.2 | unit (Vitest) | No Help item has an `accelerator`, and no template entry names a chord of `CHORD_TABLE` or `F1`. | Spec: 07 Chords row | a template with `accelerator: 'F1'` fails the helper |
| AC-179.3 | unit (Vitest) | Check for updates restores, shows and focuses the main window, sends `menu-open-updates` once, then calls `check()` once; in the `disabled` state the state stays `disabled`; with no controller it still sends and does not throw. | Spec: 07 Check row (D-1548); D-1625 | a `disabled` fake controller records no check run |
| AC-179.4 | unit (Vitest) | About calls `showMessageBox` with title `About av-kit`, message `av-kit`, detail `Version <app.getVersion()>`; under `AVKIT_E2E=1` it records the options and calls no dialog. | Spec: 07 Help and Result rows; D-1624 | the E2E case: the dialog fake stays uncalled |
| AC-179.5 | unit (Vitest) | A push on `/settings` reveals `updates` through the received event; a push elsewhere navigates to `/settings`, and `SettingsPage` on mount takes the held request once and reveals `updates`. | Spec: 07 Result row; D-1626 | a route change away before mount drops the request: a later mount reveals nothing |
| AC-179.6 | unit (Vitest) | `MENU_OPEN_UPDATES_CHANNEL` is `'menu-open-updates'` and not in `RENDERER_TO_MAIN_CHANNELS` (25); `onMenuOpenUpdates` is in `API_KEYS` just before `pasteCaptureImage`. | D-1626; AC-132.12 | the channel invoked from the renderer is refused by the strict census |
| AC-179.7 | unit (Vitest, source) | `index.ts` calls `installAppMenu` once, after the main window is created; `capture-tray.ts` matches its baseline SHA-256. | Spec: 07 Scope row | a second `setApplicationMenu` call fails the scan |
| AC-179.8 | E2E (main stage, mini-air) | In a dev-run (no feed seam): the application menu has the four roles and the two Help items; from the Download page, clicking `check-for-updates` shows Settings with `updates-settings` in view, "Updates run in the installed app" and `settings-update-check` disabled; clicking `about-av-kit` records one call whose detail is `Version <app.getVersion()>`. | Spec: 07 Tests row | the check click leaves the controller state `disabled` |

### Spec Sufficiency Table

| Behavior | Classification | Resolution |
|---|---|---|
| Where the repo is found | Spec | 02 Fallback row: from the package file |
| Order of runtime lookup | Human-approved | D-540, unchanged |
| Source value of the repo copy | Plan-time choice | D-1620 |
| Dev guidance text and README step | Spec + plan-time wording | 02 Dev guidance row; D-1621 |
| Error text of a failed extraction | Plan-time choice | D-1622 |
| Link text, URL, Copy link | Human-approved + Spec | Mat 2026-11-28; 02 Link and Not opened rows |
| Shared piece | Plan-time choice | D-1623 |
| Menu roles and Help items | Human-approved + Spec | Mat 2026-11-28; 07 Menu and Help rows |
| How About shows | Plan-time choice | D-1624 |
| Check item state in a dev run | Spec + plan-time choice | 07 Check row; D-1625 |
| Menu-to-renderer route | Plan-time choice | D-1626 |
| Whether the default View zoom accelerators or Capture's Ctrl+=/-/0 handler wins | not verified | unchanged from today's default menu, which has the same View roles; not measured |
| Whether `MenuItem.click()` ignores `enabled` | not verified | not relied on: the item is always enabled (D-1625) |

### Files Modified

| File | Action | Summary |
|---|---|---|
| `packages/api/src/avkit_api/wiring.py` | modify (CRLF) | `_REPO_ROOT`; unfrozen branch of `bundled_deno()` |
| `README.md` | modify (CRLF) | §Build from source: the Deno step |
| `ui/src/renderer/src/features/settings/CopyLinkGuidance.tsx` | new (LF) | the shared guidance and Copy link piece |
| `ui/src/renderer/src/features/settings/SettingsPage.tsx` | modify (CRLF) | `DENO_RELEASES_URL`; both rows through the piece; the dev sentence; the open-Updates take |
| `ui/src/renderer/src/features/settings/updates-open.ts` | new (LF) | `requestOpenUpdates`, `useMenuOpenUpdates`, `takeHeldOpenUpdates` |
| `ui/src/main/app-menu.ts` | new (LF) | the template, `installAppMenu`, About and Check handlers |
| `ui/src/main/index.ts` | modify (CRLF) | install the menu after the main window |
| `ui/src/main/ipc.ts` | modify (CRLF) | `MENU_OPEN_UPDATES_CHANNEL` |
| `ui/src/main/preload.ts` | modify (CRLF) | `onMenuOpenUpdates` |
| `ui/src/renderer/src/env.d.ts` | modify (CRLF) | `onMenuOpenUpdates?` |
| `ui/src/renderer/src/components/layout/AppShell.tsx` | modify (CRLF) | mount `useMenuOpenUpdates()` |
| `tests/unit/test_dev_deno_fallback.py` | new (LF) | AC-175.1 to AC-175.4, AC-175.6 |
| `tests/unit/test_fetch_deno.py` | modify (setup) | fake repo root in `:210-215` |
| `ui/tests/unit/settings-runtime-link.test.ts` | new (LF) | AC-175.5, AC-176.1 to AC-176.3 |
| `ui/tests/unit/app-menu.test.ts` | new (LF) | AC-179.1 to AC-179.4, AC-179.7 |
| `ui/tests/unit/menu-open-updates.test.ts` | new (LF) | AC-179.5, AC-179.6 |
| `ui/tests/e2e/settings.test.ts` | modify (CRLF) | `AssetRows` widened; AC-176.4 |
| `ui/tests/e2e/copy-system-clipboard.test.ts` | modify (LF) | AC-176.5 (gated) |
| `ui/tests/e2e/app-menu.test.ts` | new (LF) | AC-179.8 |
| `ui/tests/e2e/test-ids.ts` | modify (CRLF) | the two new ids |
| `docs/build-plan/02-infrastructure.md` | modify | Delivered notes on the two homes |
| `docs/build-plan/07-distribution.md` | modify | Delivered note on the home |
| `docs/build-plan/06-gui.md` | modify | §Settings Dependencies row at `:1171` gains the Deno link |
| `docs/execution/plans/2026-11-28-runtime-and-app-menu/*` | new | plan, task, baseline and checker scripts, `dev-backend-check.py`, `session-gate.ps1` |
| shared registry files of §Lane Ownership | tool writes | the three issues resolved; MEU status |

## Out of Scope

| Item | Kind | Deferred-to MEU | Basis |
|---|---|---|---|
| A new runtime source value (`repo`) | option not chosen | — | D-1620 |
| A failure text that names a missing runtime (`adapter.py`, `download.py`, MEU-137's `FAILURE_MESSAGE`) | option not chosen | — | D-1622; files out of the lane |
| A `gui-actions-index.md` row for the Deno Copy link | not owned | named in the MEU-176 handoff as a residual | D-1627; the audit's list is closed and does not require it |
| Cookie mode with a real browser in the dev app | Mat's manual check | — | the brief: no agent reads cookie values |
| The Help menu on macOS or Linux | not built | — | Windows-only product |
| The capture tray menu | unchanged | — | 07 Scope row |
| D-1543, D-1544 (update statements) | Mat's, open | — | 07 Scope row: no dependence |
| Committing a Deno binary, changing `packaging/deno-win64/` or the frozen path | forbidden | — | 02 Pinned row; D-649 |

## BUILD_PLAN.md Audit

`docs/BUILD_PLAN.md:46` (Phase 2) and `:51` (Phase 7) name MEU-175, MEU-176 and MEU-179 as registered 2026-11-28. `meu-status.yaml:4586`, `:4611` (MEU-176 depends on MEU-141 and MEU-175) and `:4689` hold them `pending`. Row 10 sets them `ready_for_review` through `tools/meu_status.py update`, and H2-2 sets them `approved`; `BUILD_PLAN.md` changes only through `render`. Discovery: `meu_status.py stats` exit 0, total 180 (`C:/Temp/av-kit/2026-11-28-plans/s107/discovery.txt`).

## Verification Plan

1. **Baseline (row 0):** `baseline.ps1` records `HEAD`, `git status`, `git worktree list`, the scope hashes and line endings, the pins, and the base receipts (full Vitest through pwsh, full pytest). It checks that `AC-175.`, `AC-176.`, `AC-179.` and D-1620 to D-1659 appear nowhere outside this folder and the grouping, and runs `tools/e2e_remote.py check` (an unreachable host is recorded, not fatal).
2. **Red then Green:** rows 1/2 (MEU-175 pytest), 4/7 (MEU-176 Vitest), 5/8 (MEU-179 Vitest). Each Red fails by assertion, its test hashes are recorded, and Green keeps them.
3. **Live dev backend (row 3):** `dev-backend-check.py`; `INCOMPLETE VERIFICATION` makes the row `[B]` with its receipt and AC-175.7 INCOMPLETE.
4. **Electron on mini-air:** row 6 (snapshot of the Red specs with MEU-175 Green only: new main-stage failures are exactly the AC-176.4 and AC-179.8 titles); row 9 (snapshot after rows 7 and 8: main stage passes; the gated stage's outcome is recorded, and AC-176.5 passes only with outcome `run`, else it is INCOMPLETE and named in the handoff). The run's gated outcome and primer result are recorded toward D-1301's tally for `E2E-CLIPBOARD-PRIMER-EMPTY` (`known-issues.yaml:3630`; last record "3 of 5").
5. **Session gate (H1-2):** identity before and after; `ui-types`, `ui-lint`, `py-types`, `py-lint`, `py-format` (new Python and the plan folder's Python), `task-contract`, `scope-paths`, `line-endings`, `pins-scan --check`, `red-unchanged`, `canon`, each checker's selftest; fresh full `ui-tests`, `py-tests` (nothing deselected), `ui-build`, `openapi --check`, `state-render`, `issues-render`; `remote-run-2` binds row 9's receipts by run id and snapshot commit. It launches no Electron.

## Stop Conditions

- **S1:** the plan review has not approved, or Mat has not given the execution approval: no row starts.
- **S2:** a needed change falls outside §Files Modified or §Lane Ownership's extra paths: stop and tell Mat.
- **S3:** a Red test passes at Red, fails by setup, or changes after its Red record.
- **S4:** `git status` shows a path that is not this plan's and not in `baseline-dirty.txt`, or a baseline path changed: stop; never commit, stash or revert another session's work.
- **S5:** an existing test outside §Test pins fails, or a §Test pins file changes beyond its named lines; `openapi.committed.json` drifts.
- **S6:** the dev-backend check hits a network or YouTube block: `INCOMPLETE VERIFICATION`, row 3 `[B]`, continue.
- **S7:** the mini-air host is unreachable, or refuses with a precondition: rows 6 and 9 `[B]` with the receipt; AC-176.4, AC-176.5 and AC-179.8 INCOMPLETE; continue with the other rows; tell Mat. `host-busy` (22) and `host-locked` (23) mean wait and rerun; never a pass.
- **S8:** the gated stage reads `skipped-*` or `voided-*`: AC-176.5 INCOMPLETE, named in the MEU-176 handoff; not a failure of the row.
- **S9:** a run shows a capture or E2E failure that names the default View zoom accelerators: stop and tell Mat (it would contradict the "unchanged" reading of §Spec Sufficiency).
- **S10:** any step would read a cookie, a browser profile, `.mcp.json`, an `mcp-token.txt`, `.claude/settings.local.json`, a `.env` or anything under `.agent/fleet/hub` or `~/.ssh`: stop.

## Decision Log

Hand-over: Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'. A brief with no M-list hit (`.agent/docs/human-decision-protocol.md:152-165`), or only M-3, M-5, M-6 or M-8, is decided by its recommendation and recorded `autonomous`; any other M item stays Mat's. `Expert pass: inline, not independent.` The next free id after this plan is D-1628; the range D-1620 to D-1659 is this session's.

**Carried from the grouping:** D-1601, D-1602, D-1605 (the issues), D-1609 (scoping review folded into D-103; approved at round 2), D-1610 (two sessions; MEU-175 and MEU-176 together), D-1611 (Session 108's), D-1612 (E2E on mini-air, USER_EXPLICIT 2026-11-26 'use fleet member mini air for E2E testing during execution'). Open and Mat's, untouched: D-1200, D-1543, D-1544.

```yaml
decision_log:
  - id: D-1620
    stage: planning
    question: Does the repo's Deno copy report as bundled, or as a source of its own?
    resolution: autonomous
    class: architecture
    mandatory: []
    chosen: "A: bundled; the path tells the repo copy from the installed one."
    source_tag: Local Canon
    precedents:
      - "02 dev-js-runtime-residual Source row: a new value goes through the API model, OpenAPI and the UI schema"
      - "D-540: the lookup order is Human-approved and unchanged"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Both copies are the pinned 2.9.8 and play the same role in the order. A fourth value would touch core, the API model, OpenAPI and the UI type for a difference the row's path already shows."
    human_message_reference: null
  - id: D-1621
    stage: planning
    question: How does a developer learn to fetch Deno?
    resolution: autonomous
    class: product-preference
    mandatory: [M-5]
    chosen: "A: one sentence in the missing row for every build, and a README step."
    source_tag: Local Canon
    precedents:
      - "02 Dev guidance row: the missing row names tools/fetch_deno_windows.ps1; the setup text lists it"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The installed app bundles Deno, so its users rarely see the row; a signal for 'dev run' would need a new IPC value or a coupling to the update state for one sentence."
    human_message_reference: null
  - id: D-1622
    stage: planning
    question: Does a failed extraction with no runtime get its own error text?
    resolution: autonomous
    class: product-preference
    mandatory: [M-5]
    chosen: "A: no; keep today's text. The fallback removes the dev case and the Settings row names the cause."
    source_tag: Local Canon
    precedents:
      - "02 Error text row: a brief, with doing nothing as an option"
      - "MEU-137 owns FAILURE_MESSAGE; adapter.py and download.py are outside this lane"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. yt-dlp fails for many reasons with no runtime present; a guessed hint would be wrong as often as right, and the files are not this session's."
    human_message_reference: null
  - id: D-1623
    stage: planning
    question: One shared piece for the eSpeak and Deno links, or two copies?
    resolution: autonomous
    class: architecture
    mandatory: []
    chosen: "A: CopyLinkGuidance in features/settings, ids passed as literal props."
    source_tag: Local Canon
    precedents:
      - "02 One pattern row: a shared piece if possible; eSpeak text, URL and ids unchanged"
      - "gui-actions-audit.test.ts:48 scans the settings sources for the eSpeak id"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. One piece keeps the two rows alike; literal props keep the audit's source scan true."
    human_message_reference: null
  - id: D-1624
    stage: planning
    question: How does About av-kit show its name and version?
    resolution: autonomous
    class: product-preference
    mandatory: [M-5]
    chosen: "A: a modal info box over the main window, recorded instead of shown under AVKIT_E2E=1."
    source_tag: Local Canon
    precedents:
      - "07 Result row: how About shows is plan-time"
      - "capture-tray.ts:49-53 __AVKIT_E2E_TRAY__ seam"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. A message box is the Windows convention and needs no window. The about role shows its own box that a test cannot dismiss; opening Settings would hide the version Mat asked to see."
    human_message_reference: null
  - id: D-1625
    stage: planning
    question: Is Check for updates disabled in a dev run?
    resolution: autonomous
    class: product-preference
    mandatory: [M-5]
    chosen: "A: always enabled; the click opens the Updates card, whose disabled state explains why no check runs."
    source_tag: Local Canon
    precedents:
      - "07 Check row: in an unpackaged run it follows the card's disabled state"
      - "app-updater.ts:417-423 check() guard"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. A greyed item says nothing; the card says 'Updates run in the installed app'. The controller already refuses a check it cannot run."
    human_message_reference: null
  - id: D-1626
    stage: planning
    question: How does the menu reach the Updates card?
    resolution: autonomous
    class: architecture
    mandatory: []
    chosen: "A: one no-payload push channel and a held request in the renderer, like F1's HELP_HOLD."
    source_tag: Local Canon
    precedents:
      - "UPDATE_STATE_CHANNEL push (ipc.ts:49)"
      - "HELD_REQUEST, MEU-158, D-1175"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. A push adds no renderer-to-main channel, so the strict census of 25 holds; the held request already solves 'the card is not mounted yet'."
    human_message_reference: null
  - id: D-1627
    stage: planning
    question: Does the Deno Copy link get a gui-actions-index row?
    resolution: autonomous
    class: scope
    mandatory: []
    chosen: "A: not here; the index is not this lane's file. The MEU-176 handoff names it as a residual."
    source_tag: Local Canon
    precedents:
      - "Session 106 added Settings controls without index rows"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The audit's list is closed; editing an unowned shared doc would cross the grouping's lanes."
    human_message_reference: null
  - id: D-1628
    stage: execution
    question: "Row 7: settings-runtime-link.test.ts fails at random in Green because its second render reads the first render's cached dependencies from the shared QueryClient (S3, fails by setup). Stop, or repair the setup?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: a setup-only repair; renderRuntimeRow calls client.clear() before each render, no assertion, title or fixture value changes, and the file is recorded again as Red row 7r."
    source_tag: Local Canon
    precedents:
      - "HDP M-7 carve-out: the setup-and-fixture repair stays the agent's"
      - "Session 105 D-1516: a test-only wait recorded again as a new Red row"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The Red result stands (both tests failed at their first assertion, before the second render); five runs after the repair pass, where three probes before it failed at random. B, stopping for Mat, would hold MEU-176 on a cache artefact of the test."
    human_message_reference: null
  - id: D-1629
    stage: execution
    question: "Row 8: menu-open-updates.test.ts fails in Green at AC-179.5 because RTL cleanup() in the test body unmounts the renderHook subscription with the Settings page (S3, fails by setup). Stop, or repair the teardown?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: a teardown-only repair; the test unmounts only its Settings render (settingsView?.unmount()), no assertion, title or fixture value changes, and the file is recorded again as Red row 8r."
    source_tag: Local Canon
    precedents:
      - "HDP M-7 carve-out: the setup-and-fixture repair stays the agent's"
      - "RTL 16.3.3 cleanup() unmounts every mounted root, renderHook's too"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The test later expects hook.unmount() to empty the subscriptions, so it means the hook to outlive the Settings teardown. Keeping a listener alive after unmount in the product to fit the test was refused as a leak; B, stopping for Mat, would hold MEU-179 on a test teardown."
    human_message_reference: null
  - id: D-1630
    stage: execution
    question: "H1-2: under B-9 the gate ends exit 3 by design (session-gate.ps1:84-123), so no whole-gate record can be a full pass, and H1-6b's durable_evidence.py --require-full needs one. Record the fresh full stage on its own, or stop?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: each handoff records the whole gate as result blocked with exit 3, and separately the fresh full stage (ui-tests, py-tests, ui-build, openapi, state-render, issues-render, each exit 0 in gate run 3) as ram-h1-2-full-stage: phase full, result pass, exit 0, fresh, not a snapshot, tested_state the identity both before and after the gate and the H1-2 recheck derived."
    source_tag: Local Canon
    precedents:
      - "session-gate.ps1:84-123: a B-9 remote-run-2 failure prints blocked and the gate still runs identity-after"
      - "task.md S7 and B-9: the E2E rows are blocked, not failed"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The full steps ran fresh and passed against the same tested_state; only remote-run-2, already blocked by B-9, failed. The blocked whole-gate record keeps that visible, so nothing claims the E2E passed. B, stopping for Mat, would hold MEU-175, which needs no E2E, on the mini-air's Node install."
    human_message_reference: null
  - id: D-1631
    stage: execution
    question: "Rows 6 and 9 (B-9, S7): Mat asked for them on DELL-7020. Row 6's snapshot-commit.py --verify needs HEAD to be the snapshot's parent, and HEAD has moved twice since. Run row 6 at the recorded Red snapshot with its identity checked another way, rebuild a new Red snapshot, or do nothing?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: row 6 runs at the recorded Red snapshot 2bc0d84 (ram-snapshot-6.json), after a check that the tree of 2bc0d84 (git rev-parse) equals the record's tree 44d4b20e; row 9 runs at 10ca8eb, the committed Green of this plan. Both through e2e_remote.py run on the DELL-7020 config (~/.config/av-kit/e2e-host-dell-7020.json, D-1684), with the row's own run-check arguments."
    source_tag: Human-Approved
    precedents:
      - "Session 108 D-1684: E2E moves to DELL-7020 with a portable Node 26.13.0 under the av-kit root"
      - "e2e_remote.py run git-archives any commit; the commit need not be checked out"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The host is Mat's choice in quotable words. The recorded snapshot is the exact Red tree the row was planned on, and a tree-id match proves it byte for byte, which is what --verify's parent and blob checks were there to prove while the tree was live. B, a new snapshot on today's HEAD, would hold Session 108's code and no longer be Red for AC-179.8. C, do nothing, leaves MEU-176 and MEU-179 pending."
    human_message_reference: "Mat 2026-11-28: 'run session 107 E2E rows on DELL-7020'"
  - id: D-1632
    stage: execution
    question: "AC-176.5 lives in copy-system-clipboard.test.ts, which skips itself unless the gated stage runs it, and tools/e2e_host/known-failures.json gates it only for the mini-air label. On DELL-7020 it would skip (S8: INCOMPLETE). Add a gated entry for dell-7020 for these two runs only, commit one, or leave AC-176.5 incomplete?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: two temporary dell-7020 gated entries that mirror the mini-air ones (capture-system-clipboard.test.ts for the D-1301 primer, copy-system-clipboard.test.ts), written before row 6 and restored byte for byte after row 9, with the file's SHA-256 recorded before and checked after. Nothing about it is committed."
    source_tag: Local Canon
    precedents:
      - "e2e_remote.py reads KNOWN_FILE from the working tree, and label_gated() picks the gated files by label"
      - "tests/tooling/test_e2e_remote.py::test_ac_11_known_tracked_list pins the gated list to the two mini-air entries"
      - "Session 108 next-session prompt, open human decision 'DELL-7020 host parity': the committed entry and .NET 8 stay Mat's"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The gated stage on DELL-7020 is the only route to AC-176.5's proof without the mini-air. A committed entry would break the pinned test and decide Mat's open parity question; the temporary edit decides neither. C, leaving AC-176.5 INCOMPLETE, is allowed by S8 but keeps MEU-176 short of its last AC."
    human_message_reference: null
  - id: D-1633
    stage: execution
    question: "DELL-7020 fails two capture-picker.test.ts rows that the mini-air passes (no .NET 8 Desktop Runtime, Session 108 D-1685), so run-check.py alone would refuse both rows on host grounds. Accept those rows by a plan-local parity rule, install .NET on DELL-7020, or do nothing?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: dell-parity.py runs run-check.py's own check unchanged on a copy of the run's summary without the accepted rows. A row is accepted only when it is a main-stage new row whose file, title and status match a new row of Session 108's DELL-7020 baseline (run r20261129T005550Z-9094ca3) and its file is none of this plan's spec files. In Green it forgives only the run's new-failures exit=40, and only when no main or gated new row is left. Selftest of 7 cases, ruff clean."
    source_tag: Local Canon
    precedents:
      - "Session 108 D-1685 and D-1688 (host-parity.py): the same rule for Session 108's DELL-7020 rows"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The rows are in a file this plan never touches and fail the same way with this plan's specs already passing beside them (Session 108's run). B, installing .NET, changes Mat's fleet host, which is his open decision. C leaves both rows refused on host grounds."
    human_message_reference: null
  - id: D-1634
    stage: execution
    question: "Row 9 planned ram-snapshot-9.json from a live Green tree, which was never made: the Green was committed as c8e8062 and 10ca8eb. Snapshot again, or run at the commit?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: run row 9 at 10ca8eb directly; the commit is the Green tree, and its tree id goes into the row's Ran note in place of the snapshot record."
    source_tag: Local Canon
    precedents:
      - "D-1631: a commit's tree id proves its bytes"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. A snapshot of a committed tree would only copy the commit. B, a snapshot of today's HEAD, would add Session 108's code to the run."
    human_message_reference: null
  - id: D-1635
    stage: execution
    question: "After rows 6 and 9 passed on DELL-7020, row 10's row-check.py canon and register refuse: canon compares 02, 06 and 07 with their row 0 bytes plus row 10's edits, and Session 108's commit 331b973 has since changed them (06 fails with no edit from this run); register reads any '### B-6' or '### B-9' heading as rows 6 and 9 still blocked, and the repo keeps a cleared block with a Cleared note. Change the checkers, delete the blocks, or record the two refusals as stale?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: record both as row-0-bound checks that no longer apply; keep the checkers and the B-6 and B-9 blocks, each with a Cleared note. Receipts ram-e2e-close-canon.txt (3 problems, one per canon file, 06 among them) and ram-e2e-close-register.txt (exactly the two gated issues, resolved where the check wants open); row-check status MEU-176 MEU-179 ready_for_review passes."
    source_tag: Local Canon
    precedents:
      - "docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/task.md: B-7 kept with a 'Cleared:' note after its rerun passed"
      - "row-check.py:342-356 register: blocked = a B-6 or B-9 heading in task.md"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Both checks were written for the session's own tree before any commit; the register's two problems are the change the reruns were for. B, editing the checkers after the fact, would rewrite a reviewed plan script to pass. C, deleting the blocks, would remove the record of why the rows waited."
    human_message_reference: null
```

### D-1620: How the dev app's Deno shows in Settings

**I recommend A: it shows as "bundled", with its own path.** You can tell the two copies apart by the path in the row.

- B: a new "repo" source. Clearer label, but it changes the backend model, the API file and the app's types.
- C: keep things as they are: no fallback at all, and you keep setting the Deno path by hand in the dev app.

Refs: 02 Source row, D-540.

### D-1621: Telling a developer how to get Deno

**I recommend A: one extra sentence in the "no runtime" row, and a README step.** Installed users almost never see the row, because the installer brings Deno.

- B: show the sentence only in a dev run. Needs the app to tell the screen it is a dev run, for one sentence.
- C: keep things as they are: the row and the README say nothing about the script.

Refs: 02 Dev guidance row.

### D-1622: The error when a download fails with no runtime

**I recommend A: keep today's error text.** With the fallback the dev case goes away, and the Settings row already says no runtime was found.

- B: add a "no JavaScript runtime" hint to failures when none is found. It would often blame the wrong cause, and it touches files of another feature.
- C: keep things as they are, the same as A here: nothing changes.

Refs: 02 Error text row.

### D-1623: One shared link piece

**I recommend A: one small piece both rows use.** The eSpeak row looks and works exactly as now.

- B: copy the eSpeak markup into the runtime row. Two copies drift.
- C: keep things as they are: no link in the runtime row (this would not do what you asked).

Refs: 02 One pattern row.

### D-1624: How About shows

**I recommend A: a small box with "av-kit" and "Version …", with an OK button.**

- B: Electron's built-in About box. Tests cannot close it.
- C: keep things as they are: no About item (only Check for updates).

Refs: 07 Result row.

### D-1625: Check for updates in a dev run

**I recommend A: always clickable; it opens Settings at Updates, which says updates run in the installed app.**

- B: greyed out in a dev run. Says nothing about why.
- C: keep things as they are: no menu item, and Electron's default Help menu stays.

Refs: 07 Check row.

### D-1626: How the menu opens the Updates card

**I recommend A: one one-way message from the app window to the page, held until Settings is on screen.** Nothing new can be sent from the page to the app.

- B: a new two-way channel. It grows the checked list of 25 channels.
- C: keep things as they are: the menu item only runs the check and leaves the page where it is.

Refs: D-1175, `ipc.ts:49`.

### D-1627: The GUI actions index

**I recommend A: no index row in this session; the handoff names it.** The index is shared and not this session's file.

- B: add the row here. It crosses into a file no session of this grouping owns.
- C: keep things as they are, the same as A here.

Refs: `gui-actions-audit.test.ts:48`.

**Split flag:** MEU-179 is one module (about 80 lines), three one-line wirings, one push key, one renderer hook (about 50 lines) and one E2E spec, against Session 106's two modules, three channels and an installer macro. Under half a context, so no split (grouping §Session 107 Split flag).

## Research References

| ID | Source | What it gave |
|---|---|---|
| R1 | Electron 42.5.0 `lib/browser/default-menu.ts` (from memory, not re-read) | the default menu is `fileMenu, editMenu, viewMenu, windowMenu, help` with Electron's links; the four roles keep their accelerators when used in a template |
| R2 | `https://github.com/denoland/deno/releases` | the URL Mat's request points at (not fetched; a constant) |

The `about` role's Windows behaviour and whether `MenuItem.click()` checks `enabled` were not verified; neither is relied on.

## Planning receipts

- `C:/Temp/av-kit/2026-11-28-plans/s107/discovery.txt`: `meu_status.py stats`, exit 0, total 180 (173 approved, 1 closed, 6 pending).
- `C:/Temp/av-kit/2026-11-28-plans/s107/task-lint.txt`: `tools/lint_task_contract.py --allowed-builder-classes avkit_builder,avkit_coordinator,avkit_verifier --task task.md`, run with `RECEIPTS_DIR=C:/Temp/av-kit`: exit 0, `OK: 28 row(s); 10-column table (with builder_model); 26 row(s) fully checked …; 2 row(s) exempt (view_file): H1-5, H2-1`.
- **Step 4A (GUI standards):** `gui-refs-not-shipped`. `docs/gui-element-reference.md`, `docs/gui-button-index.md`, `docs/gui-input-field-index.md`, `docs/gui-output-index.md` and `.agent/docs/gui-standards-enforcement.md` are absent. Checked for the new controls: G30 (the Copy link reuses the eSpeak ghost `sm` button), G31 and G32 (no new colour; tokens only), G33 (no motion), G34 (existing variants), G35 (Copy link answers through the clipboard; the menu answers by opening the card), G15 (a failed copy keeps the existing clipboard error path), G26 (no help entry), G8 (selectable URL text, no link), E2 (each new control has a test id).
- **Workflow steps not run:** Step 5 (the plan review dispatch) is the orchestrator's. No reviewer was dispatched and no self-review is offered as an approval.

## Validation stage contract

- **Unit and static (dev PC):** rows 1, 2, 4, 5, 7, 8. Each Red is recorded before its Green.
- **Live backend (dev PC):** row 3; no Electron.
- **Electron (mini-air host):** rows 6 and 9, each bound to a snapshot commit and a run id.
- **Session gate:** H1-2. **Independent review:** H1-7, never authored by the implementer.
- A row is done only when its Validation cell exits 0 and its receipt is under `C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/`. A blocked row is `[B]` with its receipt and the stop id.

Proposed commit subjects (no AI attribution trailer; Mat commits or directs it): `fix(dev): find the repo's Deno in a source run and link to Deno's releases from Settings (MEU-175, MEU-176)` and `feat(app): add a Help menu with About av-kit and Check for updates (MEU-179)`.
