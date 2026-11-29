---
date: "2026-11-28"
review_mode: "execution"
target_plan: "docs/execution/plans/2026-11-28-runtime-and-app-menu/implementation-plan.md"
verdict: "approved"
findings_count: 0
template_version: "2.2"
requested_verbosity: "standard"
agent: "codex-independent-reviewer"
loop_id: "ram-execution-2026-11-28-runtime-and-app-menu"
round: 2
---

# Critical Review: runtime-and-app-menu

> **Review Mode**: execution
> **Verdict**: approved

## Scope

**Intent anchor:** a developer who runs the app from a clone gets the repo's Deno without setting a path, the Settings row that says no runtime was found tells the user where to get Deno, and the window's menu bar has a Help menu with About av-kit and Check for updates.

**Intent achieved: yes, for the delivered scope with S7 retained.** Independent Codex review of Claude Code/Anthropic's Session 107, MEU-175, MEU-176 and MEU-179. Reviewed the plan/task, all three implementation handoffs, product/test delta from baseline `b4d11f3`, row-0 copies for already-dirty canon/register files, related runtime/navigation/updater code, pins and retained receipts. Applied behavioral IR/DR/PR checks. Approved decisions and scope exclusions stand; process paperwork is outside this review.

**tested_state:** `b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363`.

Independently obtained using `identity.py --state-only`, the existing environment and ELECTRON_RUN_AS_NODE unset. It exactly matches the gate's before/after identities and H1-6b. There is no difference attributable to global-ignore access. Neither prohibited settings nor the global-ignore file was opened. The v2 verdict schema forbids an extra top-level `tested_state` property; the JSON summary/checklist therefore carry the value.

Repository files were not edited. This report is the assigned temporary deliverable for the coordinator to copy. Reviewer writes were confined to this report and permitted scratch probes/receipts under the session's `exec-review/`. No install, build, Vitest, Electron, backend, remote command or network request was started by the reviewer.

## Findings

| # | Severity | Blocking | Kind | Finding | File:Line | Recommendation | Status |
|---|---|---|---|---|---|---|---|

## Q1 — Goal

**Accepted: each goal part is implemented and supported at its declared verification level.**

| Goal part | Criteria and implementation | Evidence accepted |
|---|---|---|
| Dev clone finds repo Deno without a setting | AC-175.1–4, .6–7; `wiring.py:120`, `:124`; `README.md:209` | Row 1: five assertion failures; row 2: 43 passed; reviewer: 27 passed; row 3: bundled repo path and completed no-cookie extraction. |
| Missing runtime row gives the source-checkout instruction and Deno releases URL | AC-175.5; AC-176.1–3; `SettingsPage.tsx:160`; `CopyLinkGuidance.tsx:20` | Row 4: four assertion failures; row 7: 67 passed; full UI receipt and unchanged AC-74.7 pins. |
| Help has About av-kit and Check for updates | AC-179.1–7; `app-menu.ts:25`, `:47`, `:66`; `updates-open.ts:18` | Row 5: seven assertion failures; row 8: 89 passed; source wiring and independent held-request probe. |
| Real Electron link/clipboard/menu behavior | AC-176.4, AC-176.5, AC-179.8 | INCOMPLETE: specs written and statically checked, never run; S7/B-6/B-9. No runtime pass is inferred. |

Approval concerns the delivered part. It does not complete the three E2E criteria or promote MEU-176/MEU-179.

## Q2 — Dev runtime

**Accepted: DEV_DENO_FALLBACK, RUNTIME_ORDER_UNCHANGED, DEV_RUNTIME_GUIDANCE and NO_NEW_FAILURE_TEXT.** `Path(wiring.__file__).resolve().parents[4]` reaches this checkout's root, independent of cwd. The new branch returns only an actual file; absent files and a directory named deno.exe return None. The existing frozen return expression is byte-for-byte unchanged, and the frozen path cannot take the new source branch (`wiring.py:131–134`).

`JsRuntimeLocator.resolve()` still reads the setting first, then bundled, then PATH (`js_runtime.py:79–94`). The repo copy therefore reports bundled without a schema/source change. The AC-141.13 edit supplies a temporary root and leaves `assert wiring.bundled_deno() is None` intact (`test_fetch_deno.py:210–219`).

The live receipt says `dev-backend: ok source=bundled path=P:\av-kit\packaging\deno-win64\deno.exe status=completed`. Its health JSON records available=true, version=2.9.8, source=bundled, solver=true; its job JSON records status=Done, progress=1.0 and file_size=252182 for the public video. The checker starts a backend with fresh scratch app data, sets only the scratch download destination and never configures browser/file cookies. Browser cookie mode remains Mat's manual check; this receipt does not claim it ran.

## Q3 — Download link

**Accepted: COPY_LINK_GUIDANCE and DENO_LINK_WHEN_MISSING.** The extracted component preserves the old eSpeak text, URL, classes, button variant/size and literal ids. The missing-runtime branch adds the Deno URL and its two ids; the available branch renders neither. The only click action is `window.api.writeClipboardText(url)` (`CopyLinkGuidance.tsx:29–30`); neither row creates an external navigation path.

AC-74.7's file is byte-identical to baseline and passed in the retained full UI run. The new unit assertions check selectable URL text, button text, exact single clipboard call, no anchor/window.open, both available/missing cases and shared-component use.

The two AC-176.4 tests exercise missing and available API responses against ids present in the row and registry (`settings.test.ts:948`, `:961`; `test-ids.ts:514–515`). AC-176.5 primes a sentinel and requires the exact Deno URL from Electron's system clipboard (`copy-system-clipboard.test.ts:189`). These are appropriate assertions for the criteria; their execution and the gated clipboard outcome remain unproven.

## Q4 — App menu

**Accepted: APP_MENU_TEMPLATE, MENU_CHECK, MENU_ABOUT, MENU_PUSH_CHANNEL, OPEN_UPDATES and TRAY_UNCHANGED.** `index.ts:561` installs once immediately after constructing/assigning the main window. The four existing menu roles precede Help; its two custom items carry no accelerators. Check restores when minimized, then shows, focuses, sends the no-payload push and reads/calls the controller. A missing controller is handled explicitly. The actual install supplies an existing window; close-to-tray hides that live window. No concrete missing/destroyed-window path caused by this delta was found.

The unchanged controller's `enabled && !busy()` guard (`app-updater.ts:418–422`) retains disabled/busy behavior. About supplies the app version and, under AVKIT_E2E=1, the installed hook records the options without a dialog.

The new channel is push-only: the renderer-to-main list remains 25, and preload places onMenuOpenUpdates before pasteCaptureImage. Both the preload subscription and Settings event listener return removal functions (`preload.ts:106–115`; `SettingsPage.tsx:450–468`; `updates-open.ts:37`).

The held-request helper joins duplicate outstanding requests, clears received/taken requests, and removes a held request on a route change away. The independent in-memory probe below passed five checks, including a later return to Settings after cancellation. The retained RTL test also mounts real Settings, checks focus, consumes once and verifies unsubscription. No stale reveal or component subscription leak was found.

The unrun app-menu E2E file asserts the real menu roles/items, navigates from Download through the menu item to an Updates card in the viewport, verifies disabled state and records exactly one About version call (`app-menu.test.ts:56`, `:78`, `:107`). Its assertions cover AC-179.8; they are not a runtime result. The tray source remains byte-identical.

## Q5 — Evidence path

**Accepted on their merits: D-1628, D-1629 and D-1630.**

- D-1628: comparing the saved row-4 test bytes with the current file shows only two comment lines and `client.clear()` before rendering. Assertions, titles and fixture values are unchanged. The relevant Red failures occur before the second render, so the original Red evidence still establishes the missing behavior.
- D-1629: the row-5 comparison shows a stored Settings render result and replacement of two in-body cleanup calls with that render's unmount. Assertions, titles and fixture values are unchanged. The original AC-179.5 Red fails at the module-existence assertion. Keeping the product subscription's normal unmount cleanup is correct; a product listener leak would not repair this test.
- Cache note: both clear-cache receipts explicitly show results-cache and fs-module-cache removal before the successful Green runs. The described stale Red glob yields a missing-module failure. There is no evidence of an unearned Green in the gate: all 169 files/1827 tests pass at the same current source identity, including the 11 added unit cases. This review does not claim the gate disabled Vitest caching.
- D-1630: all 28 recorded gate steps were checked against their exit sidecars. The six successful full steps each have exit 0; remote-run-2 alone has exit 1, and the whole gate retains exit 3. Identity-before and identity-after agree. The separate full-stage record describes those six steps and explicitly excludes the blocked remote step; it does not claim Electron passed.

## Q6 — Gate, pins and canon

**Accepted: gate run 3 is accurately recorded as blocked with its other steps passing.** It ran 2 identity steps, 19 static steps and 7 full-stage steps. The static steps cover types, lint, Python format, task/scope/endings/pins/Red/tray/canon and the seven checker selftests. Their exits are all 0.

| Gate full step | Exit | Decisive receipt observation |
|---|---|---|
| ui-tests | 0 | 169 passed files; 1827 passed tests |
| py-tests | 0 | 3417 passed, 37 warnings in 395.53s; no deselection in argv |
| ui-build | 0 | renderer built in 4.40s; main/preload build also completed |
| openapi | 0 | no drift output |
| state-render | 0 | Drift check passed; 180 MEUs, 12 phases |
| issues-render | 0 | known-issues.md is up-to-date |
| remote-run-2 | 1 | no snapshot 9 because row 6 is blocked; B-9/S7 retained |

All eleven unchanged pin files match baseline bytes. The four growing test/id files contain the planned additions; the two named replacements are the fake-root setup and AssetRows type widening. The row-0 copy hashes were independently checked and all matched baseline-scope.json.

Direct comparison with row-0 copies confirms the two 02 Delivered notes, the 07 note and the 06 Dependencies cell. The link/menu notes explicitly state that Electron E2E has not run. Register checks confirm DEV-APP-NO-JS-RUNTIME resolved with the real unit/live evidence, while SETTINGS-JS-RUNTIME-NO-DOWNLOAD-LINK and APP-MENU-NO-UPDATE-ENTRY remain open. Only MEU-175 moved to ready_for_review; the other two remain pending. Both generated render checks pass. The Session 107 focus entry repeats this split truthfully.

## Q7 — Safety and fidelity

**Accepted within the inspected code, commands and receipts.** The product delta adds no publish/upload/tag/version operation. The live checker addresses the loopback API and requests public YouTube media for reading; its local POST/PUT calls only control scratch jobs/settings. It stops only its own backend process tree. There is no cookie/profile read or write to YouTube in that checker. No packet-level host inventory is available, so this is not a claim about every CDN/DNS request.

Protected runtime/schema/OpenAPI/error-text/tray/packaging paths have no tracked delta. Line-ending checks pass for all 58 scope paths, including the explicitly allowed generated LF registers. Scope checks pass, and the shared Session 108/grouping files were judged against their recorded baseline rather than attributed to this work.

HEAD remains the specified baseline on main, the real index has no staged paths, and the stash list is empty. The row-6 artifact is the planned unreferenced snapshot commit object, not a branch commit; no remote run used it. No commit/push/revert operation appears in the reviewed execution cells. No added-text home-folder or personal-email candidate was found in the scoped files/handoffs. No prohibited file or real application data was opened by the reviewer.

## Checklist Results

All reviewer subprocesses used RTK proxy. For checks, PYTHONDONTWRITEBYTECODE=1, TMP/TEMP=`C:/Temp/av-kit/2026-11-28-runtime-and-app-menu/exec-review/tmp`, RECEIPTS_DIR=`C:/Temp/av-kit`, and ELECTRON_RUN_AS_NODE was unset. The first two uv invocations could not access the default cache (exit 2); reruns set UV_CACHE_DIR to the permitted scratch directory and passed without sync/install. These reviewer setup failures are not product failures.

### Information Retrieval (IR)

| Check | Result | Procedure / command | Exit | Evidence |
|---|---|---|---|---|
| Intent and AC coverage; IR-1/IR-7 | pass | Manual source/receipt comparison by codex-independent-reviewer | null | All 20 own ACs accounted for; 17 evidenced and 3 explicitly INCOMPLETE. Live backend evidence accepted for AC-175.7. |
| Independent input identity | pass | `rtk proxy uv run --no-sync python docs/execution/plans/2026-11-28-runtime-and-app-menu/identity.py --state-only` | 0 | Exact gate/H1-6b match shown above. |
| API write/error mapping, stub persistence | n/a | No new API route, persistence layer or product stub in scope | null | Existing scratch API calls are verification, not a new product contract. |

### Design Review (DR)

| Check | Result | Procedure / command | Exit | Evidence |
|---|---|---|---|---|
| Runtime/link/menu contracts and negative paths | pass | Manual code/AC comparison and in-memory OPEN_UPDATES probe by codex-independent-reviewer | null | Source and tests agree; probe 5/5 pass; no new external navigation/channel. |
| Canon and status fidelity | pass | `row-check.py canon`, `register`, `status MEU-175 ready_for_review`; both `render --check` commands through `rtk proxy uv run --no-sync python` | 0 each | 0 problems; resolved/open/open; ready_for_review; generated regions match. |
| Pins, endings and scope | pass | `pins-scan.py --check`, `eol-check.py`, `row-check.py red-unchanged`, `tray-unchanged`, `scope-paths`, through the same Python prefix | 0 each | 0 problems; eleven unchanged pins; tray hash unchanged; 58 endings checked. |

### Post-Implementation Review (PR)

| Check | Result | Procedure / command | Exit | Evidence |
|---|---|---|---|---|
| Independent affected Python behavior | pass | `rtk proxy uv run --no-sync python -m pytest tests/unit/test_dev_deno_fallback.py tests/unit/test_fetch_deno.py -p no:cacheprovider` | 0 | 27 passed in 2.83s. |
| Red/Green and current full-stage evidence | pass | Manual saved-byte diff and gate/sidecar audit by codex-independent-reviewer | null | Setup-only repairs; original assertion Reds; 28 step sidecars agree; current state matches. |
| Real Electron and system clipboard | n/a | S7/B-6/B-9 accepted as instructed | null | AC-176.4/.5 and AC-179.8 remain INCOMPLETE; no reviewer launch or remote call. |
| Reviewer write boundary | pass | Manual path audit and unchanged identity, codex-independent-reviewer | null | Report/scratch only; no repository edit. |

### Test rigor audit (IR-5)

| Scoped tests | Rating | Basis |
|---|---|---|
| test_dev_deno_fallback.py: five cases | Strong | Exact paths/sources, alternate cwd, absent/directory/frozen cases, lookup precedence and README-helper negative controls. |
| test_fetch_deno.py: changed setup | Strong | Existing assertion retained; isolated temp root; 22 tests independently pass. |
| settings-runtime-link.test.ts: four cases | Strong | Missing/available, exact single copied value, no navigation and shared piece/source contracts. |
| app-menu.test.ts: five cases | Strong | Exact template/call order, missing controller, disabled result, E2E About suppression, install count and tray hash. |
| menu-open-updates.test.ts: two cases | Strong | Real Settings focus, mount-held/drop paths, hook unsubscription, channel rejection/count and preload order. |
| settings.test.ts: two added E2E cases | Strong assertions; unrun | Real row under both seam states, matching ids and absent URL/button negative. |
| copy-system-clipboard.test.ts: added E2E case | Strong assertions; unrun | Primed sentinel must become exactly the releases URL on system clipboard; existing gated stage retained. |
| app-menu.test.ts E2E: three cases | Strong assertions; unrun | Actual menu, viewport/card/disabled state and recorded About version/call count. |
| Retained AC-74/132/141 and other named pins | Strong | Existing positive/negative contracts preserved by bytes and passing retained gate. |

### Durable reviewer observations

```json
{"schema_version":"evidence.v1","check_id":"ram-review-identity","command":"rtk proxy uv run --no-sync python docs/execution/plans/2026-11-28-runtime-and-app-menu/identity.py --state-only","cwd":"P:/av-kit","scope":"independent current D6 identity; ELECTRON_RUN_AS_NODE unset","phase":"static","exit_code":0,"result":"pass","tested_state":"b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363","output":"b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363"}
```

```json
{"schema_version":"evidence.v1","check_id":"ram-review-unit","command":"rtk proxy uv run --no-sync python -m pytest tests/unit/test_dev_deno_fallback.py tests/unit/test_fetch_deno.py -p no:cacheprovider","cwd":"P:/av-kit","scope":"pure affected Python units, scratch tmp only","phase":"targeted","exit_code":0,"result":"pass","tested_state":"b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363","output":"collected 27 items; test_dev_deno_fallback.py 5 passed; test_fetch_deno.py 22 passed; 27 passed in 2.83s"}
```

```json
{"schema_version":"evidence.v1","check_id":"ram-review-gate-audit","procedure":"Read gate run 3, compare its 28 step exits with every ram-D6-<step>.txt.exit, inspect full-step summaries and compare their before/after identity with the independent result.","observer":"codex-independent-reviewer","cwd":"P:/av-kit","scope":"retained session gate, not a reviewer rerun","phase":"static","exit_code":null,"result":"pass","tested_state":"b4d11f31c785b5e5a5d11d05745d1dda0480e36e+d2eba340f5e19c2c167d7b5e8e92ff0c07045922cee790b49244114f0dab2363","output":"28 sidecars agree: 27 exit 0, remote-run-2 exit 1; gate exit 3. UI 169 files/1827 tests; Python 3417 passed. Independent state equals gate before/after and H1-6b."}
```

The following exact in-memory Node probe ran through `rtk proxy node -e <source below>` from P:/av-kit (exit 0). It transpiles current source in memory, uses an EventTarget/React subscription stub, writes no compiled file and starts no app. It is a targeted held-request probe, not Electron/RTL verification.

```javascript
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const ts = require('./ui/node_modules/typescript');
const window = new EventTarget();
window.location = {hash: ''};
class HashChangeEvent extends Event {}
class CustomEvent extends Event { constructor(type, options) { super(type, options); } }
let cleanup, callback, unsubscribed = 0;
window.api = { onMenuOpenUpdates: cb => { callback = cb; return () => { callback = undefined; unsubscribed++; }; } };
const cache = {};
function load(path) {
  if (cache[path]) return cache[path];
  const mod = {exports:{}};
  const js = ts.transpileModule(fs.readFileSync(path,'utf8'), {compilerOptions:{module:ts.ModuleKind.CommonJS}}).outputText;
  const req = name => name === 'react' ? {useEffect: fn => {cleanup = fn();}} :
    name.endsWith('/shell-nav') ? load('ui/src/renderer/src/lib/shell-nav.ts') : require(name);
  vm.runInNewContext('(function(require,module,exports){'+js+'\n})', {window,Event,CustomEvent,HashChangeEvent})(req,mod,mod.exports);
  cache[path] = mod.exports; return mod.exports;
}
const open = load('ui/src/renderer/src/features/settings/updates-open.ts');
const nav = load('ui/src/renderer/src/lib/shell-nav.ts');
open.useMenuOpenUpdates();
assert.equal(typeof callback, 'function');
callback(); callback();
assert.equal(nav.currentRoute(), '/settings');
assert.equal(open.takeHeldOpenUpdates(), true);
assert.equal(open.takeHeldOpenUpdates(), false);
let reveals = 0;
function mounted(event) {event.preventDefault(); reveals++;}
window.addEventListener(open.OPEN_UPDATES_EVENT,mounted);
callback();
assert.equal(reveals,1);
assert.equal(open.takeHeldOpenUpdates(),false);
window.removeEventListener(open.OPEN_UPDATES_EVENT,mounted);
nav.navigateShell('/');
callback();
nav.navigateShell('/transcript');
nav.navigateShell('/settings');
assert.equal(open.takeHeldOpenUpdates(),false);
cleanup();
assert.equal(callback,undefined);
assert.equal(unsubscribed,1);
console.log('OPEN_UPDATES: duplicate held request joins; take exactly once; mounted event consumed; route-away clears; subscription removed: 5/5 pass');
```

```text
OPEN_UPDATES: duplicate held request joins; take exactly once; mounted event consumed; route-away clears; subscription removed: 5/5 pass
```

## Verdict

**approved** — no evidence-backed behavioral or contract finding in the delivered scope. MEU-175 is supported by unit and live evidence. The link and menu implementations pass their retained unit/static checks; AC-176.4, AC-176.5 and AC-179.8 remain INCOMPLETE under S7. The full session gate remains blocked (exit 3), not a full-session pass.

The coordinator can record this round and continue the authorized closeout while preserving those pending MEUs/open issues. The E2E follow-up remains rows 6 and 9 on the required host runtime. No commit, push, tag or release is authorized by this review.

🕐 Completed: 2026-11-28 15:19 (EST)

## Recheck (round 2)

### Prior Pass Summary

| Finding | Prior Status | Recheck Result |
|---|---|---|

### New Findings

| # | Severity | Blocking | Kind | Finding | File:Line | Recommendation | Status |
|---|---|---|---|---|---|---|---|

### Q1 — Goal

**approved; intent_achieved=yes.** This recheck covers only the DELL-7020 runs and their closing delta, not round 1's approved implementation or Session 108.

**Intent anchor:** a developer who runs the app from a clone gets the repo's Deno without setting a path, the Settings row that says no runtime was found tells the user where to get Deno, and the window's menu bar has a Help menu with About av-kit and Check for updates.

The clone/Deno part retains round 1's AC-175.1–7 evidence, including the successful live no-cookie extraction; it was not rerun here. The remaining Electron criteria now have runtime evidence:

| Criterion | Accepted observation at row 9, `r20261129T031842Z-10ca8eb` |
|---|---|
| AC-176.4; DENO_LINK_WHEN_MISSING | Both real-Electron Settings tests passed: the missing row contains the exact Deno releases URL and Copy link; the available row contains neither (`ui/tests/e2e/settings.test.ts:948`, `:961`). |
| AC-176.5; COPY_LINK_GUIDANCE | The gated stage actually ran. Its test primes a sentinel, clicks the real button and reads exactly `https://github.com/denoland/deno/releases` from Electron's system clipboard (`ui/tests/e2e/copy-system-clipboard.test.ts:189`). |
| AC-179.8; APP_MENU_TEMPLATE, MENU_CHECK, MENU_ABOUT, MENU_PUSH_CHANNEL, OPEN_UPDATES | Three tests passed: exact four roles plus Help and both item labels; menu Check opens Settings with Updates in view and the dev controller still disabled; About records one av-kit/version call (`ui/tests/e2e/app-menu.test.ts:56`, `:78`, `:107`). |

The About test records the real handler's dialog options under the declared E2E hook; it does not display a native modal. The Check test proves the declared dev-run behavior, not a new installed update/download test. Those are the AC's boundaries. No new installed-app or mini-air pass is inferred.

**tested_state:** `331b973e13d2e3e0e6cadea6c89af7a0e582b00b+c30dcf54f982f45aa6619e04edbb1b79ff37f72ec794625b44d51ce90f2ed59a`, independently obtained with `identity.py --state-only` and ELECTRON_RUN_AS_NODE unset. It exactly matches dispatch. The sandbox lists `.claude/settings.local.json` as an extra untracked name; identity.py excludes it before reading/hashing, so there is no identity difference. Neither that file nor the global ignore file was opened. The verdict schema has `additionalProperties: false` and no top-level `tested_state`; the JSON summary and identity checklist carry this value.

### Q2 — Red then Green

**Accepted: genuine feature-assertion Red followed by Green, with unchanged specs.** The row-6 summary names `2bc0d8496b299b3adcf0232b19f38255c6d4c7aa`; its actual tree is `44d4b20e23ef52322065578a5b38c94916346e5f`, exactly the saved snapshot's tree. All three E2E spec blobs are identical in this snapshot, `10ca8eb` and HEAD. The Red Settings product is unchanged from `b4d11f3`; `CopyLinkGuidance.tsx`, `app-menu.ts` and `updates-open.ts` are absent there. Red therefore contains the specs without these features.

The main Red failures are the missing guidance's `expect(locator).toContainText(expected)`, missing Help in the exact roles assertion, and `false` for each missing menu item. The gated AC-176.5 Red is `expect(locator).toBeVisible()` on the absent Copy link button. These are missing-feature assertions after successful app launches, not collection, launch or harness failures. The available-runtime negative case already passed at Red, as expected.

Row 9's summary names `10ca8ebf0fcf8fd32c722c5104e8496f10d1d38a`, actual tree `0fb55b267bebc2b420a03af13b363a3d224d8868`: the delivered Green commit. Its new runtime/link/menu modules, Deno wiring and these specs match HEAD. No product or test file changes in this delta. D-1631/D-1634's commit choices are accepted on this binding; a new snapshot 9 is unnecessary. The refused first attempt is explicitly `commit-unknown exit=26 run=none receipts=none`, not another host run.

### Q3 — Parity rule

**Accepted for the fixed DELL-7020 receipts and baseline.** `dell-parity.py:64–78` checks the supplied labels and removes only main-stage `new` rows matching the baseline's file name, full title and status, excluding all three OWN_FILES. The actual reports use flat spec names. The only rows accepted in these two runs are the same two unexpected capture-picker rows in Session 108's `r20261129T005550Z-9094ca3`; their diagnostics also match that baseline. No own-file failure, different title/status or new failure elsewhere is removed. Gated rows are never filtered.

`dell-parity.py:79–108` uses `run-check.py`'s own `parse` and `check`, with the main/gated reports copied unchanged. Red assertion rules, Green required ACs and gated-record rules remain in force. The only forgiven diagnostic is the exact Green `expected ok exit=0, got new-failures exit=40`, and only with at least one accepted row, no remaining main new row and no gated new row. Report/summary disagreement and every other diagnostic remain failures. This is a comparison against the chosen baseline, not independent proof of a failure's cause from arbitrary or fabricated receipts.

Independent results, all exit 0: `dell-parity.py --selftest`: **7/7, 0 wrong**; `run-check.py --selftest`: **29/29 ok**; parity replay at Red: **2 accepted host rows, 4 main new rows left, AC-176.5 failed, 0 problems**; replay at Green: **2 accepted host rows, 0 main new rows left, AC-176.4 passed (2), AC-179.8 passed (3), AC-176.5 passed, 0 problems**.

The seven parity fixtures cover its positive paths, changed status, unknown row, own file, required-main failure and Red matching. They omit direct gated-new/zero-accepted/host-label checks. Thirteen independent scratch cases rejected: a new gated row, gated AC failure, exit 40 without an accepted row, wrong run label, wrong baseline label, missing gated object, wrong exit, extra main row, missing main report, summary/console exit mismatch, and a baseline-matching failure in each of the three protected spec files. **13 cases, 0 wrong.** No omitted case demonstrated a material false pass for this work.

### Q4 — Temporary gate

**Accepted: restored byte for byte, with an explicit stage-count effect.** The saved before copy, current `tools/e2e_host/known-failures.json` and HEAD's blob are byte-identical: SHA-256 `bad67df4b96654ba301db69094be1e6d669b47128f8b2b0b51193f68f4bc6662`. Its diff is empty; current gated entries name only mini-air. The before/after receipts and actual gated reports support D-1632's temporary use of the two dell-7020 entries during the runs.

They did change the main stage's population: `tools/e2e_remote.py:1352–1366` excludes gated files from main's expected specs and counts them separately. These entries moved the two clipboard files, six tests, to the gated stage; they did not turn their results into known failures or skips. Main has 282 tests with zero skipped/flaky; gated has all six tests, with the one genuine AC-176.5 Red failure and all six Green passes. No non-clipboard main failure is concealed by that move. I do not treat this as approval to commit a permanent dell-7020 entry or install .NET.

### Q5 — Records

**Accepted: the new Ran/Cleared notes, Delivered notes, issue resolutions and status transitions match the substantive results.**

| Row | Run | Main | Gated |
|---|---|---|---|
| 6 | `r20261129T030635Z-2bc0d84` | 282 tests; 276 expected, 6 unexpected; zero skipped/flaky | `run`, `no-remote-session`; 6 tests, 5 expected/1 unexpected; primer 2/2, other 3/4; AC-176.5 failed |
| 9 | `r20261129T031842Z-10ca8eb` | 282 tests; 280 expected, 2 unexpected; zero skipped/flaky | `run`, `no-remote-session`; 6/6 expected; primer 2/2, other 4/4; AC-176.5 passed |

Both raw runs retain exit 40; the Green pass is the bounded parity-check result, not a claim that raw E2E returned zero. The handoffs disclose both values. Task notes (`task.md:55`, `:59`, `:102`, `:125`), 02/07's Delivered notes (`:719`, `:483`), the two issue verification records and the MEU status renderings agree. Historical mini-air refusals remain labeled first attempts; no DELL-7020 result is represented as a mini-air run. Older original-run wording remains historical and is superseded by the new DELL-7020 sections.

The D-1301 paragraph (`MEU-176-handoff.md:98`) accurately says the local checker prints `counts` with primer 2/2 in both runs while leaving whether DELL-7020 contributes to the mini-air tally undecided. The issue's tally is unchanged. Both issue/render checks, both handoff validators and the ready_for_review check independently exit 0. No new full session-gate run is claimed; round 1's retained gate evidence and blocked history remain historical.

### Q6 — D-1635 refusals

**Accepted as fully accounted-for refusals; the causal wording needs precision.** Independent `row-check.py canon` reproduced exactly three problems (exit 1), one for each canon file. `canon()` compares entire current bytes to saved `canon-before` bytes plus the fixed `canon-edit.py.EDITS`, which still describe E2E as unrun. Reconstructing those expected bytes matches commit `10ca8eb` for all three files after Git's LF normalization. From that commit to HEAD, only `06-gui.md` changed, by Session 108's Delivered note. In this round, 06 is unchanged; the only 02/07 diffs are the disclosed E2E Delivered-note updates. Nothing else is behind the three refusals.

Thus D-1635's sentence saying Session 108 changed all three files is overbroad: Session 108 explains 06; this round's legitimate replacement of the old E2E notes explains 02/07. This is a clerical explanation correction, not missing product work or a reason to change the checkers.

Independent `row-check.py register` reproduced exactly the two disclosed problems (exit 1). `row-check.py:342–356` uses only the presence of a B-6/B-9 heading to demand `open`; it never examines the Cleared notes or completed row status. DEV-APP-NO-JS-RUNTIME passes; the two now-resolved issues are its only objections. The issue diff changes only those two issues' status/verification/resolution fields. Independent ready_for_review and generated-state checks pass. Neither refused command is reported as a passing command.

### Q7 — Safety and fidelity

**Accepted within this delta and the inspected local evidence.** HEAD remains `331b973`; index and stash are empty. No new commit/revert appears in the relevant HEAD reflog, and no delta execution step calls for commit, push, tag, stash or revert. No release/media publication or upload is evidenced; the remote E2E transport is the authorized transfer of test source to DELL-7020. Both run summaries explicitly say installer `not-run`. The menu check uses the dev-disabled controller and About uses its declared recording hook. The reviewer started no remote command, host, Electron, product suite, installation/build or network request, and opened no prohibited file or real application data.

One setup statement is stale: local `origin/main` already points to HEAD, with `update by push` at 2026-11-28 22:02:51 EST, before row 6 began at 22:06:35 EST. I therefore do not certify “nothing is pushed” as the current state, or infer the actor/authorization of that earlier push. No network verification was performed, and no push during the reviewed reruns is shown.

Byte checks confirm LF for the plan, task and both handoffs; CRLF for 02, 07 and known-issues.yaml. `eol-check.py` passes all 58 scope paths; scope, Red hashes and TRAY_UNCHANGED pass. A scan of added text, the full new parity script and both complete handoffs found zero literal home-folder or email candidates. The reviewed new text contains no real user-file name; the host config remains expressed as `~/.config/av-kit/…`. MEU-176 and MEU-179 are correctly `ready_for_review`, not `approved`, before this verdict.

Reviewer setup: uv initially refused the inaccessible default cache (exit 2); setting UV_CACHE_DIR under the permitted temporary directory allowed the same checks to run without sync/install. PYTHONDONTWRITEBYTECODE=1, TMP/TEMP under `exec-review/tmp`, RECEIPTS_DIR and unset ELECTRON_RUN_AS_NODE were used for all Python check/probe runs. No repository file was edited.

### Corrections Applied

- None by the reviewer; the review is read-only. The coordinator's completed changes are the evidenced row clearances, issue resolutions, Delivered notes, handoff evidence and ready_for_review transitions.

### Independent check evidence

`R` below denotes `C:/Temp/av-kit/2026-11-28-runtime-and-app-menu`; `P` denotes `docs/execution/plans/2026-11-28-runtime-and-app-menu`. Commands ran from `P:/av-kit` through `rtk proxy uv run --no-sync python`, with the environment described above.

| Command arguments after the Python prefix | Exit | Decisive output |
|---|---|---|
| `P/identity.py --state-only` | 0 | Exact dispatch identity quoted under Q1. |
| `P/dell-parity.py --selftest` | 0 | `selftest: 0 wrong` (7 cases). |
| `P/run-check.py --selftest` | 0 | `run-check selftest: 29/29 ok`. |
| `P/dell-parity.py R/ram-row6-run.txt --baseline C:/Temp/av-kit/e2e-remote/r20261129T005550Z-9094ca3/summary.json -- --expect-red "AC-176.4 the missing runtime row" --expect-red AC-179.8 --gated-record R/exec-review/red-gated.json` | 0 | Two host rows accepted; four feature-assertion failures; gated AC-176.5 failed; `dell-parity: 0 problem(s)`. |
| `P/dell-parity.py R/ram-row9-run.txt --baseline C:/Temp/av-kit/e2e-remote/r20261129T005550Z-9094ca3/summary.json -- --expect-green --require-main AC-176.4 --require-main AC-179.8 --gated-record R/exec-review/green-gated.json` | 0 | AC-176.4 passed (2), AC-179.8 passed (3); primer 2/2, other 4/4, AC-176.5 passed; `dell-parity: 0 problem(s)`. |
| `R/exec-review/adversarial.py` | 0 | `adversarial: 13 cases, 0 wrong`. |
| `R/exec-review/probe.py`; `R/exec-review/fidelity.py` | 0 each | All three specs byte-identical Red/Green/HEAD; saved/actual trees match; gate before/current/HEAD byte-identical; no unexplained canon diff; privacy candidates 0. |
| `P/row-check.py canon`; `P/row-check.py register` | 1 each | Exactly the three whole-file canon mismatches and two heading-based register objections explained under Q6. |
| `P/row-check.py scope-paths`, `red-unchanged`, `tray-unchanged`, `status MEU-176 MEU-179 ready_for_review` | 0 each | Zero problems; statuses ready_for_review. |
| `P/eol-check.py` | 0 | `58 scope path(s), 0 problem(s)`. |
| `tools/issue_triage.py render --check`; `tools/meu_status.py render --check` | 0 each | Known issues up to date; SSOT rendered regions match, 180 MEUs/12 phases. |
| `tools/validate_closeout_artifacts.py --handoff .agent/context/handoffs/2026-11-28-runtime-and-app-menu-MEU-176-handoff.md --plan P/implementation-plan.md` (also MEU-179) | 0 each | Required sections/ACs/evidence present; plan bound; no [B] rows. |

**Round 2 verdict: approved, 0 findings.** The three formerly incomplete E2E criteria now have the required Red and Green evidence. This review authorizes no commit, push, release, permanent gate entry or host installation.

