---
date: "2026-11-28"
review_mode: "plan"
target_plan: "docs/execution/plans/2026-11-28-runtime-and-app-menu/implementation-plan.md"
verdict: "approved"
findings_count: 0
template_version: "2.2"
requested_verbosity: "standard"
agent: "codex-independent-reviewer"
loop_id: "s107-plan-2026-11-28-runtime-and-app-menu"
round: 1
---

# Critical Review: 2026-11-28-runtime-and-app-menu

> **Review Mode:** plan
> **Verdict:** approved

## Scope

Reviewed the complete working-tree implementation-plan.md and task.md for Session 107, MEU-175, MEU-176 and MEU-179, against PR-1 through PR-9 and Q1 through Q8. Read the grouping's Session 107, ownership and decision sections; the three specified issue records; the relevant build-plan homes; and the runtime, Settings, updater, navigation, menu/tray, preload and test surfaces. Claude Code/Anthropic authored the plan; Codex is the independent reviewer, class avkit_independent_reviewer.

Observed HEAD `b4d11f31c785b5e5a5d11d05745d1dda0480e36e`, branch `main`. The inspected tracked product paths have no diff against HEAD. All 28 task rows remain unstarted; none is in progress or complete, and none of the three implementation handoffs exists. The two reviewed plan hashes are:

| Artifact | SHA-256 |
|---|---|
| implementation-plan.md | 9543d1a218ead59fff1f843e54969cc3cfc697dafe6e1cd0e55ffe0fa31505ef |
| task.md | 9485b5d2bd3b0cfe5e1aae70b09d4f8e6f2069fdc8f67462e2fd74868f4f78d1 |

No repository file was edited. Only temporary review files were written. No pytest, Vitest, uv, npm, Electron, packaging executable, network or SSH command ran. Forbidden files were not opened. The host-ignore exception is excluded from tested-state observations. Session 108's plan and mockup were not reviewed. The supplied triage/grouping decisions, autonomous decision authority and scope limits are accepted. Completion-preflight was consulted for the review artifact; it does not authorize starting the plan's unchecked implementation rows.

## Intent Anchor

The plan is intended to ensure that "a developer who runs the app from a clone gets the repo's Deno without setting a path, the Settings row that says no runtime was found tells the user where to get Deno, and the window's menu bar has a Help menu with About av-kit and Check for updates."

Intent achieved: **yes**, as a plan fit for execution approval. This is not a claim that implementation or its future checks have run.

## Findings

| # | Severity | Blocking | Kind | Finding | File:Line | Recommendation | Status |
|---|---|---|---|---|---|---|---|

## Summary

No evidence-backed High or Critical delivery defect was found. The plan preserves runtime lookup order and the frozen path, provides the missing-row link without opening it, and connects the menu to the existing update controller and Settings card.

Two non-blocking clarifications are directly inferable from the existing code. In OPEN_UPDATES, resolve the Updates section element before calling `focusSection`: that function takes `HTMLElement | null`, not the string `'updates'` (implementation-plan.md:130; SettingsPage.tsx:447-450). Also distinguish the unchanged frozen regression from new failing tests in row 1: the existing frozen implementation already satisfies AC-175.3, so it need not fail at Red (task.md:49; wiring.py:120-124). Neither calls for a product behavior change or a changed pinned expectation. These are correction notes under the Materiality Gate, not blocking findings.

## Q1 — Goal and proof

Accepted: every goal clause has an AC and a production-reaching row.

| Goal clause | ACs | Execution proof |
|---|---|---|
| Clone's dev backend finds repo Deno without a configured path | AC-175.1-.4, .6-.7 | Rows 1-3: filesystem/locator cases, README step, fresh-data real backend health and no-cookie extraction |
| Missing Settings row tells the user where to get Deno | AC-175.5; AC-176.1-.5 | Rows 4, 6, 7, 9: missing/available rendering, clipboard call, real Electron rendering and gated system clipboard |
| Help contains About av-kit and Check for updates | AC-179.1-.8 | Rows 5, 6, 8, 9: template, handlers, real Electron menu, main-to-renderer navigation and disabled dev card |

The Deno root is not proved solely by a mock: row 3 starts the real dev backend. Missing-runtime rendering appropriately uses an API seam to make that state deterministic. About's native dialog is verified through the unit fake; Electron records its options under AVKIT_E2E instead of displaying the modal. That is adequate for the chosen name/version/info-box contract, while native dialog display itself remains unmeasured here.

## Q2 — Deno fallback and downstream use

Accepted DEV_DENO_FALLBACK and RUNTIME_ORDER_UNCHANGED. Resolving the actual source file yields `P:/av-kit` at parents[4], with both root markers present. The installed workspace metadata explicitly says editable=true; uv.lock:112 also records packages/api as editable. Electron resolves the uv Python and launches `-m avkit_api` (python-manager.ts:6-35). The MCP server consumes the app's backend descriptor and does not supply a competing backend launch path (mcp-server/src/config.ts:104-153). Working-directory changes therefore do not change this lookup.

The proposed branch tests only the package-derived candidate with is_file; an ordinary non-editable location without that candidate falls through to None, without searching the working directory. A non-editable install inside this repo's .venv can still derive the repo root. No arbitrary installed-package repository discovery is promised. The frozen return expression remains `Path(sys.executable).resolve().parent.parent / "deno" / "deno.exe"`; the new candidate is used only when not frozen (plan:120; task:50).

Settings displays the source token and actual path without expanding bundled into an installer claim (SettingsPage.tsx:145-154). The health schema preserves the same source enum; the inspected MCP health path does not reinterpret it. D-1620 is sound.

The test_fetch_deno.py:210-215 edit is explicitly a setup repair in row 2: isolate the absent-file case with a fake root and retain `is None`. It is not an amendment of that assertion under M-7.

Row 3 alone does not observe the yt-dlp options or prove Deno executed a challenge. Its real extraction plus health observation is supported by the unchanged production chain wiring.py:164-172 and adapter.py's runtime option injection, and by test_js_runtime_wiring.py:116-159,229-244. Together these establish that the resolved runtime reaches yt-dlp; no cookie/profile inspection is needed. A blocked live extraction remains INCOMPLETE under S6.

## Q3 — Guidance and README

Accepted DEV_RUNTIME_GUIDANCE, D-1621 and NO_NEW_FAILURE_TEXT. The fetch script has default pinned archive and licence URLs and SHA-256 values, verifies both before extraction, and writes packaging/deno-win64/deno.exe (fetch_deno_windows.ps1:6-12,33-55,74). It needs PowerShell and network access; it does not require developers to discover or supply a SHA themselves.

The README command is correctly placed after root-level uv sync and before cd ui (AC-175.6; README.md:205-212). It also supplies the Deno resource needed by an installer build following those source instructions. The installer fetch mechanism is unchanged. The sentence is conditional on a missing runtime and qualifies itself with “In a source checkout”; displaying that qualified sentence in any missing-runtime row is D-1621's accepted choice. No new extraction failure text is introduced.

## Q4 — Shared guidance and Copy link

Accepted COPY_LINK_GUIDANCE and DENO_LINK_WHEN_MISSING. The existing eSpeak block can be extracted with literal ids passed from SettingsPage.tsx; its text, URL, selectable span and ghost small button are all specified unchanged. AC-74.7's existing tests exercise detected/missing/absent backend cases and actual clipboard arguments (settings-tts-runtime.test.ts:269-301); row 7 keeps them unchanged. New unit cases cover Deno's missing and available states and copying exactly its URL, with no anchor or window.open.

D-96 holds: the planned component only calls writeClipboardText; neither row introduces href, window.open or openExternal. Row 9 and H1-6 explicitly keep AC-176.5 INCOMPLETE when the gated clipboard stage is skipped or voided, rather than treating a successful main stage as clipboard proof.

D-1627 does not break the GUI audit. Its settings id list is closed (gui-actions-audit.test.ts:30-50); the indexed eSpeak id stays literal and its index row stays unchanged (:395-397). The new Deno button is not a new command-registry entry, so the palette/index equality check at :437-445 does not require a new row.

## Q5 — Menu roles, shortcuts and About

Accepted APP_MENU_TEMPLATE, MENU_ABOUT and TRAY_UNCHANGED. Reusing fileMenu/editMenu/viewMenu/windowMenu delegates their copy/paste, reload, developer tools, zoom, close and quit behavior to Electron, rather than rebuilding abbreviated submenus. No app code currently supplies a different application menu or a packaged-only suppression of those roles. Preserving their expansion in packaged mode is the plan's intent; the exact packaged native menu was not launched in this review. The local Electron version is 42.11.18; the plan's memory-derived R1 version is not independent runtime evidence.

The shortcut sweep found no new conflict with CHORD_TABLE or F1. Reload/dev-tools/close/zoom chords are already reserved in registry/shortcuts.ts:141-163. Capture deliberately handles Ctrl+=, Ctrl+-, Ctrl+0 and native editing chords itself; this overlap predates the proposed menu. Capture's configurable global hotkey is also unchanged. Crucially, capture-inbox.test.ts:1082-1115 already sends the real zoom keys and checks both image zoom and pageZoomFactor==1. The full host suite supplies an observable for S9; a new conflict must stop rather than be dismissed as unchanged.

About supplies the actual main window as dialog parent and uses app.getVersion. Its menu has no accelerator and is reachable from the visible window; a tray-hidden or minimized window's menu is not an alternative tray entry. Check for updates explicitly restores/shows/focuses that window. The E2E recorder is specified only under AVKIT_E2E=1, with the production dialog branch covered separately by the unit fake. No tray bytes change.

## Q6 — Check for updates and held navigation

Accepted MENU_CHECK, MENU_PUSH_CHANNEL and OPEN_UPDATES. Both the menu and Check now ultimately call the same controller check (ipc.ts:511-514; app-updater.ts:417-423). That method intentionally ignores the configured schedule, including never. Its busy guard covers in-flight checks, downloading and installation; disabled dev runs do nothing. A downloaded ready update can be checked again exactly as with the card's Check now; the menu never calls install. An absent controller still permits navigation under AC-179.3.

The proposed held request uses the existing begin/settle/take and hashchange lifecycle (shell-nav.ts:28-81). An already mounted Settings page receives the cancelable event; a late mount takes the request once; leaving /settings before mount clears it. The navigation occurs before settlement, and AC-179.5 explicitly exercises both delivery paths and abandonment. There is no second update-check call in the renderer hook. Resolve the section element as noted in Summary.

The push adds no renderer-to-main channel. The listener uses the existing subscription/unsubscribe pattern, and the new preload key goes before pasteCaptureImage, preserving AC-132.12 and the 25-channel census.

## Q7 — Independent pin census

Accepted the named changed expectations: only the absent-file fixture setup and settings E2E fixture type need changes. The independently searched ui/tests, tests and mcp-server/tests revealed no omitted exact enumeration that the proposed new push or component extraction must change.

Not every related test is listed in Test pins: web-prefs-ipc.test.ts checks forbidden bridge keys and channel membership; settings-page.test.ts and login-item-ipc.test.ts check existing key presence; convert-page.test.ts, capture-page.test.ts and tts-page.test.ts inspect existing env.d.ts members; ipc-channels.ts is the unchanged literal fixture. These are additive-compatible checks, not missing assertion amendments. MCP's SETTINGS_UI_API_KEYS concerns settings leaves, which this plan does not change. Existing runtime row and eSpeak tests, exact channel lengths, pasteCaptureImage-last, AppShell listener count and tray behavior are covered by the listed pins and full suites. No generic “update tests” authorization is relied upon.

## Q8 — Order, gates and ownership

Accepted the dependency order: row 1 precedes 2; 4 precedes 7; 5 precedes 8; host Red 6 precedes renderer/menu Green and host Green 9. The frozen regression's Red wording needs only the clarification in Summary; it is not new failing behavior. All named source checker scripts exist in the Session 106 folder; the destination copies and new live-backend script are explicitly written by rows 0 and 3, so their current absence is expected.

H1-2 expressly requires full pytest with nothing deselected, full UI Vitest, Python/UI type and lint checks, new-Python formatting, OpenAPI drift checking and the UI build, with fail-fast behavior and identity before/after. Rows 6 and 9 bind remote evidence to snapshot commits and run ids; remote-run-2 must reject changed product inputs. The source checker already distinguishes product paths from later documentation/status edits (Session 106 row-check.py:65,351-355).

The additional AppShell.tsx, env.d.ts and tests do not overlap Session 108's owns list (grouping:165-179). The shared 06-gui.md and registry closeout writes remain serialized, Session 107 before 108. S1 explicitly retains Mat's execution authorization gate. S6-S8 record incomplete measurements honestly; unknown host/YouTube availability is not a plan finding.

## Checklist Results

| Check | Result | Procedure / observer | Exit | Evidence |
|---|---|---|---|---|
| PR-1 Plan/task alignment | pass | Codex compared both complete plan files | null | Same three MEUs, implementation order, 20 ACs and human execution gate |
| PR-2 Not started | pass | Read task status cells and handoff existence; inspect scoped git diff | 0 | 28 unstarted rows, no begun rows, no implementation handoffs, no scoped tracked product diff |
| PR-3 Task contracts | pass | Codex inspected task rows 0-H2-6 | null | Owners, deliverables, validation and dependencies specified |
| PR-4 Validation realism | pass | Codex traced future checks to production, existing tests and source checker files | null | Live backend, real Electron, full suites and explicit incomplete outcomes; minor Red clarification in Summary |
| PR-5 Sources and decisions | pass | Codex compared ACs, three homes, triage/grouping and HDP M-list | null | D-1620-D-1627 implement the accepted choices without taking a remaining mandatory-human decision |
| PR-6 Handoff/recheck readiness | pass | Codex read Handoff Set and H1/H2 task rows | null | Three named MEU handoffs and separate plan/execution reviews; round-2 census is not applicable |
| PR-7 Scope discipline | pass | Codex compared Out of Scope to supplied scope and build-plan homes | null | No required goal behavior silently deferred |
| PR-8 Reachability and negative cases | pass | Codex traced resolver/adapter, clipboard IPC and menu/controller/navigation | null | Named production producers and negative cases; no demonstrated false-pass of a materially missing deliverable |
| PR-9 Single-statement discipline | pass | Codex read named contracts and their AC/task references | null | No conflicting behavior definition affecting delivery; no paperwork finding raised |
| Product execution in this review | n/a | Not authorized by the read-only review | null | No product suites, Electron, network or SSH run |

Observed evidence, not future test results:

```json
{"schema_version":"evidence.v1","check_id":"s107-plan-readiness","procedure":"Read both complete plan files; compare status cells and named handoff existence; inspect package-derived root, editable install metadata and scoped git diff against HEAD.","observer":"codex-independent-reviewer","cwd":"P:/av-kit","scope":"Session 107 plan and explicitly named product paths","phase":"plan-review","exit_code":null,"result":"pass","tested_state":"HEAD b4d11f31c785b5e5a5d11d05745d1dda0480e36e; plan 9543d1a218ead59fff1f843e54969cc3cfc697dafe6e1cd0e55ffe0fa31505ef; task 9485b5d2bd3b0cfe5e1aae70b09d4f8e6f2069fdc8f67462e2fd74868f4f78d1; scoped tracked product diff empty","output":"parents[4]=P:/av-kit; pyproject.toml and packages markers present; editable=true; 28 unstarted task rows; no begun rows; all three implementation handoffs absent","fresh":true}
```

```json
{"schema_version":"evidence.v1","check_id":"s107-shortcut-regression-oracle","command":"rtk proxy rg -n 'Control\\+(Equal|Minus|0)|Ctrl\\+(=|-|0)|ZOOM_INPUTS' ui/tests/e2e/capture-inbox.test.ts ui/tests/unit -g 'capture-zoom*' -g 'capture-inbox.test.ts'","cwd":"P:/av-kit","scope":"Existing Capture zoom tests","phase":"plan-review","exit_code":0,"result":"pass","tested_state":"HEAD b4d11f31c785b5e5a5d11d05745d1dda0480e36e; inspected product paths unchanged","output":"capture-inbox.test.ts:1082 defines AC-66.13 real keyboard zoom; :1103 Control+Equal; :1110 Control+Minus; :1114 Ctrl+0 Fit assertion; :1105,:1112,:1115 assert pageZoomFactor(app)==1","fresh":true}
```

```json
{"schema_version":"evidence.v1","check_id":"s107-runtime-and-menu-contract-trace","procedure":"Read wiring.py, js_runtime.py, adapter runtime injection, integration/API runtime tests, Settings dependency rows, gui-actions audit, updater check guard, preload and shell-nav lifecycle; compare to the corresponding plan contracts and AC negatives.","observer":"codex-independent-reviewer","cwd":"P:/av-kit","scope":"DEV_DENO_FALLBACK through TRAY_UNCHANGED","phase":"plan-review","exit_code":null,"result":"pass","tested_state":"HEAD b4d11f31c785b5e5a5d11d05745d1dda0480e36e; inspected tracked product paths unchanged","output":"Setting/bundled/PATH order intact; bundled is displayed with actual path; clipboard-only link supported; check uses existing guarded controller; held request is consumed once or cleared on route departure; no new renderer-to-main channel required","fresh":true}
```

## Verdict

**approved** — the plan does the requested work and is fit to put before Mat. The two minor clarification notes do not demonstrate a High or Critical delivery failure. No implementation, live extraction, system clipboard result or packaged native dialog is certified by this plan review. Execution remains gated on Mat's word.

Report validation: the repository's read-only review-state validator exited 0 and parsed `review_mode=plan; round 1 of 3; verdict=approved; open findings=0`. The coordinator must still validate and record this verdict in the registered loop; this review did not mutate the ledger.

```json
{"schema_version":"evidence.v1","check_id":"s107-report-structure","command":"rtk proxy .venv/Scripts/python.exe -B tools/validate_closeout_artifacts.py --review C:/Temp/av-kit/s107-plan-review-round-1.md --review-state-only --expected-review-mode plan --expected-target-plan docs/execution/plans/2026-11-28-runtime-and-app-menu/implementation-plan.md --max-review-rounds 3 --output C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/review/report-state.json","cwd":"P:/av-kit","scope":"Temporary round-1 report","phase":"plan-review","exit_code":0,"result":"pass","tested_state":"Session 107 round-1 report; plan/task hashes recorded above","output":"OK: review_mode=plan; round 1 of 3; verdict=approved; open findings=0; state receipt written","fresh":true}
```
