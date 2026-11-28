---
date: "2026-11-28"
review_mode: "execution"
target_plan: "docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/implementation-plan.md"
verdict: "approved"
findings_count: 0
template_version: "2.2"
requested_verbosity: "standard"
agent: "codex-independent-reviewer"
loop_id: "eea-execution-2026-11-26-entry-emphasis-and-advanced"
round: 1
---

# Critical Review: entry-emphasis-and-advanced

> **Review Mode**: execution
> **Verdict**: approved

## Scope

**Intent anchor:** After this session, the place where a user pastes a URL on the Download and Transcript pages and the How it works card sit on their own surface with an edge, in a colour Mat picked from a measured proposal; the Downloader's Advanced control looks like a button that opens, its open panel sits on that same surface, and the browser profile field has a label, a hint and the close-the-browser note.

**Intent achieved: yes.** Independent Codex review of Claude Code/Anthropic's Session 105, MEU-171 and MEU-172. Reviewed the Files Modified delta from baseline/HEAD `0bbb6cf8bff82f1602f2392a72de777d33ce559d`, the two implementation handoffs, the plan/task, the two 11 homes and 06 cells, relevant dependencies, assertions and retained receipts. Applied the execution workflow's behavioral IR/DR checks. Approved decisions and declared exclusions stand; process-paperwork quality is outside this review.

**tested_state:** `0bbb6cf8bff82f1602f2392a72de777d33ce559d+bd06da724a7c113d945c43acb018babc1c4e23adcc73102fc8de2e84822ca22c`.

Independently obtained with the plan's `identity.py --state-only`, using the existing venv and with ELECTRON_RUN_AS_NODE unset. It exactly matches the gate and H1-6b: there is no identity difference to attribute to global-ignore access. Neither prohibited settings nor the global-ignore file was opened. The v2 verdict schema has no top-level `tested_state` property, so the JSON summary/checklist carry this value without adding a schema-invalid property.

Repository files were not edited. This report is the scratch deliverable for the coordinator to copy to the canonical review path. No product suite, build, Electron process, remote command or network request was started by this reviewer.

## Findings

| # | Severity | Blocking | Kind | Finding | File:Line | Recommendation | Status |
|---|---|---|---|---|---|---|---|

## Q1 — Goal

**Accepted: all parts of the registered goal are delivered and evidenced.**

| Goal part | Criteria and current implementation | Evidence accepted |
|---|---|---|
| Candidate A surface and edge | AC-171.1–5; `styles.css:12`, `:91`, `:157` | Unit Red/Green; independent palette check and contrast probe below. |
| Download and Transcript entry rows | AC-171.5, .7, .8; `DownloaderPage.tsx:597`, `TranscriptPage.tsx:497` | Real Electron computed-background, edge and child-containment assertions in both themes; run `r20261128T150546Z-7b3af4e`. |
| How it works on all six pages | AC-171.5, .9; `HelpCard.tsx:177` | Six separately named E2E tests, each checking both themes, passed. Shared component gives each card its edge as well as its surface. |
| Advanced is a button that opens; panel shares surface | AC-172.1, .2, .7, .8; `DownloaderPage.tsx:687`, `:696` | Unit variant/chevron/containment assertions and real Electron painted-background/open-state assertions passed. |
| Profile label, hint and Browser note | AC-172.3, .4, .9; `DownloaderPage.tsx:765`, `:799`, `:826` | Label association, description, exact strings, order and positive/negative mode checks passed. |
| Scripted proof and retained behavior | AC-171.6, .10, .11; AC-172.6, .10, .11 | 1816/1816 full UI tests, 207/207 targeted tests, 277/277 remote E2E, 13/13 screenshot-generator tests, current pins and canon checks. |

I did not substitute a manual look at the app for the tests or treat H2's pending closeout work as missing product behavior.

## Q2 — Tokens and frame

**Accepted: EMPHASIS_TOKENS, EMPHASIS_FRAME and PALETTE_VALUES.** Both theme blocks declare each new token exactly once as a six-digit hex. Candidate A is dark `#323d4a` / `#5e93a3` and light `#e8edf2` / `#427c90`, agreeing with `palette-choice.txt`, `palette.json` and D-1500.

The single `.emphasis-frame` rule at `styles.css:157` follows `.outline-btn:hover`, outside the closed base layer, and contains exactly the contracted border, radius, background and `0.75rem` padding. Renderer source search found the four chosen hex literals only at those token declarations; the tokens' only other renderer use is the frame rule. Proposal/palette/canon records intentionally repeat palette values; they are not additional painted component colors. The existing rgba scrim is unchanged and remains the accepted D-1513 exception.

## Q3 — Placement and contents

**Accepted: EMPHASIS_WHERE and STATUS_TEXT_GROUND.** There are four source elements carrying the frame: the shared help section, the two entry rows and the Advanced wrapper. They are siblings or on separate routes, never nested. Six runtime help cards come from the one shared source placement.

The Download frame contains its URL label/input and Add button; Quality, audio options, SABR warning chip and submission status/error remain outside. Transcript's frame contains Channel URL and Add; its hint and status/error slot remain outside. HelpCard renders its own plain-text help/quick-start content without status-colored classes or StatusChip. The Advanced wrapper contains no class starting with the prohibited status-text prefixes; its existing muted cookie-test result is allowed by the contract.

The form-width/URL-alignment tests (AC-52.6 and AC-53 titles) and AC-159.2–5 all passed unchanged in the bound remote run. I did not interpret the new padding as a regression in those preserved layout contracts.

## Q4 — Contrast

**Accepted: EMPHASIS_FLOORS (the plan table's AC-171.2 and AC-171.3).** An independent Python probe read the current stylesheet and recomputed every pair using sRGB source-over, half-up channel rounding and the 0.04045 luminance threshold. It also confirmed that the new test's `over`, `luminance` and `ratio` function texts are byte-identical to AC-126's existing model.

| Pair | Dark | Light | Required floor |
|---|---|---|---|
| fg / emphasis | 10.357726 | 12.418386 | 4.5 |
| fg-muted / emphasis | 8.320137 | 6.432714 | 4.5 |
| accent / emphasis | 7.976716 | 6.168856 | 4.5 |
| accent / 12% accent tint over emphasis | 5.902060 | 5.190453 | 4.5 |
| accent / 20% accent tint over emphasis | 4.881775 | 4.572481 | 4.5 |
| edge / page | 4.189590 | 4.304485 | 3.0 |
| emphasis / page | 1.289775 | 1.090774 | 1.05 |

Calibration passed: `#767676` on white is between 4.54 and 4.55; `#777777` is below 4.5. No rounded-up borderline result is being accepted. The already registered light error-text issue is outside these framed text pairs.

## Q5 — Advanced and profile field

**Accepted: ADVANCED_TRIGGER, ADVANCED_SURFACE, PROFILE_LABEL, PROFILE_HINT, BROWSER_NOTE and IDS_APPENDED.** Only the Downloader Disclosure call gains secondary/chevron. Disclosure.tsx and Button.tsx remain byte-identical to baseline; AC-65.6 passes in the retained unit suite.

The unchanged Disclosure uses the same controlled `open` value for `aria-expanded`, panel `hidden` and chevron `data-state` (`Disclosure.tsx:31`, `:39`, `:44`). The wrapper is the panel's only child and holds the eight preserved controls in order. Unit and host tests cover actual open/closed behavior.

The visible enclosing Profile label names the existing input; its value, change handler, blur persistence and `cookie_browser_profile` setting are unchanged. The separate hint supplies `aria-describedby` without becoming part of the accessible name. Label/hint/note are visible in Browser mode and hidden in None and File. The note follows cookie-file and precedes Test Cookies. The wording promises no default-profile selection: yt-dlp chooses when empty.

The registry retains its exact baseline byte prefix and appends the comment and five constants. The existing Downloader IDs are retained; its four new IDs and Transcript's one ID join their page lists. AC-51.6 and AC-81.13 remain intact.

## Q6 — Evidence path and D-1516

**Accepted on its merits.** First Green run `r20261128T142224Z-53eb5b6` failed AC-171.7 alone, with expected light edge `rgb(66, 124, 144)` and received dark edge `rgb(94, 147, 163)`; 276/277 passed. B-7 preserved that failure.

The cause is supported by `theme.ts:134`–`:153`: retryable FETCH_FAILED can mark the route settled while retaining retries, and a later success calls `applyDocumentTheme` unconditionally unless cancelled/finished. A fresh scratch home has no localStorage theme mirror (`boot-theme.ts:5`), so waiting for inline `colorScheme` waits for boot application in these tests. This is consistent with the recorded switch during successive computed-color reads, rather than an incorrect candidate or border rule.

`git diff 53eb5b6 7b3af4e -- ui` shows only the two new E2E files, with an inserted bootThemeApplied helper and the wait before each setDark toggle. There are no deleted lines, changed expectations or changed product files. The new wait does not swallow a failed assertion; boot failure now causes a test failure instead of qualifying as evidence. The current files also pass the re-recorded Red hash check.

D-1516 was the coordinator's autonomous ruling A under Mat's hand-over, not a ruling Mat personally made. The subsequent run `r20261128T150546Z-7b3af4e` passed all 277 tests; the independent remote-check found all six required AC groups and six separate AC-171.9 page results. Snapshot verification still binds it to the current files.

**The real-user race is possible, pre-existing and already registered.** Settings saves call `applyDocumentTheme` (`useSettingsPage.ts:67`); an older in-flight boot answer can subsequently overwrite that choice. AppShell's route gate does not prevent this once FETCH_FAILED marks settled. Session 105 changes none of that code. `BOOT-THEME-LATE-ANSWER-OVERRIDES` is already a candidate at `known-issues.yaml:6828`; I do not reclassify it as a defect introduced by this delta or duplicate it as a new finding.

## Q7 — Gate, pins, images and canon

**Accepted.** Gate run 2 (`eea-gate-h1.txt`) records all 32 declared steps at exit 0: 23 static, one targeted, six full and two identity checks. The independent probe checked every step against session-gate.ps1 and its saved `.exit` file. UI types/lint, all full UI tests and build passed. The remote step names run `r20261128T150546Z-7b3af4e`; its commit equals the saved snapshot, and independent snapshot verification says `bound`.

Run 1's two capture-tool-flow failures remain recorded, and its downstream steps were not_run. D-1517's rerun used unchanged inputs after load fell; the isolated file passed 45/45 and run 2's full suite passed 1816/1816. No test was excused, deselected or given a longer timeout. Python/MCP/OpenAPI and local Electron are declared non-applicable stages for this scope, with the remote Electron evidence explicitly bound; they are not claimed as executed passes.

Independent pin comparison passed all 20 pinned/read-only files. The Downloader behavior test loses no baseline bytes after removing its one appended block. The registry is exactly its baseline bytes plus the prescribed suffix.

The help:shots receipt records isolation and `privacy: clean` for every image, 13 passed tests, and `wrote 14 images and manifest.json for 7 shots`. Current names and all seven stepsHash values match baseline. All image dimensions and byte sizes match the retake output; the largest is 26,094 bytes, below 153,600. Downloader/Transcript's four images differ from baseline. Eight unchanged images are valid deterministic retakes, not evidence that the script was skipped. Privacy evidence comes from the synthetic stage, clipped-text guards and generator output; no real inbox or app data was inspected.

The actual 11/06 diff matches the delivered behavior. The entry home's existing table is unchanged; Advanced's table changes only its two approved Profile phrases. The two Delivered notes and two 06 cells are present. The canon check verifies the exact edits against before-copies. All three source issues are resolved with matching run evidence; HELPCARD-TEXT-MUTED-NO-TOKEN and LIGHT-ERROR-TEXT-BELOW-AA are registered at `known-issues.yaml:6812` and `:6820`. Both MEUs remain ready_for_review as appropriate at this boundary.

## Q8 — Safety and fidelity

**Accepted within the scoped delta and retained evidence.** No changed product code introduces a request, publishing/uploading action, tag, version change or new external-input contract. The new Advanced tests only change cookie mode in scratch settings and do not invoke Test Cookies or SABR. The entry tests navigate and inspect styles. The help-image stage intercepts fetch and uses synthetic demo URLs/data; these displayed URLs are not submitted. New tests use the unchanged scratch-app launch path and localhost backend. I found no external destination introduced by this delta; this is source/receipt verification, not a claim of packet capture for the entire pre-existing suite.

Line endings pass the baseline-aware check, including unchanged-line endings in both mixed files. The scope check passes and reveals no unapproved changed product path. HEAD remains baseline on main. The transport helper created the documented ref-free snapshot commit objects; its before/after guards preserve HEAD, refs and index. These are not branch commits. No stash, revert, tag, push or release operation appears in this session's reviewed delta/evidence.

No private identifier or real user filename was introduced in the inspected product changes or generated help content; the saved full gate's home-path check passes, and the generator records clean privacy checks. Synthetic fixture paths in tests remain fixtures. I did not open prohibited files or claim an exhaustive scan of unrelated files or all historical receipts. Handoff counts, current content, remote snapshot and independently measured identity agree.

## Checklist Results

All commands below ran from P:/av-kit under `rtk proxy`, with preserved child exit codes and all-stream scratch receipts. Python used PYTHONDONTWRITEBYTECODE=1 and TMP/TEMP under this review's exec-review/tmp. `PLAN` below means `docs/execution/plans/2026-11-26-entry-emphasis-and-advanced`; `R` means `C:/Temp/av-kit/2026-11-26-entry-emphasis-and-advanced`.

| Check | Result | Command / observed procedure | Exit | Decisive evidence |
|---|---|---|---|---|
| Fresh input identity | pass | `.venv/Scripts/python.exe PLAN/identity.py --state-only` | 0 | Exact gate/H1-6b state quoted above. |
| Preserved pins and Reds | pass | `.venv/Scripts/python.exe PLAN/row-check.py pins-unchanged`; separate `red-unchanged` call | 0 each | 20 pins unchanged; all five recorded test/registry files unchanged at their latest Red row. |
| Appended-only contract | pass | `.venv/Scripts/python.exe PLAN/row-check.py appended-only` | 0 | Baseline behavior-test bytes preserved; registry prefix plus five constants. |
| Palette and image contracts | pass | Separate `row-check.py palette` and `help-images` calls through the same interpreter | 0 each | Candidate A; every contrast floor; seven stepsHash values; image sizes and required changed bytes pass. |
| Canon, issues and scope | pass | Separate `row-check.py canon`, `register`, `scope` calls | 0 each | Each reports 0 problems. |
| Line endings | pass | `.venv/Scripts/python.exe PLAN/eol-check.py` | 0 | 48 scope paths, 0 problems. |
| Host report binding | pass | `.venv/Scripts/python.exe PLAN/remote-check.py green --run-receipt R/eea-row7-run.txt --snapshot R/eea-row7-snapshot.json` | 0 | 277/277; AC-171.9 six pages; preserved AC-159/52/53 titles pass. |
| Current snapshot | pass | `.venv/Scripts/python.exe PLAN/snapshot-commit.py --verify R/eea-row7-snapshot.json` | 0 | snapshot-commit verify: bound. |
| Independent targeted probes | pass | `.venv/Scripts/python.exe R/exec-review/probe.py` | 0 | Contrast/calibration, identical AC-126 math, 32/32 gate exit files, two-file-only timing insertion, 14 image dimensions/sizes. |
| IR-1, IR-4, IR-7; DR claim/freshness | pass | Codex read the scoped diff, both handoffs, ACs, raw Red/Green/gate receipts and remote report; compared against current code | null | Every AC has appropriate static/unit or real Electron evidence; no required behavior deferred. |
| IR-2, IR-3, IR-6 | n/a | No new stub, API error mapping or external write boundary | null | Existing profile persistence is unchanged. |

### IR-5 — Assertion strength

| Tests audited | Rating | Basis |
|---|---|---|
| entry-emphasis unit: two helper guards and AC-171.1–5 | Strong, each | Exact declaration counts/class strings, token-use scans, calibrated unrounded contrast and membership assertions; appropriate source-level contracts. |
| Downloader appended AC-172.1–6 | Strong, each | Rendered real components, exact variant/chevron/order/text/label association; Browser positive and None/File negative paths; preserved-ID comparison. |
| Entry E2E: AC-171.7, .8 and six AC-171.9 page tests | Strong, each | Real Electron computed colors against token probes in both themes; exact section counts and entry containment. |
| Advanced E2E: AC-172.7–9 | Strong, each | Painted trigger/panel and state transitions; accessible Profile lookup and mode visibility. Exact strings/description/order also verified by unit tests. |

The existing tests outside the inserted block were checked for byte preservation and passing evidence; they were not rewritten or regraded wholesale.

```json
{"schema_version":"evidence.v1","check_id":"eea-review-state","command":".venv/Scripts/python.exe docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/identity.py --state-only","cwd":"P:/av-kit","scope":"current D6 input identity","phase":"static","exit_code":0,"result":"pass","tested_state":"0bbb6cf8bff82f1602f2392a72de777d33ce559d+bd06da724a7c113d945c43acb018babc1c4e23adcc73102fc8de2e84822ca22c","output":"Exactly equals gate before, gate after and H1-6b; ELECTRON_RUN_AS_NODE unset."}
```

```json
{"schema_version":"evidence.v1","check_id":"eea-review-probes","command":".venv/Scripts/python.exe C:/Temp/av-kit/2026-11-26-entry-emphasis-and-advanced/exec-review/probe.py","cwd":"P:/av-kit","scope":"contrast, AC-126 math, retained gate exit files, snapshot delta and help-image dimensions","phase":"targeted","exit_code":0,"result":"pass","tested_state":"0bbb6cf8bff82f1602f2392a72de777d33ce559d+bd06da724a7c113d945c43acb018babc1c4e23adcc73102fc8de2e84822ca22c","output":"Lowest text ratio 4.572481; edge 4.189590 dark / 4.304485 light. AC-126 over/luminance/ratio byte-identical function text. gate: 32/32 recorded steps exit 0; all 32 step receipts and .exit files present. between runs: exactly two E2E specs; insertion only; no expectation or product change. 14 image dimensions match manifest. probe: all checks passed."}
```

Full-suite evidence is the implementor's preserved fresh run, independently audited here; these reviewer probes do not pretend to be another full run. An initial reviewer uv invocation was refused by the sandbox's cache permissions; direct use of the same existing venv produced the matching identity without an install, sync or repository change. Read-command setup errors were corrected and did not contribute passing evidence.

## Verdict

**approved** — the delivered work achieves the registered goal, with no evidence-backed defect in the scoped delta. No correction is required for this round. The coordinator may record this independent verdict and continue the authorized H2 work. Commit/push/release authorization is not supplied by this review.

Residual observations are already in the issue register: the pre-existing boot-theme race and the two D-1508 side findings. No new finding duplicates them.

🕐 Completed: 2026-11-28 11:05 (EST)
