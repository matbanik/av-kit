---
date: "2026-11-26"
review_mode: "plan"
target_plan: "docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/implementation-plan.md"
verdict: "approved"
findings_count: 0
template_version: "2.2"
requested_verbosity: "standard"
agent: "codex-independent-reviewer"
loop_id: "eea-plan-2026-11-26-entry-emphasis-and-advanced"
round: 2
---

# Critical Review: 2026-11-26-entry-emphasis-and-advanced

> **Review Mode:** `plan`
> **Verdict:** `approved`

**Current assessment:** round 2 is approved, F1 is fixed, and there are no new findings. The original round-1 narrative, Q1–Q8, checklist, evidence and verdict below are retained as history; only F1's status is updated. The current assessment is in `## Recheck (round 2)`. `findings_count: 0` counts current unresolved findings.

## Scope

Read-only independent review of Session 105, MEU-171 and MEU-172: the complete working-tree `implementation-plan.md`, `task.md`, local proposal, grouping Session 105 and decision rows, the three issue records, relevant product source, installed yt-dlp source, tests and build-plan homes. Author: Claude Code, Anthropic. Reviewer: Codex, class `avkit_independent_reviewer`, a different vendor and not the author. Checklist: PR-1 through PR-9. Branch `main`; observed HEAD `c0acc89e8b0eda65dd9dcaa2c008e03af35e33b4`.

**Intent anchor:** After this session, the place where a user pastes a URL on the Download and Transcript pages and the How it works card sit on their own surface with an edge, in a colour Mat picked from a measured proposal; the Downloader's Advanced control looks like a button that opens, its open panel sits on that same surface, and the browser profile field has a label, a hint and the close-the-browser note.

**Intent achieved:** partial at plan level. The visual changes have a credible implementation and verification path. The prescribed hint supplies incorrect profile-selection guidance. This review neither authorizes execution nor rules on D-1413 or the open colour choice D-1500. All writes from this review are under `C:/Temp/av-kit`; no network, SSH, Electron, build or product test suite was run. No secret or browser data was opened. Plan-local scripts are future deliverables, assessed by their described behavior.

## Findings

| # | Severity | Blocking | Kind | Finding | File:Line | Recommendation | Status |
|---|----------|----------|------|---------|-----------|----------------|--------|
| F1 | High | yes | behavior | `PROFILE_HINT`, AC-172.3 and AC-172.11, would promise the last-used browser profile for every browser and enforce that promise in tests and canon. Safari is offered, but its extractor tries two fixed cookie-file locations and never selects a last-used profile. Firefox and Chromium choose the cookie database with the newest filesystem modification time, which is a heuristic, not browser-use history. A user with multiple profiles can leave the field empty expecting the account just used and test a different account's cookies. D-1505's source conflict is therefore resolved to another inaccurate universal statement. Violates AC-172. | `docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/implementation-plan.md:143`, `:459`, `:468`; `docs/proposals/2026-11-26-entry-emphasis-and-advanced-mockup.html:429`; `ui/src/renderer/src/features/downloader/cookie-bar.ts:6`; `.venv/Lib/site-packages/yt_dlp/cookies.py:136`, `:304`, `:568`, `:1125` | Before Red, replace the shared hint with truthful automatic-selection wording, for example “Leave empty to let yt-dlp choose.” Explain the database-recency heuristic and Safari exception in D-1505; propagate the correction to the proposal, AC-172.3/11 and row 8's two canon cells. Browser-specific hints are also valid, but are not necessary. Keep the label, description and visibility contracts. | fixed |

## Q1 — Goal and the light-theme emphasis

Accepted: tokens/rule and the three entry/card locations are covered by AC-171.1–5 and rows 1/4; the six-page, two-theme running-app checks are AC-171.7–9 and rows 3/7; the chosen palette is bound by row 0 and `PALETTE_VALUES`; the Advanced trigger, surface and accessible field are AC-172.1–9 and rows 2/5/7. Images and kept layout checks have explicit rows. F1 is the exception to an otherwise complete goal mapping.

Candidate A's light surface/page ratio is **1.090774:1**; its edge/page ratio is **4.304485:1**. These support a subtle different background and a strong outline, not a claim that the background alone reliably grabs attention. The proposal says plainly that “In light, the edge carries the emphasis” (`mockup.html:138`), and D-1501 acknowledges that 1.05 is a judgement rather than a standard (`implementation-plan.md:404`). I accept that disclosed tradeoff for Mat to judge from the local proposal. I do not demand a new perceptual threshold or substitute my palette preference.

## Q2 — Palette, proposal and runtime agreement

Independent WCAG relative-luminance calculations reproduce the text, tint and edge values below. The minor exception is B dark's Step: **1.244802 rounds to 1.24**, not the printed 1.25 (`implementation-plan.md:155`). This does not change a candidate's eligibility.

| Candidate/theme | fg | fg-muted | accent | accent/12 tint | accent/20 tint | edge/page | surface/page |
|---|---:|---:|---:|---:|---:|---:|---:|
| A dark | 10.357726 | 8.320137 | 7.976716 | 5.902060 | 4.881775 | 4.189590 | 1.289775 |
| A light | 12.418386 | 6.432714 | 6.168856 | 5.190453 | 4.572481 | 4.304485 | 1.090774 |
| B dark | 10.731938 | 8.620734 | 8.264906 | 6.143933 | 5.031550 | 4.517970 | 1.244802 |
| B light | 12.361315 | 6.403151 | 6.140506 | 5.164233 | 4.581424 | 4.406513 | 1.095810 |
| C dark | 10.744423 | 8.630763 | 8.274520 | 6.177581 | 5.021135 | 3.686456 | 1.243355 |
| C light | 12.347679 | 6.396088 | 6.133733 | 5.142211 | 4.559831 | 4.521953 | 1.097020 |

The chosen page colours are correct: `AppShell.tsx:284` paints `bg-bg`, the intervening main and page wrappers are transparent, and `styles.css:134–139` also paints the document with `--color-bg`. Do not use a transparent page wrapper's raw computed background as the comparison colour; use the painted shell/document backdrop. The planned same-browser probe normalizes colour serialization; toggling the root `dark` class matches the actual theme selector.

Accepted: all three candidates' normal previews show the four places in both themes; all four filter kinds are present for each candidate; palette variables agree with the plan; there are no external resource attributes, CSS imports or scripts. The matrices are present with `linearRGB`. Luminance/edge floors independently establish a cue beyond hue; the simulation is illustrative, not proof of any individual's perception. Runtime token/background comparisons plus the single unlayered class and exclusive token-use scan make a silently unused or overridden surface detectable.

Two nonblocking presentation qualifications: the filtered tiles show Download, Help and Advanced but omit the Transcript row, which is shown in the normal previews (`mockup.html:181–220`); and B is a muted blue-grey, not literally hue-free as the brief says (`implementation-plan.md:166`, `:549`). Neither requires new product scope. A/B/C can switch through four CSS values plus the choice record without changing tests; S10 also retakes images and reruns Electron. “Keep things as they are” is real and correctly stops for an amendment under S11.

## Q3 — Frame placement, status text and dimensions

Accepted: the framed Download row is exactly the URL label/input and Add button (`DownloaderPage.tsx:582–607`); the Transcript row holds its input and Add button, with hint/status/error following outside (`TranscriptPage.tsx:496–543`). `HelpCard.tsx:172` currently has the same border width, radius and padding as the proposed frame. The new selector applies to the matching element only; it does not override a child's input/button background. Nested frames are expressly prohibited and tested.

The Session 104 conflict is **not real in its current plan**: `COOKIE_TEST_SHOWN` uses `text-sm text-fg-muted`, explicitly adds no colour, and leaves API errors in the external error banner (that plan `implementation-plan.md:155–169`). `sabr-status` is also muted. A semantic `role="status"` is not a forbidden status-colour class under `STATUS_TEXT_GROUND`. The statement that all status lines stay outside is overbroad prose; the explicit class-based contract governs and is satisfiable. No coloured status text must be moved inside.

The added 26 px affects the controls pane, which already yields height to a queue with a 20rem minimum. Kept AC-52.6 checks queue height/order/overflow; the combined AC-53.1/.2/.5 test checks form width, URL/Add alignment and queue geometry; AC-53.2/.3/.4 checks configured Advanced behavior. AC-159 checks the bottom gap at two widths. No known failure follows from the additional padding. S9 is a reasonable diagnostic direction, but any padding change must remain consistent with the shared frame's exact declaration and HelpCard geometry; it is not advance authority to weaken a pin.

## Q4 — Advanced control and gap

Accepted: `Disclosure.tsx:15–19,24,29–44` already supports `variant`, `chevron`, the requested trigger ID, panel ID and state-bearing chevron wrapper. `Button.tsx:16` supplies a secondary fill. AC-65.6 checks an instance with omitted props, so changing only this call site preserves the default.

The 16 px pin measures the disclosure's bottom to the queue, not the spacing inside the disclosure (`downloader-advanced-gap.test.ts:237–317`). Changing internal `pt-2` to `mt-2` plus frame padding therefore does not itself violate that gap. The eight original IDs stay in relative order even with added wrappers/elements: the measurement explicitly filters to those IDs. AC-172.7's class, nontransparent computed fill and two-state chevron checks would reject today's trigger in both themes. No control change is needed in the shared primitive.

## Q5 — Profile behavior, label and note

**Not accepted: F1.** With no profile, Firefox searches its permitted roots for `cookies.sqlite` and selects `_newest`; Chromium-family browsers search for `Cookies` and do the same. `_newest` compares `os.lstat(path).st_mtime`, not profile-use history. Opera has no named-profile support in this extractor. Safari's no-profile branch tries a fixed standard location and then a fixed fallback (`cookies.py:568–584`); its explicit profile argument is a cookie-file path. Thus the proposed sentence is not universally true, and even Firefox's heuristic should not be stated as a guarantee. A pure fake-stat probe exercised the installed `_newest` function without touching any browser files: with profile A stipulated as last used but database mtimes A=1/B=2, it selects B.

Accepted: the visible wrapping label supplies the accessible name `Profile`; the sibling hint referenced by `aria-describedby` supplies its description without entering its name. A hidden outer wrapper plus the retained input `hidden` attribute covers None/File; the note has its own Browser-mode condition. Its before-Test-Cookies placement is correct. The close-browser advice is reasonable preparation for cookie-file copies/locks (`cookies.py:1112–1117`); it is not a claim that every supported platform always locks the file, nor that closing solves all extraction failures.

D-1505 names M-5/M-6 and the prior wording conflict. The proposed 06 edit is limited to the two specified field-table cells. Its substantive replacement wording must be corrected with F1; no additional scope is needed.

## Q6 — Help retake, privacy and kept tests

Accepted at plan level. `help:shots` invokes the existing serial Playwright generator. Each launch uses scratch app data and home paths and verifies them; `stage.ts` supplies neutral demo paths and settings, replaces fetch with a rejecting seam, and never loads real cookies/profiles. The generator masks machine-path elements, checks visible text/control values against private paths, enforces image dimensions/size and writes all images/manifest only after every stage succeeds (`help-shots.shots.ts:393–527`). A real directory, user name or cookie/profile value is not intentionally sourced into these images. Existing privacy tests exercise the guards; future execution must still pass them.

The seven shot names mean fourteen light/dark files. Session 103 explicitly changes the hash input to the default reading, preserving today's resolved steps and hash; this session takes its baseline after that work. AC-171.10 remains coherent. The four Download/Transcript image-delta checks test this session's changed entry sections, while all seven are regenerated. No retake was performed during review.

Independent searches of `ui/tests/` found the listed registry-prefix pins, queue-scroll class pin, default Disclosure check, help/hash/privacy checks and relevant page composition checks. I found no additional exact class/ID-list snapshot that this change necessarily breaks. Other source readers (for example transcript/capture/convert tests) retain their required strings, and the final full Vitest run covers them. The marked-block byte comparison is sound against the **execution-time baseline**, so it preserves Session 104's edits rather than comparing with today's pre-104 file.

## Q7 — mini-air Red/Green and snapshot identity

Accepted as a planned protocol, not observed execution. All product files stay untouched through rows 1–3. The specified first failing assertions can detect absent tokens/classes/IDs without waiting for a missing new locator. `remote-check.py red` must check actual failed attempts for assertion diagnostics and reject launch errors/timeouts; a first assertion alone is not a substitute for that report inspection. The plan requires both.

The snapshot includes all relevant uncommitted product/test/config files and labels the others `carried`. If earlier sessions are committed, their carried deltas disappear. If uncommitted but complete, their changes correctly travel with this session's build. The approved grouping's serial order and row baselines prevent knowingly taking a predecessor mid-execution; S4 detects later changes. The host is expected to build that combined tree, and a failure there is not silently excluded. Snapshot verification and the host commit/run ID bind the Green to its source.

Read colours and their comparison probes in the same browser after settling the theme; use the actual painted page backdrop as described in Q2. No fixed `rgb()` formatting is needed. Tool source agrees with 22/23 wait, 27/30 stop/collection and 40 new-failure meanings. Red requires exactly the intended new failures; Green requires exit 0, no new failures and passed kept tests. No wait/tool-stop code is specified as success.

One nonblocking checker clarification: kept titles contain combined IDs (`AC-53.1/.2/.5` and `AC-53.2/.3/.4`, `download-queue.test.ts:1413,1461`). Match those actual titles/criteria rather than demanding nonexistent separate title prefixes for AC-53.3 and AC-53.4. The full suite already runs them; this is a selector spelling issue, not evidence of a materially missing test run.

## Q8 — Order, authority, scope and side findings

Accepted: every Red precedes product Green; row 0 resolves the colour only after Mat's execution authorization, and row 4 reads that selection. S10 repeats colour tests, help capture and remote Green when Mat later changes candidate. S11 handles do-nothing as a scope amendment. H1-2 includes type/lint, targeted and full Vitest, UI build, unchanged pins and snapshot-bound host evidence. Skipping Python/API/MCP product suites is justified for this session's renderer-only product delta, not a waiver of predecessors' checks.

Ownership overlaps with Session 104's Downloader/test/ID files, Session 103's help hash reader, Session 106's Settings/help work, 06 and the shared registers are recognized and serialized. I found no additional product collision. S13 appropriately refuses a canon text replacement after an earlier cell edit rather than widening the edit. D-1501–1509's delegated decisions fall within the supplied hand-over; no new M-1/M-2/M-4/M-7/M-9/M-10/M-11/M-12/M-13/M-14 action is autonomously authorized.

Both side facts are supported: `HelpCard.tsx:187,217,221` uses `text-muted` while the theme has no `--color-muted` or custom `.text-muted` rule; light error/page contrast is **4.471851:1**. The help text inherits foreground contrast, which still exceeds 4.5 on every proposed surface. Error text remains outside the frame, and Session 104's result uses muted text. Neither side finding is made into a new failing text pair by this plan, so registering rather than fixing them is appropriate.

## Checklist Results

| Check | Result | Observed basis |
|---|---|---|
| PR-1 Plan/task alignment | pass | Same two MEUs, eight work/verification stages plus baseline, all Reds before Greens, same human gate and colour amendment route. |
| PR-2 Not started | pass | Only the two plan files exist in the target folder; implementation rows are unchecked; tracked product diff is empty. |
| PR-3 Task contract | pass | Work rows identify owner, deliverable, validation, dependencies and pending state. |
| PR-4 Validation realism | partial | Described checks are generally implementable; exact-text tests would certify F1's incorrect guidance. Combined-title selector clarification is nonblocking. |
| PR-5 Source-backed planning | partial | D-1501–1509 carry sources and appropriate M items; D-1505 overstates what its source establishes (F1). |
| PR-6 Handoff/corrections readiness | pass | Both MEU handoffs and rolling review paths are explicit; round-2 census does not apply in round 1. |
| PR-7 Scope discipline | pass | Exclusions and side-finding registration match the supplied grouping and explicit limits. |
| PR-8 Control reachability | pass | Source/CSS checks connect to named real elements; E2E checks observe the running app; error/wait exits cannot count as Green. No demonstrated false-pass control. |
| PR-9 Single-statement contracts | pass | Named contracts govern values/floors/placement; the 1.25 rounding and combined-ID shorthand have unambiguous corrections and no competing material rule. |

These are manual observations by `codex-independent-reviewer` from the file reads and probe below. No implementation pass is claimed.

## Evidence

The independent probe read only the target files and installed source, computed the palette, parsed proposal resources, used fake stat data for the pure selector, checked referenced tools and observed branch/HEAD and tracked dirty paths. All named existing `tools/*.py`/`*.ps1` entry points exist; new plan-local scripts are explicitly scheduled. No test suite was invoked. `review/tested-files.json` records the reviewed target/product file hashes; it is a bounded review observation, not a full execution gate identity.

```json
{"schema_version":"evidence.v1","check_id":"eea-plan-independent-probe","command":"rtk proxy python C:/Temp/av-kit/2026-11-26-entry-emphasis-and-advanced/review/probe.py","cwd":"P:/av-kit","scope":"Session 105 plan, proposal, current CSS, installed pure profile selector and referenced-tool existence","phase":"plan-review","exit_code":0,"result":"pass","tested_state":"main c0acc89e8b0eda65dd9dcaa2c008e03af35e33b4; working-tree plan/proposal; bounded file hashes in review/tested-files.json","output":"A light: fg 12.418386, fg-muted 6.432714, accent 6.168856, 12% tint 5.190453, 20% tint 4.572481, edge/page 4.304485, surface/page 1.090774. B dark surface/page 1.244802. Proposal external-resource attrs []; script count 0; CSS network imports []. Fake-stat selector chose profile-B with A=1/B=2 despite externally stipulated last-used A. Existing tool references all present. Tracked dirty product paths [].","fresh":true}
```

Relevant source reads/searches are preserved under `C:/Temp/av-kit/eea-*.txt`; the decisive facts and file:line references are embedded above. Some exploratory path guesses returned rg errors and were replaced by exact-path reads/searches; those errors were not treated as absence evidence.

## Verdict

`changes_required` — F1 is an incorrect user-facing behavior contract in the feature being added, not a formatting request. Correct the universal last-used promise before implementation. The visual approach, disclosed light-theme tradeoff, row placement, shared Advanced surface, accessible label structure, scripted image retake and remote verification design otherwise serve the registered intent. This report is saved for the coordinator at `C:/Temp/av-kit/2026-11-26-entry-emphasis-and-advanced/review/report.md`; the coordinator owns copying it to the canonical review path.

## Residual Risk

The plan-local checkers and new tests do not yet exist, so their implementation must still meet the specified negative cases. Runtime geometry, computed colours, image capture and mini-air results remain execution evidence to obtain after Mat authorizes the plan. The review did not access any browser state and does not claim to know which profile Mat's machine would select.

## Recheck (round 2)

**Date:** 2026-11-26. **Reviewer:** `codex-independent-reviewer`, Codex, class `avkit_independent_reviewer`; independent of Claude Code/Anthropic, the plan's author. **Current verdict:** `approved`. **Intent achieved:** yes at plan level; implementation is still future work.

### Prior Pass Summary

| Finding | Prior Status | Recheck Result |
|---|---|---|
| F1 | open | fixed |

`PROFILE_HINT` now delegates automatic selection to yt-dlp without promising browser-use history. The correction reaches its contract, decision, review brief, proposal and canon instructions. AC-172.3 and AC-172.11 therefore no longer require the incorrect promise. The installed source read in this pass is **yt-dlp 2026.10.26**, the same version named in round 1.

### New Findings

| # | Severity | Blocking | Kind | Finding | File:Line | Recommendation | Status |
|---|----------|----------|------|---------|-----------|----------------|--------|

### R1 — F1 and the profile hint

Accepted: `Leave empty to let yt-dlp choose.` is identical at `implementation-plan.md:121,143,459` and all seven proposal sites (`mockup.html:155,165,238,248,321,331,429`). AC-172.3 binds the contract text at `implementation-plan.md:231`. `PROFILE_LABEL`, `aria-describedby` and Browser-only visibility remain bound at `:142–144,185,231–232`.

All nine browser options (`cookie-bar.ts:6–16`) route to the inspected extractors (`cookies.py:116–124`). Firefox uses `_newest(_firefox_cookie_dbs(...))` (`:136–146,228–231`), Chromium-family browsers use `_newest(_find_files(...))` (`:304–318,1129–1138`), and `_newest` compares `os.lstat(path).st_mtime` (`:1125–1126`). Safari's no-profile branch tries `<HOME>/Library/Cookies/Cookies.binarycookies`, then `<HOME>/Library/Containers/com.apple.Safari/Data/Library/Cookies/Cookies.binarycookies` (`:568–584`). The hint accurately leaves that selection to yt-dlp, including Opera's no-named-profile path; it does not promise successful extraction on every platform.

D-1505's source and reasoning (`implementation-plan.md:467–468`) now distinguish filesystem recency from browser history and include Safari. Option C remains the real unchanged state: no label, hint or note. The remaining last-used wording at `:468` is expressly rejected; `:33,467` quote and qualify a source comment, and the proposal's `:429` rejects the history/default interpretation. **Not accepted as a live promise:** any of those historical or rejected quotations. No live last-used hint remains in the three reviewed files. F1 is fixed.

### R2 — AC-172.11 and row 8

Accepted: replacing the one occurrence of `the browser's default profile` in `11-page-layout.md:230` produces “a hint that an empty field means the profile yt-dlp chooses.” This is coherent explanatory prose for the new UI hint. The old phrase occurs **exactly once in that file**, so the S13 exact-target precondition holds today.

`implementation-plan.md:239` and `task.md:56` agree on that replacement. Row 8 still adds the visible `Profile` label and “the hint's text” to 06's `Browser Profile` cell (`06-gui.md:473`), so it inherits `PROFILE_HINT` rather than retaining the old literal. The close-browser replacement is unchanged. **Not accepted as a defect:** the old wording still being in unexecuted canon, or D-1500 awaiting its row-0 record. S13 still requires rereading a predecessor-edited cell if its target later moves.

### R3 — Nonblocking corrections

Accepted: B dark's unfiltered step is **1.244801677**, displayed directly as **1.24** in the plan (`:155`) and proposal summary/detail (`:129,251`). The note at `implementation-plan.md:149` accurately explains `contrast.py`: it stores ratios rounded to three places (`contrast.py:147–148`) before printing two (`:181,185`), yielding 1.25. The `simnum` figures measure filtered colours separately and need no corresponding change.

B is described as a muted blue-grey at plan `:166,549` and proposal `:228`. The scope notes at proposal `:170,253,336` accurately limit the filtered tiles to Download, Help and open Advanced, while the normal previews show the Transcript row.

`implementation-plan.md:179,202,238,330` and `task.md:55` now use the real combined title prefixes. Literal `startswith` selection of `AC-53.1/.2/.5` and `AC-53.2/.3/.4` matches exactly the two titles at `download-queue.test.ts:1413,1461`; it neither requires nonexistent standalone AC-53.3/.4 titles nor broadens to the whole AC-53 family. This is a check of the **planned** selector, not a claim that future `remote-check.py` has run.

`STATUS_TEXT_GROUND` (`implementation-plan.md:138`) is satisfiable: its closed class list governs colour, while muted semantic status text is permitted in Advanced. D-1502's `chosen` (`:411`) concerns the two entry rows and Help, with their status/error lines outside; D-1503 applies the frame to Advanced. Thus it agrees with `EMPHASIS_WHERE` (`:136`) and Session 104's `COOKIE_TEST_SHOWN` plus explicit `text-sm text-fg-muted` rule (`Session 104 implementation-plan.md:155,169`). Proposal `:139` now says “Coloured error and status lines.” **Not accepted:** treating `role="status"` alone as a forbidden colour class, or treating the separate filtered measurements as an uncorrected unfiltered value.

### R4 — Regression check of the corrections

Accepted: the edit manifest's replacements are present in current files, the new hint and canon instructions agree, the title spellings match the real tests, and the UI test sweep found no existing assertion pinning either rejected full hint. The relevant canon readers (`layout-canon.test.ts`, `queue-canon.test.ts`, `gui-actions-audit.test.ts`) contain no old profile-hint/default-profile pin. The corrected status rule preserves the existing muted-result path. No correction introduces a demonstrated contract conflict or a check that would reject correct work.

**Not accepted as review scope:** Session 104's concurrent product/register edits, the other three plans, or new process-paperwork requirements. Only Session 104's `COOKIE_TEST_SHOWN` surface was consulted. D-1413 is treated as ruled by Mat; his go selects candidate A under `implementation-plan.md:115`, and row 0 records D-1500. No findings arise from those states.

### Current Checklist Results

| Check | Result | Observed evidence |
|---|---|---|
| R1 — F1 / PROFILE_HINT | pass | Ten identical bindings; nine browser options covered; installed source confirms mtime heuristic and Safari fixed paths; rejected wording is not a live promise. |
| R2 — AC-172.11 / S13 | pass | One old-phrase target in 11; in-memory replacement reads correctly; 06 inherits the new hint by reference. |
| R3 — Nonblocking corrections | pass | Direct/double rounding reproduced; both kept title prefixes each select one real title; palette, filter and muted-status wording consistent. |
| R4 — Correction regressions | pass | Current replacement manifest agrees; no old full-hint test pin; no demonstrated new delivery failure. |

Observer for source/contract interpretation: `codex-independent-reviewer`; procedure: read the cited current lines, trace automatic selection through installed source, compare all changed AC/task/proposal bindings and inspect the kept-title set. Manual interpretation has no process exit code. The executable probe below independently checks the literal bindings, selection helper, phrase count, title matches and measurements.

### Current Evidence and Tested State

Commands executed in this round: bounded numbered reads through `rtk proxy python .../review/read_ranges.py`; scoped `rtk proxy rg` reads; `rtk proxy git rev-parse HEAD` and `rtk proxy git branch --show-current` (both exit 0); and the probe below (exit 0). Shell outputs are under `C:/Temp/av-kit/2026-11-26-entry-emphasis-and-advanced/review`. One initial PowerShell bootstrap quoting attempt failed before executing its child body; it was corrected and was not treated as evidence of an absent file or a failed product check.

The supplied task-lint receipt was read, not rerun: `OK: 26 row(s); 10-column table (with builder_model); 24 row(s) fully checked ... dependencies resolve and are acyclic; 2 row(s) exempt (view_file): H1-5, H2-1`; recorded `exit 0`. No pytest, Vitest, npm, uv, network, SSH, browser launch, real cookie/profile/database read or repository write was performed. The review does not claim an implementation/full-gate pass. The ignored local settings path was neither opened nor included in tested-state identity.

```json
{"schema_version": "evidence.v1", "check_id": "eea-plan-round2-recheck", "command": "rtk proxy python C:/Temp/av-kit/2026-11-26-entry-emphasis-and-advanced/review/recheck_probe.py", "cwd": "P:/av-kit", "scope": "Session 105 corrected plan/task/proposal, installed pure selector, canon replacement and kept-title matching", "phase": "plan-review", "exit_code": 0, "result": "pass", "tested_state": "bounded-review-sha256:127c408fbe4613467c244e6541662530d167e6591e95debc17fe0515ba523d9e; main c0acc89e8b0eda65dd9dcaa2c008e03af35e33b4; no execution gate claimed", "output": "Hint identical at plan 121/143/459 and proposal 155/165/238/248/321/331/429. All nine browser options covered by inspected extractors; yt-dlp 2026.10.26. Fake mtimes A=1/B=2 select B. S13 old phrase count=1. Both combined AC-53 prefixes match exactly one real title. B dark step=1.244801677, direct display 1.24, double-round display 1.25. All three filter scope notes and all requested muted blue-grey descriptions present. No existing UI test pins either rejected full hint string. All round-2 probes passed; product tests not run.", "fresh": true}
```

Bounded target/installed-source identity (SHA-256; excludes concurrent Session 104 product state):

```json
{
  "docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/implementation-plan.md": "7f1e52625b636f706c922b1c7ca8a8e0bf8c4e967a56769baef53039ad3fe02a",
  "docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/task.md": "7a436fe5373977e6bd26d075819a43fab3d29019883ac2edfe716db91769f218",
  "docs/proposals/2026-11-26-entry-emphasis-and-advanced-mockup.html": "9639dca6c04fbadc188d2c7c132a780fec2f852f8d786b5d0616edda6bc6be9c",
  ".venv/Lib/site-packages/yt_dlp/cookies.py": "ac2507541c20f4944dd9af0990e3ffee093cb3223c17a3e2cb928fd198ef2000",
  ".venv/Lib/site-packages/yt_dlp/version.py": "dcd4d07068922f57a5aff64448dc4ae401e798cef28603819f276f61765952d9"
}
```

### Current Verdict and Follow-up

`approved` — F1 is fixed; there are no new findings. Executing this plan, starting with candidate A and recording that in row 0, delivers the registered intent at plan level. No further plan correction is required by this review. The coordinator owns copying this complete rolling report from `C:/Temp/av-kit/eea-plan-review-round-2.md` to the canonical review path; this reviewer did not edit that path or the ledger.

### Current Residual Risk

The plan-local scripts, runtime geometry/colours, refreshed help images and mini-air Red/Green results remain execution obligations. The hint intentionally does not identify which account/profile upstream will select. No browser state was read, and no claim is made about a particular machine's selected profile. These are disclosed limits of plan approval, with no demonstrated unresolved delivery defect.

Report structure and final JSON schema checks passed (exit 0); Q1-Q8 preserved verbatim. Product execution remains pending by design.

🕐 Completed: 2026-11-26 23:42 (EST)
