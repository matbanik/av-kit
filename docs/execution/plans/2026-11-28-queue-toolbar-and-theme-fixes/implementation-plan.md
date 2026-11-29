---
project: "2026-11-28-queue-toolbar-and-theme-fixes"
date: "2026-11-28"
source: "Mat's report of the Downloader's add status and the queue toolbar, 2026-11-28 (USER_EXPLICIT), registered as DOWNLOADER-ADD-STATUS-BELOW-ADVANCED (triage D-1603) and QUEUE-TOOLBAR-RIGHT-ALIGNED (D-1604), with Session 105's findings HELPCARD-TEXT-MUTED-NO-TOKEN (D-1606), LIGHT-ERROR-TEXT-BELOW-AA (D-1607) and BOOT-THEME-LATE-ANSWER-OVERRIDES (D-1608); homes in 11 §Downloader add status position (residual), 10 §Queue toolbar start (residual) and 06 §Theme text and boot (residual)"
grouping_source: ".agent/context/grouping/2026-11-28-dev-runtime-and-ui-polish-session-grouping.md"
meus: ["MEU-177", "MEU-178", "MEU-180"]
status: "draft"
template_version: "2.3"
---

# Implementation Plan: the add status sits above Advanced, the queue controls start on the left on a strip, and three theme fixes

> **Project**: `2026-11-28-queue-toolbar-and-theme-fixes` (Session 108)
> **Build Plan Section(s)**: 11 §Downloader add status position (residual) (`docs/build-plan/11-page-layout.md:253`, anchor `downloader-add-status-position-residual`, MEU-177, matrix 11.17); 10 §Queue toolbar start (residual) (`docs/build-plan/10-queue-card-ui.md:403`, `queue-toolbar-start-residual`, MEU-178, matrix 10.13); 06 §Theme text and boot (residual) (`docs/build-plan/06-gui.md:1755`, `theme-text-and-boot-residual`, MEU-180, matrix 6.24). Parent canon: 11 §Downloader Advanced gap (residual) and §Downloader Advanced affordance (residual); 10 §Queue pause feedback (residual); 06 §Light accent contrast (residual) and §Help quick start (residual).
> **Source request**: Mat, 2026-11-28: "the progress message needs to be above the Advanced button"; "Controls need to be aligned to the left see image also they need sligh background change so they stand out as line and catch the eye."; "the controls alignement to the left applies to Conver and Download pages"; "transcript is already correct".
> **Known issues**: `DOWNLOADER-ADD-STATUS-BELOW-ADVANCED`, `QUEUE-TOOLBAR-RIGHT-ALIGNED`, `HELPCARD-TEXT-MUTED-NO-TOKEN`, `LIGHT-ERROR-TEXT-BELOW-AA`, `BOOT-THEME-LATE-ANSWER-OVERRIDES`.
> **Proposal**: `docs/proposals/2026-11-28-queue-toolbar-strip-mockup.html` (a local file; open it in a browser). It is the one thing Mat looks at.
> **Status**: `draft`. `plan_to_exec_gate: human`. Run parameters: `decisions=hdp · commit_plan=false · commit_exec=false · exec_after_plan=false · push=never`; authorization=`b1d467ba/f90b9c50-dc1c-485e-85ac-c824051aaa99` (Mat, 2026-11-28: "create the plans in parallel"), after the grouping ordered in `b1d467ba/764163c3-33a1-4ac9-9813-0ceda40500ef` and its scoping review in `b1d467ba/4163e37c-4e52-43f7-9445-8b5a7129aa7f` (the grouping's own line still reads "pending Mat's word for plans"). Execution starts only on Mat's word, and nothing is committed or pushed by this plan. Two decisions were Mat's, both recorded at row 0 on 2026-11-28: the strip colour (D-1661, A, from his go 'execute session 108', which named no candidate) and where the help images are retaken (D-1665, A, under his standing hand-over). Neither holds up MEU-177 or MEU-180: their rows come first.

---

## Goal

**Goal anchor:** After this session, the Downloader's add progress and its errors show between the options row and the Advanced button; on the Download and Convert pages the queue controls start at the left of the queue header, on a line of their own with a quiet background strip in a colour Mat picked from a measured proposal, while Clear finished keeps a fixed x and the Transcript page stays as it is; the How it works card's muted text uses a real token, the light theme's error red passes 4.5:1, and a theme the user changes during start-up is not overridden by a late settings answer.

What the code shows today (read 2026-11-28 at `b4d11f3`):

1. **The add status follows the form.** In `ui/src/renderer/src/features/downloader/DownloaderPage.tsx` the URL section is at :597 (`download-url-section`, `emphasis-frame`), the options row at :623 to :682, and the Advanced `Disclosure` (`add-advanced-toggle`, `variant="secondary"`, `chevron`) at :683, the form's last child. The form closes at :866. The status slot, a `div` with `min-h-6 max-w-[var(--layout-page-max-width)]` and `hidden={!addStatus && !error}` holding `add-status` (`text-fg-muted`) and `error-banner` (`text-error`, `role="alert"`), is at :868 to :883, after the form. So the add progress shows below Advanced, and below the whole panel when it is open. The file has mixed line endings (805 LF, 1037 CRLF).
2. **The gap test finds the slot as the form's next sibling.** `ui/tests/e2e/downloader-advanced-gap.test.ts` `measure()` (:237) sets `const status = form?.nextElementSibling` (:255); `checkCase` (:296) expects an empty status with both placeholders present; AC-159.5 (:349 to :366) expects `status.top >= form.bottom`, the banner inside the slot, and the queue below the banner.
3. **The toolbar sits at the right end.** `ui/src/renderer/src/components/queue/QueueToolbar.tsx:201-202` is the `TOOLBAR_END` comment (D-1098 amendment A1) and :203 the root `<div className="relative inline-flex self-start ml-auto" ref={containerRef}>`. `QueueHeaderRow.tsx` renders `QueueHeaderFrame` (:51; root :65 `flex flex-wrap items-center gap-x-4 gap-y-2`; `{leading}` :67, the summary :68, `{actions}` :101) with `leading` = `QueueSelectionHeader` (:121) and `actions` = `<QueueToolbar {...toolbar} />` (:134). `QueueHeaderRow` is `QueueToolbar`'s only importer. The Transcript page uses its own `TranscriptToolbar` (`TranscriptToolbar.tsx:49`), which starts its line already.
4. **Two tests pin the toolbar's place.** `ui/tests/e2e/download-queue.test.ts:1395` and `convert-queue.test.ts:1397` (AC-52.6) expect `toolbar.y > selection.y` at 700 x 650 (:1405, :1408). `ui/tests/unit/queue-card-slots.test.tsx:153` (AC-55.2) compares the header's markup with `ui/tests/unit/fixtures/queue-slot-baseline.json`, whose `header` string ends with the toolbar root `<div class="relative inline-flex self-start ml-auto">`.
5. **No strip token exists.** `ui/src/renderer/src/styles.css` (CRLF) holds the dark tokens in `@theme {` (:4) and the light ones in `:root:not(.dark) {` (:84); `.outline-btn:hover` is at :152 and `.emphasis-frame` at :157.
6. **`text-muted` has no token.** `components/help/HelpCard.tsx` uses `text-muted` at :192 (`help-quick-start-hint`), :222 (a topic body) and :226 (the no-match line). No `--color-muted` exists, so Tailwind generates no rule and the text inherits the card's colour. A scan of every renderer class word against the 40 colour tokens flags only these three (`plan-class-token-scan.txt`).
7. **The light error red is below AA on the page.** Light `--color-error: #dc2626` (:119) measures 4.47:1 on `--color-bg` `#f5f6fa`, 4.83:1 on `--color-surface-0` and 4.10:1 on `--color-emphasis`. Dark `#ff5555` (:26) measures 4.53:1 on its page.
8. **A late boot answer overrides the user.** `lib/theme.ts` `useSyncDocumentTheme` (:107 to :174): on a 503 whose code is not `BACKEND_NOT_READY` it sets `settled` (:147 to :153) so the route renders, and retries; a later success runs `applyDocumentTheme(resolveUiTheme(data?.theme)); finish()` (:139 to :140) whatever the user did in between. `apiFetch` turns a rejected `window.fetch` into `ApiError(503, 'FETCH_FAILED')` (`lib/api.ts:71-75`). `applyDocumentTheme` (:54) dispatches `THEME_CHANGED_EVENT` (:6, :74); the Settings page calls it after a theme PUT (`features/settings/useSettingsPage.ts:67`).

## Context Tool Decision

```yaml
context_tool_decision:
  phase: planning_and_execution
  eligible_tools: []
  decision: not_applicable
  eligibility_basis: "graphify-out/ and ui/graphify-out/ are absent (2026-11-28, plan-paths.txt). The change is one stylesheet, four renderer files, one library hook, one fixture, test files and docs, all read at plan time; a bypass class."
  human_message_reference: null
```

## Harness, driver and reviewer route

- **Driver:** Claude Code in VSCode on Mat's Windows host (`.agent/context/harness.local.md`, block `### Claude Code`; `fresh_worker: Agent tool + .claude/agents/`). Validation runs through `rtk proxy` with the receipt pattern.
- **Receipts:** `C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes/qtt-*` (called `R` below). Every row runs with `$env:PYTHONIOENCODING='utf-8'`, `$env:RECEIPTS_DIR='C:/Temp/av-kit'` and `$env:ELECTRON_RUN_AS_NODE=$null`.
- **Working directory:** `P:/av-kit` on `main`. No branch, no worktree. Vitest and npm commands for the UI `Set-Location 'P:\av-kit\ui'` in pwsh and return; the Bash tool is not used for Vitest.
- **Electron E2E:** on the mini-air host only, through `uv run python tools/e2e_remote.py run <commit>` (run book `.agent/docs/e2e-remote-host.md`; D-1411, grouping D-1612). Uncommitted work travels as a snapshot commit that moves no ref (`snapshot-commit.py`). Vitest, the type check and lint stay on the dev PC. No row starts Electron on the dev PC; the help-image retake waits for D-1665.
- **Reviewer:** Codex through `tools/Invoke-CodexDispatch.ps1` (`avkit_independent_reviewer`) with `$env:AGENT_MODEL_REGISTRY_HOME='P:/.agent'`. Ledger loops: `qtt-plan-2026-11-28-queue-toolbar-and-theme-fixes` and `qtt-execution-2026-11-28-queue-toolbar-and-theme-fixes`. Caps from `.agent/review-limits.json` (3 plan rounds, 6 execution rounds). The orchestrator dispatches the plan review; this plan's author does not.
- **Never in these rows without Mat's words:** commit, push, tag, release, publish, a change to a known-failures list, a retry or raised timeout on a failing test, a change to an existing test's assertion beyond the five named in D-1667.
- **No manual check:** every behaviour check is a test or a script. No row asks Mat to click through the app.
- **Review prompts** forbid opening `P:/av-kit/.mcp.json`, any `mcp-token.txt`, `~/.claude.json`, any `.env`, `.claude/settings.local.json`, `~/.config/git/ignore`, cookie files or browser profiles, anything under `.agent/fleet/hub`, anything under `~/.ssh`, the real capture inbox and Pictures.

## Handoff Set

| Scope | Canonical handoff |
|---|---|
| MEU-177 Downloader add status position | `.agent/context/handoffs/2026-11-28-queue-toolbar-and-theme-fixes-MEU-177-handoff.md` |
| MEU-178 Queue toolbar start | `.agent/context/handoffs/2026-11-28-queue-toolbar-and-theme-fixes-MEU-178-handoff.md` |
| MEU-180 Theme text and boot | `.agent/context/handoffs/2026-11-28-queue-toolbar-and-theme-fixes-MEU-180-handoff.md` |

Rolling reviews:

- `.agent/context/handoffs/2026-11-28-queue-toolbar-and-theme-fixes-plan-critical-review.md`
- `.agent/context/handoffs/2026-11-28-queue-toolbar-and-theme-fixes-implementation-critical-review.md`

## Work Packages and Context Lifecycle

| ID | Work | depends_on | context_strategy | durable_outputs |
|---|---|---|---|---|
| WP-1 | Baseline, the strip table and choice, the plan-local scripts (row 0) | — | shared | `baseline.sha`, `baseline-scope.json`, `baseline-eol.json`, `baseline-pins.json`, `strip.json`, `strip-choice.txt`, `fixture-edit.py`, the copied scripts |
| WP-2 | Every Red before any product change: MEU-177 unit, MEU-180 unit, MEU-178 unit with the fixture, then the E2E Red on mini-air (rows 1 to 4) | WP-1 | shared | The new and changed test files, the `test-ids.ts` block, the Red run folder |
| WP-3 | MEU-177 and MEU-180 Greens, an interim mini-air run, and their canon (rows 5 to 8); none waits for D-1661 | WP-2 | shared | `DownloaderPage.tsx`, `HelpCard.tsx`, `styles.css` (light error), `theme.ts`; 11 and 06 notes; four issues resolved |
| WP-4 | MEU-178 Green on the chosen strip (row 9; waits for D-1661) | WP-3 | shared | `styles.css` (strip), `QueueToolbar.tsx`, `QueueHeaderRow.tsx` |
| WP-5 | Help images retaken (row 10; waits for D-1665) | WP-4 | shared | The changed `.webp` files and `manifest.json` |
| WP-6 | Electron E2E Green on mini-air, then MEU-178 canon and every status (rows 11 and 12) | WP-5 | shared | The Green run folder; the 10 note; the last issue; three statuses |
| WP-7 | Closeout (H1, H2) | WP-6 | `compact_continue` | The three handoffs, the review, the reflection, the commit draft |

## Lane Ownership

Copied from the grouping's `## Session Ownership` (D-1612 carries the route; tiers from D-1610):

```yaml
queue-toolbar-and-theme-fixes:
  tier: 2
  owns:
    - ui/src/renderer/src/styles.css
    - ui/src/renderer/src/components/queue/
    - ui/src/renderer/src/features/downloader/DownloaderPage.tsx
    - ui/src/renderer/src/components/help/HelpCard.tsx
    - ui/src/renderer/src/lib/theme.ts
    - ui/src/renderer/src/assets/help/
    - ui/tests/unit/fixtures/queue-slot-baseline.json
    - docs/build-plan/06-gui.md
    - docs/build-plan/10-queue-card-ui.md
    - docs/build-plan/11-page-layout.md
    - docs/proposals/2026-11-28-queue-toolbar-strip-mockup.html
    - docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/
```

Paths this plan changes that the list does not name (D-1670). The grouping's own Session 108 block names the tests as this session's files. Session 107 (tier 1) runs first and shares 06; this session runs after it.

| Path | Why | Who else writes it in this grouping |
|---|---|---|
| `ui/tests/unit/theme-text-and-boot.test.tsx`, `ui/tests/unit/queue-toolbar-strip.test.ts` (new) | The homes' Tests rows (unit) | No one |
| `ui/tests/unit/downloader-page.behavior.test.ts` | The 11 home's Tests row (unit); one appended block | No one |
| `ui/tests/e2e/downloader-add-status-position.test.ts`, `queue-toolbar-start.test.ts`, `theme-boot-answer.test.ts` (new) | The homes' Tests rows (Electron E2E) | No one |
| `ui/tests/e2e/downloader-advanced-gap.test.ts` | The 11 home's Gap row: `measure()` and AC-159.5 change with their reason | No one |
| `ui/tests/e2e/download-queue.test.ts`, `ui/tests/e2e/convert-queue.test.ts` | One expectation each (AC-52.6), inverted by Mat's ruling (D-1667) | No one |
| `ui/tests/e2e/test-ids.ts` | The id registry; one block appended at the end | Session 107, if it adds menu ids (tier 1, earlier) |
| `known-issues.yaml`, `known-issues.md`, `meu-status.yaml`, `meu-registry.md`, `docs/BUILD_PLAN.md`, the grouping's §6 row 108, `current-focus.md`, `docs/execution/metrics.md`, the handoffs, the reviews, the reflection | Closeout registers, written through their tools in rows 8 and 12 and in H1 and H2 | Every session, at its own closeout |

`06-gui.md` is in this list and Session 107's; the two sessions are in different tiers, and this plan's 06 edit is one appended note after the MEU-180 home's table, which refuses unless its target is found exactly once (S13).

## User Review Required

> [!IMPORTANT]
> **Two things need you.**
>
> 1. **The strip colour (D-1661).** Open `docs/proposals/2026-11-28-queue-toolbar-strip-mockup.html`. It shows the queue header as it is today and with the controls on their own line at the left, on each of three strip candidates and with no strip, in dark and light, with the measured contrast beside each. **I recommend candidate A**, the same quiet blue-grey as the URL section, with its edge. If you say go without naming a candidate, the work starts on A. "No strip" is there as a choice; it drops the background you asked for, so it would need this plan changed (S10). Recorded 2026-11-28: A (your go, 'execute session 108', named no candidate).
> 2. **Where the help images are retaken (D-1665).** The Download and Convert help images show the toolbar, so they must be taken again. The run book's remote tool cannot take them, and this session's rule says no Electron on this PC. **I recommend letting row 10 run the help-image script on this PC once**, after the load check, as Session 105 did. Recorded 2026-11-28: A, under your standing hand-over; row 10 runs the script once after host-wait.py.
>
> **What changes for you:**
>
> - On the Download page, "Added …" and error messages show just under Quality and Format, above Advanced, whether Advanced is open or closed.
> - On the Download and Convert pages, Start, Pause after this job, Clear finished and More sit at the left of the queue header, on their own line above the "N items" checkbox and the status chips, on a tinted strip with an edge. Clear finished stays put while the status text changes.
> - The How it works card's "Quick start · N steps", topic texts and "No help topics match" line turn muted grey as intended.
> - In the light theme, error text is a slightly deeper red (`#b91c1c`, already the app's light error fill).
> - If you change the theme while the app is still starting, your choice stays.
>
> **What does not change:** the Transcript page and its toolbar; no test id is removed or renamed; the Advanced panel's fields, their order and its surface; the URL section's frame; the dark theme's error red; no API, IPC, setting or MCP tool.
>
> Starting the work, committing and pushing stay yours.

## Proposed Changes

### Single-statement contracts

| Name | Contract |
|---|---|
| `STATUS_PLACE` | In `DownloaderPage.tsx` the status slot (the `div` that holds `add-status` and `error-banner`) is a child of the add `<form>`, immediately after the options row (the element that holds `quality-select`) and immediately before the `Disclosure` whose `testId` is `add-advanced-toggle`; it is inside neither `download-url-section` nor the Advanced panel. |
| `STATUS_SLOT_KEPT` | The slot's own markup is today's (:868 to :883): the same classes, the same `hidden={!addStatus && !error}` rule, the same two `<p>` elements with their test ids, classes and `role`. It moves; it does not change (D-1671). |
| `TOOLBAR_START` | `QueueToolbar.tsx`'s root is `<div className="relative inline-flex self-start" ref={containerRef}>`; the comment above it names `TOOLBAR_START` (Mat, 2026-11-28; D-1611) in place of `TOOLBAR_END`. |
| `TOOLBAR_LINE` | `QueueHeaderRow` passes `QueueHeaderFrame` a `leading` of two elements, `<div data-testid="queue-toolbar-line" className="queue-toolbar-strip basis-full"><QueueToolbar {...toolbar} /></div>` and then `QueueSelectionHeader`, and `actions={null}`. `QueueHeaderFrame` and every Transcript file do not change. |
| `STRIP_TOKENS` | `styles.css` declares `--color-queue-strip` and `--color-queue-strip-edge` exactly once in the `@theme {` block and exactly once in the `:root:not(.dark) {` block, each a plain six-digit hex, with the values of the candidate in `PLAN/strip-choice.txt` (`PLAN/strip.json`). |
| `STRIP_RULE` | `styles.css` holds exactly one rule `.queue-toolbar-strip`, after the `.emphasis-frame` rule and outside any layer: `background: var(--color-queue-strip); border: 1px solid var(--color-queue-strip-edge); border-radius: var(--radius-md); padding: 0.25rem;`. Outside the two theme blocks it is the only place in `ui/src/renderer/src` that names either token. |
| `STRIP_FLOORS` | In each theme, computed from `styles.css` with the model of `ui/tests/unit/light-accent-contrast.test.ts`: `--color-fg` on the strip and on a hovered control (`--color-neutral` at 30 % over the strip, `controlClasses`) at least 4.5:1; the edge against `--color-bg` at least 3.0:1; the strip against `--color-bg` at least 1.05:1. |
| `ERROR_LIGHT` | The light `--color-error` is `#b91c1c`; the dark `--color-error` stays `#ff5555`. In the light theme `#b91c1c` is at least 4.5:1 on `--color-bg`, `--color-surface-0` and `--color-emphasis`. |
| `MUTED_TOKEN` | `HelpCard.tsx` uses `text-fg-muted` at its three muted places and holds no `text-muted`. |
| `CLASS_TOKEN_CHECK` | A unit test reads every `.ts` and `.tsx` file under `ui/src/renderer/src` and fails on a class word `text-<name>`, `bg-<name>` or `border-<name>` (with an optional `/<alpha>`) whose `--color-<name>` `styles.css` does not define, skipping words inside a `data-testid` or `id` literal, Tailwind's palette shades and the non-colour keywords listed in D-1666. |
| `BOOT_USER_WINS` | `useSyncDocumentTheme` records the document theme when its effect starts and listens for `THEME_CHANGED_EVENT` until it finishes. On a successful answer it removes the listener and applies the answer only if no such event came and the document theme still equals the recorded one; then it finishes. Cold boot, the mirror, the retry timings and the stored setting do not change. |
| `IDS_APPENDED` | `ui/tests/e2e/test-ids.ts` (CRLF) gains, at its end, the comment `// MEU-178 queue toolbar line ID.` and `export const QUEUE_TOOLBAR_LINE = 'queue-toolbar-line'`; every byte that was there stays. |

### Strip candidates (`STRIP_TOKENS`)

Measured by `C:/Temp/av-kit/2026-11-28-plans/s108/contrast.py` against the tokens in `styles.css` (receipt `plan-contrast.txt`; calibration `#767676` on white = 4.5422). Each candidate is built from values `styles.css` already holds. "Label" is `--color-fg` on the strip; "hover" is `--color-fg` on a hovered control; "edge" is the edge against the page; "step" is the strip against the page.

| Candidate | Theme | `--color-queue-strip` | `--color-queue-strip-edge` | Label | Hover | Edge | Step |
|---|---|---|---|---|---|---|---|
| **A emphasis band** (recommended) | dark | `#323d4a` | `#5e93a3` | 10.36 | 7.98 | 4.19 | 1.29 |
| | light | `#e8edf2` | `#427c90` | 12.42 | 10.07 | 4.30 | 1.09 |
| B raised band (`bg-elevated` / `status-canceled`) | dark | `#44475a` | `#6272a4` | 8.59 | 6.99 | 3.03 | 1.56 |
| | light | `#ffffff` | `#64748b` | 14.63 | 11.36 | 4.41 | 1.08 |
| C accent band (`accent` 12 % over `bg` / `accent`) | dark | `#34414e` | `#8be9fd` | 9.79 | 7.64 | 10.29 | 1.36 |
| | light | `#dae4ea` | `#155e75` | 11.33 | 9.42 | 6.73 | 1.20 |
| D no strip | both | none | none | 13.36 dark, 13.55 light (on the page) | — | none | 1.00 |

- **A** repeats the URL section's colours (D-1500 A), so the page has one emphasis colour; the strip and the URL frame are far apart (the add form between them) and the strip is thin. Its tokens are copies of the values, not references, so `--color-emphasis` keeps its three mentions (AC-171.4).
- **B** is the menu surface with a slate edge: the largest dark step (1.56) but the thinnest dark edge (3.03), and in light it is white on a near-white page (step 1.08).
- **C** is the accent itself as the edge: the strongest edge, and the loudest; a cyan outline reads as "selected" next to the accent buttons.
- **D** keeps the controls on the page colour. It does not give the "sligh background change" Mat asked for (S10).

### MEU-177: Downloader add status position

1. **Move (`STATUS_PLACE`, `STATUS_SLOT_KEPT`).** In `DownloaderPage.tsx` (mixed line endings; each line keeps its own) cut the slot block (today :868 to :883, found by its two test ids) and insert it between the options row's closing line (:682) and the `Disclosure` (:683). Nothing else in the file changes. The slot stays hidden when empty, so the collapsed and expanded layouts with no message are as they are today, and the 16 px gap under Advanced holds.
2. **Gap test (`downloader-advanced-gap.test.ts`, LF; the home's Gap row).** `measure()` finds the slot as the parent of `[data-testid="add-status"]` in place of `form?.nextElementSibling` (reason: the slot is no longer the form's next sibling), and returns one more box, `toggle`, for `add-advanced-toggle`. AC-159.5 keeps its title and its banner checks; `expect(m.status.top).toBeGreaterThanOrEqual(m.form.bottom)` becomes `expect(m.status.top).toBeGreaterThanOrEqual(m.form.top)` and `expect(m.status.bottom).toBeLessThanOrEqual(m.toggle.top)` (reason: the slot moved above Advanced, inside the form, as Mat asked). `checkCase` and AC-159.2 to AC-159.4 do not change. `row-check.py gap-diff` compares the file with its baseline copy and allows only these hunks.
3. **Ids.** No id is added or removed (D-1671).

### MEU-178: Queue toolbar start

1. **Layout (`TOOLBAR_START`, `TOOLBAR_LINE`; D-1660).** In `QueueToolbar.tsx` (CRLF) the root loses `ml-auto` and the comment is rewritten; in `QueueHeaderRow.tsx` (CRLF) the toolbar moves from `actions` into `leading`, wrapped in the strip line, before the selection header. The header row already wraps (`flex-wrap`), so the `basis-full` line takes the first row and the checkbox, the chips and the processor chip follow on the next. Measured in the probe (receipt `probe.txt`, pausing state, longest chips): at 1280 x 800 the toolbar spans x 221 to 702.2 at top 61, the selection is at top 106, and the header grows from 72 to 110 px; at 700 x 650 the toolbar spans 221 to 679 and the header is 191 px. Clear finished's x spread across idle, processing, pausing and paused is 0.00 px in every layout and width, and no layout scrolls sideways.
2. **Tokens and rule (`STRIP_TOKENS`, `STRIP_RULE`; D-1662).** In `styles.css` (CRLF), the two tokens in each theme block with the chosen candidate's values, and the one rule after `.emphasis-frame`.
3. **Fixture (`queue-slot-baseline.json`, CRLF; D-1668).** At Red, `PLAN/fixture-edit.py` rewrites the `header` string by bytes: the toolbar root `<div class="relative inline-flex self-start ml-auto">…</div>`, found exactly once as the last child of the header root, moves to just after the root's open tag, wrapped in `<div data-testid="queue-toolbar-line" class="queue-toolbar-strip basis-full">…</div>`, with its class `relative inline-flex self-start`. No other byte changes; the other three keys stay. Reason: the 10 home's Kept row ("The slot fixture's root class changes with its reason").
4. **AC-52.6 (`download-queue.test.ts`, `convert-queue.test.ts`; D-1667).** `expect(toolbar!.y).toBeGreaterThan(selection!.y)` becomes `expect(toolbar!.y).toBeLessThan(selection!.y)` in both, and nothing else in either file changes. Reason: Mat's ruling puts the toolbar on its own line before the selection header (D-1611), so at 700 px it is above, not below.
5. **Ids.** `queue-toolbar-line` is new (`IDS_APPENDED`); no toolbar id changes.
6. **Help images (row 10; D-1665).** After the Green, `npm --prefix ui run build` then `npm --prefix ui run help:shots`, which rewrites the 14 `.webp` files and `manifest.json`. `quick-start.json` targets `queue-toolbar-start` on the Downloader (step 3) and `queue-card-primary-action` on both pages, so the `downloader-*` and `convert-*` images change. Every `stepsHash` stays.

### MEU-180: Theme text and boot

1. **Muted text (`MUTED_TOKEN`).** `HelpCard.tsx` (LF): `text-muted` becomes `text-fg-muted` at :192, :222 and :226. Nothing else changes.
2. **Light error (`ERROR_LIGHT`; D-1663).** `styles.css`: the light block's `--color-error: #dc2626;` (:119) becomes `--color-error: #b91c1c;`. It measures 5.99 on `--color-bg`, 6.47 on `--color-surface-0`, 5.49 on `--color-emphasis` and 5.03 on a hovered menu item. The dark line (:26) does not change.
3. **Boot (`BOOT_USER_WINS`; D-1664).** `theme.ts` (LF), inside the effect of `useSyncDocumentTheme`: `const bootTheme = documentThemeSnapshot()`, `let userChanged = false`, a `THEME_CHANGED_EVENT` listener that sets it, removed in `finish()` and in the cleanup; the success branch becomes: remove the listener, then `if (!userChanged && documentThemeSnapshot() === bootTheme) applyDocumentTheme(resolveUiTheme(data?.theme))`, then `finish()`. The doc comment gains one sentence. Nothing else changes.
4. **Help images.** `help-quick-start-hint` is in the collapsed card's header; whether a help image's clip holds it is measured by the retake of row 10, not assumed. Any image that changes outside `downloader-*` and `convert-*` is named in the MEU-180 handoff with this reason.

### Test pins (kept; these files do not change)

| File | What it pins |
|---|---|
| `ui/tests/unit/layout-primitives.test.ts`, `capture-action-row.test.ts` | AC-51.6 and AC-81.13: the registry prefix of `test-ids.ts`, byte for byte; AC-65.6 |
| `ui/tests/unit/downloader-page.test.ts` | AC-20.16 (every id exists and is registered), AC-20.19 (no hex in a class name), the queue scroll container rule |
| `ui/tests/unit/light-accent-contrast.test.ts`, `entry-emphasis.test.ts` | AC-126.1 to AC-126.7; AC-171.1 to AC-171.5 (the emphasis tokens keep their three mentions) |
| `ui/tests/unit/help-card.test.ts`, `help-quick-start.test.tsx`, `help-shots-privacy.test.ts` | The help card, the image drift rule and the image privacy rule |
| `ui/tests/unit/queue-header-row.test.tsx`, `queue-toolbar.test.ts`, `queue-pause-feedback.test.tsx` | The toolbar's ids, labels, `Pausing…` and its width (none pins `ml-auto` or the child order) |
| `ui/tests/unit/theme.test.ts`, `theme-selects.test.tsx` | The theme helpers and the existing hook tests (`MEU-94 THEME_HOOK`, `BOOT_THEME`) |
| `ui/tests/unit/transcript-page.test.ts`, `transcript-page.behavior.test.ts`, `convert-page.test.ts`, `convert-page.behavior.test.ts` | The Transcript and Convert pages' composition |
| `ui/tests/unit/layout-canon.test.ts`, `queue-canon.test.ts`, `gui-actions-audit.test.ts` | They read 11, 10 and 06 as text; rows 8 and 12 run them after the canon edits |
| `ui/tests/e2e/queue-pause-feedback.test.ts` | AC-155.12 (the toolbar fits at 700 x 650) and AC-155.15 (Clear finished keeps its x) |
| `ui/tests/e2e/downloader-advanced-affordance.test.ts`, `entry-emphasis.test.ts` | AC-172.7 to AC-172.9 and AC-171.7 to AC-171.9, with their D-1516 theme waits |
| `ui/tests/e2e/transcript-queue.test.ts`, `settings.test.ts`, `theme-probe.ts` | The Transcript queue, Settings and the theme seam helper |
| `ui/src/renderer/src/features/transcript/TranscriptToolbar.tsx`, `TranscriptPage.tsx`, `components/queue/QueueSelectionHeader.tsx`, `components/help/quick-start.json` | Product files this plan reads and does not change |

`ui/tests/unit/downloader-page.behavior.test.ts` gains one appended block and loses nothing: `row-check.py appended-only` removes the block between its two marker comments and compares the rest with the baseline bytes.

### Boundary Inventory

| Surface | Schema Owner | Field Constraints | Extra-Field Policy |
|---|---|---|---|
| None new | — | No request, reply, IPC message, setting or MCP input changes. `GET /settings/ui` is read as today; only when its answer is applied changes. | — |

### Acceptance Criteria

| AC | Type | Description | Source | Negative Test |
|---|---|---|---|---|
| AC-177.1 | Unit | `STATUS_PLACE`: in the rendered page the slot that holds `add-status` is inside the add form, follows the element that holds `quality-select` and precedes `add-advanced-toggle` in document order, and is inside neither `download-url-section` nor `downloader-add-advanced-panel` | Human-approved: 11 §Downloader add status position, Place row (Mat 2026-11-28); Local Canon: triage D-1603; D-1502 | The slot after the form (today) fails |
| AC-177.2 | Unit | `STATUS_SLOT_KEPT` guard: with nothing to show the slot has `hidden` and holds both placeholders; after Add with an empty URL the slot is shown and `error-banner` has `role="alert"` and the class `text-error`; every id that was in `DOWNLOADER_TEST_IDS` at the baseline is still there. Passes at Red | Local Canon: the home's Kept row (`STATUS_SLOT`, D-1177) | A slot without `hidden` when empty, or a removed id, fails |
| AC-177.3 | Electron E2E | 1280 x 800, Advanced collapsed and expanded: after Add with an empty URL, the slot's bottom is at or above `add-advanced-toggle`'s top and its top at or below the options row's bottom | Human-approved: the home's Place row; Local Canon: the home's Tests row; Mat, 2026-11-16 ("This should be done with framework and scripts!") | The slot below Advanced (today) fails |
| AC-177.4 | Electron E2E | The same at 700 x 650 | As AC-177.3 | As AC-177.3 |
| AC-177.5 | Check | `downloader-advanced-gap.test.ts` differs from its baseline only in `measure()`'s slot lookup, the `toggle` box and AC-159.5's two position lines; AC-159.2 to AC-159.5 and AC-172.7 to AC-172.9 pass in the row 11 run | Local Canon: the home's Gap and Panel rows | `row-check.py gap-diff` fails on any other changed line; `remote-check.py green` fails when one of those titles is not `passed` |
| AC-177.6 | Check | 11 §Downloader add status position ends with a `Delivered (Session 108)` note naming `STATUS_PLACE`, D-1671 and the gap-test change; no other byte of the home changes | Local Canon: the build plan is the spec | `row-check.py canon` fails when the note is missing or a row moved |
| AC-178.1 | Unit | `TOOLBAR_START`: `QueueToolbar`'s root class is exactly `relative inline-flex self-start`; the file names `TOOLBAR_START` and no longer `ml-auto` | Human-approved: 10 §Queue toolbar start, Start row (Mat 2026-11-28; D-1611) | A root with `ml-auto` fails |
| AC-178.2 | Unit | `TOOLBAR_LINE`: in a rendered `QueueHeaderRow`, the header row's first child is `queue-toolbar-line` with the class `queue-toolbar-strip basis-full`, it holds `queue-toolbar`, and `queue-selection-header` follows it; `QUEUE_TOOLBAR_LINE` is exported by `test-ids.ts` | Human-approved: the Start row; Local Canon: the Fixed x row ("the plan chooses which"); D-1660 | The toolbar last in the row, or no line element, fails |
| AC-178.3 | Unit | `STRIP_TOKENS`: both tokens once in each theme block, each a plain six-digit hex | Human-approved: the Strip row; Local Canon: G32 | A token missing from one block, doubled, or with alpha fails |
| AC-178.4 | Unit | `STRIP_RULE`: one `.queue-toolbar-strip` rule with the four declarations; the token names appear nowhere else under `ui/src/renderer/src`; `QueueToolbar.tsx` and `QueueHeaderRow.tsx` hold no hex, `rgb(`, `hsl(` or `oklch(` colour | Local Canon: G32 ("No component holds a raw colour") | A second rule, a token named in a component, or a raw colour fails |
| AC-178.5 | Unit | `STRIP_FLOORS` in both themes: label and hover at least 4.5:1, edge at least 3.0:1, step at least 1.05:1, computed from `styles.css` | Human-approved: the Strip row (text 4.5, edge 3:1); Local Canon: G26; D-1501 (the 1.05 step) | The helper is 4.54 for `#767676` on white; a strip equal to the page fails the step |
| AC-178.6 | Check | Transcript unchanged: `TranscriptToolbar.tsx`, `TranscriptPage.tsx`, `transcript-page.test.ts`, `transcript-page.behavior.test.ts` and `ui/tests/e2e/transcript-queue.test.ts` are byte-identical to the baseline, and the Transcript titles pass in the row 11 run | Human-approved: the Transcript row ("transcript is already correct") | `row-check.py transcript-unchanged` fails on any changed byte |
| AC-178.7 | Check | The fixture's `header` equals `fixture-edit.py`'s output on the baseline bytes (recorded at Red); the other three keys are byte-identical; AC-55.2 passes in Green | Local Canon: the Kept row ("The slot fixture's root class changes with its reason"); D-1668 | `row-check.py fixture` fails on any other change |
| AC-178.8 | Electron E2E | Downloader and Convert, dark and light, 1280 x 800 and 700 x 650: `queue-toolbar-line` exists once in the queue header; its left edge equals the header row's within 1 px; `queue-toolbar`'s left edge is within 6 px of the line's; the line's top is above `queue-selection-header`'s top | Human-approved: the Start row; Local Canon: the Tests row | A toolbar at the right end (today) fails on its first assertion (no line element) |
| AC-178.9 | Electron E2E guard | Downloader and Convert, 1280 x 800 and 700 x 650: Clear finished's x differs by at most 0.5 px between an idle queue and the `Queue stops when the current job ends` state. Passes at Red | Human-approved: D-1098 (Session 88); Local Canon: the Fixed x row, AC-155.15 | A toolbar that moves with the chips fails |
| AC-178.10 | Electron E2E | Downloader and Convert, dark and light: `--color-queue-strip` resolves to a six-digit hex; the line's computed background equals that of a probe element styled `background: var(--color-queue-strip)` and differs from the page's; its border colour equals a probe styled with `--color-queue-strip-edge` | Human-approved: the Strip row; Local Canon: the Tests row | An unset token fails the first assertion; a line on the page colour fails |
| AC-178.11 | Check | AC-52.6 in `download-queue.test.ts` and `convert-queue.test.ts` differ from the baseline only in the one inverted line each; both pass in the row 11 run with AC-155.12 and AC-155.15 | Human-approved: the Start row (D-1611); D-1667 | `row-check.py ac52-diff` fails on any other change |
| AC-178.12 | Check | The help images are retaken by script: the same seven names in `manifest.json`, every `stepsHash` equal to the baseline's, 14 `.webp` files each at most 150 KB, the four `downloader-*` and `convert-*` images different from the baseline bytes; `help-quick-start.test.tsx` and `help-shots-privacy.test.ts` pass unchanged | Human-approved: the Help images row; 06 §Help quick start (residual), Images and Drift rows | `row-check.py help-images` fails on a missing name, a changed `stepsHash`, an oversize file or an unchanged Downloader or Convert image |
| AC-178.13 | Check | 10 §Queue toolbar start ends with a `Delivered (Session 108)` note naming the line layout (D-1660), the tokens and rule (D-1662), the chosen candidate with D-1661 and Mat's words, and the changed AC-52.6 and fixture; 10 §Queue pause feedback is not edited | Local Canon: the build plan is the spec; grouping ("keeps its history") | `row-check.py canon` fails when the note is missing or another section changed |
| AC-180.1 | Unit | `MUTED_TOKEN`: `help-quick-start-hint`, a topic body and the no-match line carry `text-fg-muted`; `HelpCard.tsx` holds no `text-muted` word | Local Canon: 06 §Theme text and boot, Muted text row (triage D-1606; D-1508) | Today's `text-muted` fails |
| AC-180.2 | Unit | `CLASS_TOKEN_CHECK` over `ui/src/renderer/src` finds no class word without a token; the same function flags `text-muted` and `bg-nothing` in a fixture string and passes `text-fg-muted`, `bg-accent/12` and `text-xs` | Local Canon: the Muted text row ("A check fails on a colour class … whose token `styles.css` does not define"); D-1666 | HelpCard today fails it |
| AC-180.3 | Unit | `ERROR_LIGHT`: in the light theme `--color-error` is at least 4.5:1 on `--color-bg`, `--color-surface-0` and `--color-emphasis`, computed from `styles.css` | Local Canon: the Light error row (triage D-1607); 06 §Light accent contrast floor | `#dc2626` (4.47 on `--color-bg`) fails |
| AC-180.4 | Check | The dark `--color-error` line is byte-identical to the baseline (`#ff5555`); the light one is `#b91c1c` | Local Canon: the Light error row ("The dark value is unchanged"); D-1663 | `row-check.py error-token` fails on a changed dark value |
| AC-180.5 | Unit | `BOOT_USER_WINS`: with the first `/settings/ui` call failing as a 503 `FETCH_FAILED`, `settled` turns true; the user's `applyDocumentTheme('light')` then holds after the retry answers `dark` (no `dark` class, `colorScheme` `light`). A guard without an AC id: with no user change, the same late answer applies `dark` | Local Canon: the Boot answer row (triage D-1608; D-1515, D-1516) | Today's hook re-applies `dark` and fails |
| AC-180.6 | Electron E2E | With the app's first `GET /settings/ui` failing and its retry held by the spec's own seam, a click on `theme-light-btn` in Settings, then the held answer released as `dark`: after the hook settles the root has no `dark` class and `colorScheme` is `light` | Local Canon: the Tests row; Mat, 2026-11-16 | Today's hook turns the page dark again |
| AC-180.7 | Check | Kept: `entry-emphasis.test.ts` and `downloader-advanced-affordance.test.ts` (E2E, with the D-1516 waits), `theme-selects.test.tsx` and `theme.test.ts` are byte-identical to the baseline and pass | Local Canon: the Waits row | `row-check.py pins-unchanged` fails on any changed byte |
| AC-180.8 | Check | 06 §Theme text and boot ends with a `Delivered (Session 108)` note naming `MUTED_TOKEN`, `CLASS_TOKEN_CHECK`, `#b91c1c` with D-1663 and `BOOT_USER_WINS`; no other byte of 06 changes | Local Canon: the build plan is the spec | `row-check.py canon` fails |
| AC-180.9 | Check | The row 10 retake ran after MEU-180's Green; every image that changed outside `downloader-*` and `convert-*` is listed in `qtt-row10-help-images.txt` with its name, and the two help unit tests pass | Human-approved: the Help images row ("if the muted text changes them") | An image listed as changed without a name in the receipt fails |

Every E2E test's first assertion is a plain `expect` on a value read once (an element count, a token's value, a box), so the Red fails by assertion and never by a timeout. AC-178.8, AC-178.9 and AC-178.10 are one test per page and theme or width, each titled `AC-178.<n> <page> <theme or width>`.

### Spec Sufficiency Table

| Behavior | Classification | Resolution |
|---|---|---|
| Where the slot goes and what moves with it | Human-approved Place row; the exact element is not in the spec | D-1671 |
| Toolbar first in the header, or on its own line | The Fixed x row leaves it to the plan | D-1660 |
| Which strip colour | Human-approved | D-1661 (Mat's go, A); the proposal |
| Strip token names, one class, floors | Local Canon plus G32; the 1.05 step from D-1501 | D-1662 |
| Which light red | The home names the floor, not the value | D-1663 |
| How the hook knows the user changed the theme | The home states the rule, not the mechanism | D-1664 |
| Where the help images are retaken | The grouping's fallback against this session's no-Electron rule | D-1665 (A, under Mat's hand-over) |
| What the class-token check skips | The home states the rule, not the scan | D-1666 |
| New test files and the five changed expectations | The homes' Tests, Gap and Kept rows; AC-52.6 follows from the Start row | D-1667 |
| How the fixture changes | The Kept row | D-1668 |
| The E2E runs and what each accepts | D-1612; the run book | D-1669 |
| Paths outside the `owns` list | The grouping's block against its list | D-1670 |
| The session's priority | The grouping says P3; the registry bands say P2 | D-1672 |
| When each MEU is ready for review | The split flag: MEU-177 and MEU-180 do not wait | D-1673 |

### Files Modified

| File | Action | Summary |
|---|---|---|
| `ui/src/renderer/src/features/downloader/DownloaderPage.tsx` (mixed) | modify | The slot moves into the form |
| `ui/src/renderer/src/components/queue/QueueToolbar.tsx` (CRLF) | modify | The root class and its comment |
| `ui/src/renderer/src/components/queue/QueueHeaderRow.tsx` (CRLF) | modify | The toolbar line in `leading`; `actions={null}` |
| `ui/src/renderer/src/styles.css` (CRLF) | modify | Two strip tokens in each theme block; `.queue-toolbar-strip`; the light `--color-error` |
| `ui/src/renderer/src/components/help/HelpCard.tsx` (LF) | modify | Three class words |
| `ui/src/renderer/src/lib/theme.ts` (LF) | modify | `BOOT_USER_WINS` |
| `ui/src/renderer/src/assets/help/*.webp` (14), `manifest.json` | regenerate | By `help:shots` (row 10) |
| `ui/tests/unit/fixtures/queue-slot-baseline.json` (CRLF) | modify | The `header` string, by `fixture-edit.py` |
| `ui/tests/unit/theme-text-and-boot.test.tsx` (LF) | `DECLARED_NEW` | AC-180.1, AC-180.2, AC-180.3, AC-180.5 and three guards |
| `ui/tests/unit/queue-toolbar-strip.test.ts` (LF) | `DECLARED_NEW` | AC-178.1 to AC-178.5 and one guard |
| `ui/tests/unit/downloader-page.behavior.test.ts` (mixed) | modify | One block (AC-177.1, AC-177.2) inserted after the line `  // MEU-172 Advanced affordance (Session 105): end` (:1714), between two marker comments |
| `ui/tests/e2e/downloader-add-status-position.test.ts` (LF) | `DECLARED_NEW` | AC-177.3, AC-177.4 |
| `ui/tests/e2e/queue-toolbar-start.test.ts` (LF) | `DECLARED_NEW` | AC-178.8 to AC-178.10 |
| `ui/tests/e2e/theme-boot-answer.test.ts` (LF) | `DECLARED_NEW` | AC-180.6 |
| `ui/tests/e2e/downloader-advanced-gap.test.ts` (LF) | modify | `measure()` and AC-159.5 (D-1667) |
| `ui/tests/e2e/download-queue.test.ts`, `convert-queue.test.ts` (LF) | modify | One AC-52.6 line each (D-1667) |
| `ui/tests/e2e/test-ids.ts` (CRLF) | modify | One constant appended |
| `docs/build-plan/11-page-layout.md`, `10-queue-card-ui.md`, `06-gui.md` (CRLF) | modify | One Delivered note each |

Read, never changed: every file in §Test pins; `ui/src/renderer/src/components/queue/QueueSelectionHeader.tsx`; `ui/src/renderer/src/lib/api.ts`; `ui/src/renderer/src/lib/boot-theme.ts`; `ui/tests/help-shots/stage.ts`; `ui/tests/e2e/electron-app.ts`; `tools/e2e_remote.py`; `tools/e2e_host/known-failures.json`.

### Project files

| File | Action |
|---|---|
| `docs/proposals/2026-11-28-queue-toolbar-strip-mockup.html` | Written at plan time; not changed by execution |
| `PLAN/baseline.ps1`, `session-gate.ps1`, `identity.py`, `eol-check.py`, `snapshot-commit.py`, `red-check.py`, `host-wait.py`, `load-run.py`, `issue-resolve.py`, `crlf.py` | `DECLARED_NEW`, copied from `docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/` (the newest adapted copies) with this plan's paths |
| `PLAN/row-check.py`, `remote-check.py`, `canon-edit.py` | `DECLARED_NEW`, in the shape of Session 105's, with this plan's subcommands |
| `PLAN/strip.json`, `strip-choice.txt`, `fixture-edit.py` | `DECLARED_NEW` |
| The three handoffs, the implementation review, `docs/execution/reflections/2026-11-28-queue-toolbar-and-theme-fixes-reflection.md` | `DECLARED_NEW` at closeout |
| `known-issues.yaml`, `known-issues.md`, `meu-status.yaml`, `meu-registry.md`, `docs/BUILD_PLAN.md`, the grouping's §6 row 108, `current-focus.md`, `docs/execution/metrics.md` | Through their tools, in rows 8 and 12, H1-3, H2-2 and H2-3 |

## Out of Scope

| Item | Kind | Deferred-to MEU | Basis |
|---|---|---|---|
| The Transcript page, `TranscriptToolbar` and `QueueHeaderFrame` | Kept | None | Mat: "transcript is already correct" |
| The toolbar's labels, `Pausing…` and its width, the palette's commands | Kept | None | 10 §Queue toolbar start, Kept row |
| The dark `--color-error` | Kept | None | 06 Light error row |
| The URL section's frame and the Advanced panel's surface | Kept | None | 11 §Downloader add status position, Panel row |
| A new test id for the status slot | Not chosen | None | D-1671 |
| Toolbar first inside the chip row (no own line) | Not chosen | None | D-1660 |
| `theme-probe.ts` changes | Not chosen | None | AC-180.6 writes its own seam in the shape of `settings.test.ts:50-60` |
| Session 107's files (runtime, Settings rows, app menu) | Other session | MEU-175, MEU-176, MEU-179 | Grouping D-1610 |
| The priority bands in `meu-status.yaml` | Not this plan's | None | D-1672 |
| A manual look at the app | Not used | None | Mat, 2026-11-16 ("This should be done with framework and scripts!") |

## BUILD_PLAN.md Audit

`docs/BUILD_PLAN.md` and `.agent/context/meu-registry.md` are rendered from `.agent/context/meu-status.yaml`. Row 8 sets MEU-177 to `ready_for_review`; row 12 sets MEU-178 and MEU-180 (D-1673); each with `tools/meu_status.py update` and a render. H2-2 sets all three to `approved` after the review. The check is `uv run python tools/meu_status.py render --check`. No count or description in `BUILD_PLAN.md` is edited by hand.

## Verification Plan

### 1. Baseline (row 0)

`baseline.ps1` prints `HEAD` (recorded, never compared with a pinned commit), `git status`, `git worktree list` and one host-load sample. It writes `baseline.sha`, `baseline-dirty.txt`, `baseline-dirty-hashes.json`, `baseline-scope.json` (each §Files Modified path, each "Read, never changed" path, each §Test pins path and each register file of §Project files to its SHA-256 or `absent`), `baseline-eol.json` and `baseline-pins.json`, and copies the scope files and the 15 help files to `R/baseline-copies/`. It checks the free names: `AC-177.`, `AC-178.`, `AC-180.`, `queue-toolbar-line`, `queue-toolbar-strip`, `--color-queue-strip`, `TOOLBAR_START` and `BOOT_USER_WINS` appear nowhere outside this plan folder, the proposal, the grouping and the three homes; D-1660 to D-1699 only in this plan folder. It finds every anchor of §Goal by text (the slot's two test ids, the options row's `quality-select`, the `add-advanced-toggle` `Disclosure`, `</form>`, the `ml-auto` root, `actions={<QueueToolbar`, the two theme blocks, the two `--color-error` lines, `.emphasis-frame`, the three `text-muted`, the success line of `attempt`, the MEU-172 end marker, the AC-52.6 lines, `form?.nextElementSibling`), each exactly once. It writes `strip.json` from §Strip candidates and `strip-choice.txt` (row 0's task). The tree is dirty at plan time with the 2026-11-28 triage, grouping and plan files, and at execution time with Session 107's work; all of it is recorded, not touched.

### 2. Order

All four Reds first (rows 1 to 4). Then MEU-177 and MEU-180 Green (rows 5 and 6), an interim mini-air run (row 7) and their canon (row 8); none of these reads `strip-choice.txt`. Then MEU-178 Green (row 9, which refuses `pending`), the retake (row 10, which waits for D-1665), the Green E2E run (row 11) and MEU-178's canon (row 12). A Red row changes no product file and passes when the named tests fail by assertion (`red-check.py` for Vitest, `remote-check.py red` for the remote run). Expectations do not change in Green: rows 1 to 4 record the hashes of the test files, the appended block, the fixture and `test-ids.ts`, and later rows check them with `row-check.py red-unchanged`.

### 3. Dev PC checks

- Vitest through pwsh with `Set-Location 'P:\av-kit\ui'`: `npm run test -- <files>`.
- `npm --prefix ui run typecheck`; `npm --prefix ui run lint`; `npm --prefix ui run build`.
- `npm --prefix ui run help:shots` only in row 10, only after D-1665 is ruled A, and only after `host-wait.py`.
- `row-check.py` subcommands: `red-record` (with `--failed N`, the exact count of failed tests in the Vitest receipt), `red-unchanged`, `appended-only`, `pins-unchanged`, `strip`, `error-token`, `gap-diff`, `ac52-diff`, `fixture`, `transcript-unchanged`, `ids-kept`, `fail-only` (with `--receipt`, `--failed N` and `--allow <id>`: the full-suite receipt names exactly N failed tests, each title starting with an allowed id; row 6), `help-images`, `snapshot-paths`, `scope`, `api-skip`, `canon`, `register`; `--selftest`. `eol-check.py` on every scope path.

### 4. Electron E2E (rows 4, 7 and 11)

Electron tests run only on mini-air, and `tools/e2e_remote.py run` runs the whole suite. No row checks a suite count (Session 105 D-1511). There are three runs (D-1669).

- **Snapshot.** `row-check.py snapshot-paths` lists every path that differs from `HEAD` outside `docs/` and `.agent/`, marks each path outside §Files Modified as `carried` (Session 107's uncommitted work, which the working tree's build needs), and refuses a path under `.agent/fleet/`. `snapshot-commit.py --out R/qtt-row<n>-snapshot.json` builds the commit and `--verify` binds it; it moves no ref, index or `HEAD`.
- **Run.** `tools/e2e_remote.py check`, then `run <commit>`. The row's evidence is the tool's last stdout line, `e2e-remote: <reason> exit=<n> run=<run-id> receipts=<folder>`, and that folder.
- **Red (row 4)**, when the three new specs, the three changed specs and the `test-ids.ts` block exist and no product file has changed. It passes only on `new-failures exit=40` where `remote-check.py red` finds, in `summary.json` and `host/report.json`, that the `new` titles start with exactly AC-177.3, AC-177.4, AC-178.8, AC-178.10, AC-180.6, AC-159.5 and AC-52.6 (both files), each failed by an `expect` assertion and not by a timeout or a launch error, and that AC-178.9 and AC-159.2 to AC-159.4 passed.
- **Interim (row 7)**, after rows 5 and 6. It passes on exit 0 or on `new-failures exit=40` where `remote-check.py interim` finds the `new` titles start with exactly AC-178.8, AC-178.10 and AC-52.6 (both files), and AC-177.3, AC-177.4, AC-159.2 to AC-159.5, AC-180.6, AC-171.7 to AC-171.9 and AC-172.7 to AC-172.9 passed.
- **Green (row 11)**, after row 10. Exit 0 is the only pass; `remote-check.py green` requires `new` to be empty and every AC title above, AC-178.9, AC-155.12 and AC-155.15 to be `passed`.
- `host-busy` (22) and `host-locked` (23) mean wait and run again; never a pass. `build-stale` (27) is recorded and not retried in the session. After `poll-timeout` (30) the lock is kept: `collect <run-id>` or `release <run-id>`.

### Session gate (H1-2)

`session-gate.ps1`, fail-fast, later steps printed `not_run`, last line `session-gate: all steps exit 0`:

| Stage | Steps |
|---|---|
| Identity | `identity.py` before and after (`tested_state`) |
| Static | `ui-types`, `ui-lint`, `task-contract`, `scope-paths`, `line-endings`, `home-path` (`tools/check_home_path.py`), `pins-unchanged`, `red-unchanged`, `appended-only`, `strip`, `error-token`, `gap-diff`, `ac52-diff`, `fixture`, `transcript-unchanged`, `ids-kept`, `help-images`, `canon`, `register`, the script selftests, `ruff format --check` and `ruff check` on this plan folder's Python |
| Targeted | Vitest on the two new unit files, `downloader-page.behavior.test.ts`, `queue-card-slots.test.tsx` and the §Test pins unit files |
| Fresh full | `ui-tests`, `ui-build`, `state-render`, `issues-render`, and `e2e-remote`: row 11's run folder holds exit 0 for a snapshot that `--verify` still binds (a changed snapshot path runs row 11 again, once) |
| Skipped, with reason | pytest, the `mcp-server` tests and the OpenAPI check: no file they read changes. The dev PC's `test:e2e`: D-1612 puts Electron E2E on mini-air |

No step excuses a failing test by name.

## Stop Conditions

| ID | Condition | Action |
|---|---|---|
| S1 | A `graphify-out` graph appears | Re-decide the context tool |
| S2 | Row 0 finds a free name taken, or an anchor of §Goal missing or doubled | Stop and bring the receipt to Mat. A moved line is not a stop |
| S3 | A Red receipt fails its check, or a Green row needs a changed expectation | Fix the test setup; never edit an expectation in Green |
| S4 | A path outside this plan's scope and `baseline-dirty.txt` changes, or a scope path changes by another hand | Stop and re-baseline with Mat. Never commit, stash or revert another session's work |
| S5 | An existing test fails after a Green | Rerun it alone once. If it fails again, stop: a question for Mat, not a fix to the test |
| S6 | Codex is unavailable or the ledger refuses | Mat |
| S7 | `e2e_remote.py` exits 22 or 23 | Wait and run again; after three tries, Mat |
| S8 | `e2e_remote.py` exits 27, 30 or any code below 40 that is not 0, 22 or 23 | Record it. 27 is not retried in the session; after 30, `collect` or `release`. Then Mat |
| S9 | A run ends outside its pass condition in §Verification Plan 4 | A finding. Never edit `tools/e2e_host/known-failures.json`, never edit the failing test, never retry to green. A failure in a kept theme test is first checked against `E2E-TRANSCRIPT-SEAM-RELOAD-FLAKE` and the D-1516 waits, and recorded |
| S10 | Mat answers D-1661 with "no strip" | Stop before row 9. MEU-178's Strip row then has no colour to build: a plan amendment. Rows 0 to 8 stand |
| S11 | Mat names a different candidate after row 9 | Change `strip-choice.txt` and the four values, then run rows 9 to 11 again. No test changes |
| S12 | A help image is over 150 KB, or the privacy test fails after the retake | Stop; never hand-edit an image or the manifest |
| S13 | `canon-edit.py` cannot find a target text exactly once (Session 107 rewrote a line of 06) | Re-read, record an execution decision with the new target, never widen the edit |
| S14 | D-1665 is still open when row 10 is reached | Row 10 is `[B]` (c) human decision, follow-up D-1665; rows 11, 12 and H1 wait. Never run `help:shots` on the dev PC without Mat's word |

## Decision Log

> [!NOTE]
> D-1661 (A, Mat's go 'execute session 108') and D-1665 (A, under the hand-over) were recorded at row 0 on 2026-11-28. D-1660 and D-1662 to D-1673 are autonomous, made under Mat's hand-over (USER_EXPLICIT 2026-11-18: 'make the decisions always the recommenations'). Each brief keeps a do-nothing option. The M items:
>
> - **M-1 clear.** No push, tag or release.
> - **M-2 clear.** No user data or secret is read; every Electron launch uses scratch app data.
> - **M-3.** D-1662 reuses D-1501's 1.05 step for a second surface; handed to the agent.
> - **M-4 clear.** No API, IPC, preload, OpenAPI, setting or MCP change.
> - **M-5.** D-1661 is the strip colour, which triage D-1604 made Mat's; his go recorded A at row 0. D-1660 (layout) and D-1663 (a visible red) choose user-visible things; handed to the agent.
> - **M-6.** D-1665 (the grouping's dev-PC fallback against this session's no-Electron rule) was recorded A at row 0 under the hand-over, for row 10 only. D-1670 (the `owns` list against the block) and D-1672 (P3 against P2) are handed to the agent.
> - **M-7.** Five existing expectations change (D-1667): the gap test's `measure()` and AC-159.5, AC-52.6 in two files, and the AC-55.2 fixture. Each follows from a Human-approved row or a home row that names the change; handed to the agent and named here for the reviewer.
> - **M-8.** None now. "No strip" on D-1661 would be one (S10).
> - **M-10.** Starting execution is Mat's (`plan_to_exec_gate: human`).
> - **M-11 clear.** Nothing is skipped or waived; the dev PC's Electron run is replaced by the mini-air run that D-1612 rules.
>
> Carried from the grouping §8 and not restated: D-1609 (the D-103 scoping review), D-1610 (two sessions, 107 then 108), D-1611 (Mat's words amend D-1098 amendment A1; AC-155.15 stays), D-1612 (E2E on mini-air). D-1200, D-1543 and D-1544 stay open and are not this session's. Triage D-1603, D-1604 and D-1606 to D-1608 are read from `known-issues.yaml`. Execution decisions take D-1680 to D-1699.

```yaml
decision_log:
  - id: D-1660
    stage: planning
    question: "Does the toolbar come first inside the queue header's row, or on a line of its own before the chips?"
    resolution: autonomous
    class: product-preference
    mandatory: [M-5]
    chosen: "A: a line of its own. QueueHeaderRow passes the toolbar, wrapped in a full-basis strip element (queue-toolbar-line), as the first part of leading, then the selection header; actions is null; the toolbar root loses ml-auto (TOOLBAR_START, TOOLBAR_LINE)."
    source_tag: Local Canon
    precedents:
      - "docs/build-plan/10-queue-card-ui.md §Queue toolbar start, Fixed x row: 'The toolbar comes first in the header or on a line of its own before the chips; the plan chooses which.'"
      - "ui/src/renderer/src/features/transcript/TranscriptToolbar.tsx:49 — the Transcript toolbar starts its line"
      - "C:/Temp/av-kit/2026-11-28-plans/s108/probe.txt — Session 88 RULE-1 probe at 1280 x 800 and 700 x 650"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) its own line; (B) first item of the same row; (C) CSS order on the existing element; (D) keep things as they are (right end). Mat asked for the controls to 'stand out as line'. In the probe at 1280 x 800, B puts the selection checkbox at x 723 after the toolbar, between the controls and the chips, and its strip covers only the toolbar box; A keeps the checkbox at the row's start and gives the strip the full width. C would show one order and tab another. Both A and B keep Clear finished's x fixed (spread 0.00 px). Weakness of A: the header grows by about 40 px at 1280 x 800. D does not do what Mat asked. Two-way: one element and one prop."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1662
    stage: planning
    question: "What are the strip tokens called, how do components use them, and which floors does the unit test hold?"
    resolution: autonomous
    class: governance-value
    mandatory: [M-3]
    chosen: "A: two tokens, --color-queue-strip and --color-queue-strip-edge, as plain hex in both theme blocks; one class, .queue-toolbar-strip, after .emphasis-frame, as the only use; floors 4.5:1 for the label on the strip and on a hovered control, 3.0:1 for the edge, 1.05:1 for the step (STRIP_TOKENS, STRIP_RULE, STRIP_FLOORS)."
    source_tag: Local Canon
    precedents:
      - "docs/build-plan/10-queue-card-ui.md §Queue toolbar start, Strip row: text and icons 4.5:1, edge 3:1, from theme tokens"
      - "D-1501 (Session 105): two tokens, one class, the same floors and the 1.05 step"
      - "ui/tests/unit/entry-emphasis.test.ts AC-171.4: --color-emphasis is named only in the theme blocks and .emphasis-frame"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) two new tokens and one class; (B) reuse the emphasis tokens through .emphasis-frame or a second rule naming them; (C) keep things as they are (Tailwind utilities at the call site). B breaks AC-171.4, a kept pin, and ties the strip to the URL frame so a later change to one changes both. C writes colour classes in a component. A with copied values costs four hex values and lets Mat pick a different strip later. Weakness: if A is chosen the same values live in two token pairs. Two-way."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1663
    stage: planning
    question: "Which red does the light --color-error move to?"
    resolution: autonomous
    class: product-preference
    mandatory: [M-5]
    chosen: "A: #b91c1c, already the light --color-error-fill and --color-error-hover; 5.99 on --color-bg, 6.47 on --color-surface-0, 5.49 on --color-emphasis, 5.03 on a hovered menu item. Dark #ff5555 unchanged."
    source_tag: Local Canon
    precedents:
      - "docs/build-plan/06-gui.md §Theme text and boot, Light error row"
      - "C:/Temp/av-kit/2026-11-28-plans/s108/plan-contrast.txt — the light --color-error section"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) #b91c1c; (B) #c81e1e, closer to today's hue but 4.46 on a hovered menu item; (C) #991b1b, the light Failed colour, which would make error text and the Failed chip one colour; (D) keep things as they are (4.47 on the page, below AA). A adds no new value to the palette and clears every ground with margin. Weakness: a slightly darker red. Two-way: one value."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1664
    stage: planning
    question: "How does the boot hook know the user changed the theme before its answer arrived?"
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "A: inside the effect, record the document theme at start and listen for THEME_CHANGED_EVENT until finish; apply a successful answer only if no event came and the theme still equals the recorded one (BOOT_USER_WINS)."
    source_tag: Local Canon
    precedents:
      - "docs/build-plan/06-gui.md §Theme text and boot, Boot answer row (triage D-1608)"
      - "ui/src/renderer/src/lib/theme.ts:54-75 — applyDocumentTheme dispatches THEME_CHANGED_EVENT; :139-140 the success branch"
      - "D-1515, D-1516 (Session 105): the late answer turned an E2E page dark"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) the event plus the snapshot, local to the effect; (B) a module-level 'user changed' flag set by applyDocumentTheme callers; (C) stop setting settled on FETCH_FAILED (revert to waiting), which brings back the blank start D-1515 described; (D) keep things as they are. The event already exists and covers the Settings path; the snapshot also covers a change made without the helper. B leaks state across mounts and tests. Weakness: a theme applied by another boot path during the window counts as a user change; none exists today (boot-theme.ts runs before render). Two-way: one function."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1666
    stage: planning
    question: "What does the class-token check scan and skip?"
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "A: every .ts and .tsx file under ui/src/renderer/src; words matching (text|bg|border)-NAME with an optional /ALPHA; a word is flagged when --color-NAME is absent from styles.css; skipped are words inside a data-testid or id literal, Tailwind palette shades (a hue word, then 50 to 950) and the non-colour keywords (text-xs to text-9xl, text-left/center/right/justify, text-ellipsis, text-clip, text-wrap, text-nowrap, text-balance, text-pretty, bg-none, bg-transparent, bg-current, bg-inherit, border-0/2/4/8, border-x/y/t/r/b/l, border-solid/dashed/dotted/double/none/collapse/separate, text-transparent, text-current, text-inherit, bg-fixed/local/scroll, bg-clip-*, bg-origin-*, bg-repeat*, bg-no-repeat, bg-cover, bg-contain, bg-center and the other bg position words)."
    source_tag: Local Canon
    precedents:
      - "docs/build-plan/06-gui.md §Theme text and boot, Muted text row"
      - "C:/Temp/av-kit/2026-11-28-plans/s108/class-token-scan.py and plan-class-token-scan.txt — the same scan flags exactly the three HelpCard words"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) the scan above; (B) read Tailwind's build output for unknown classes, which Tailwind does not report; (C) keep things as they are (no check). The plan-time scan ran on the whole renderer and flagged only the three known words, so A has no false positives today. Weakness: a class built by string concatenation is not seen. Two-way."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1667
    stage: planning
    question: "Which test files are new, and which existing expectations change and why?"
    resolution: autonomous
    class: technical
    mandatory: [M-7]
    chosen: "A: new unit files theme-text-and-boot.test.tsx and queue-toolbar-strip.test.ts, one appended block in downloader-page.behavior.test.ts, new E2E specs downloader-add-status-position, queue-toolbar-start and theme-boot-answer; five changed expectations, each with its reason: the gap test's measure() slot lookup and AC-159.5's position lines (the slot moved), AC-52.6 in download-queue and convert-queue (toolbar above the selection), and the AC-55.2 fixture's header (D-1668)."
    source_tag: Local Canon
    precedents:
      - "docs/build-plan/11-page-layout.md §Downloader add status position, Gap row: 'the gap test's expected order and distances change only where the move changes them, each with its reason'"
      - "docs/build-plan/10-queue-card-ui.md §Queue toolbar start, Kept row: 'The slot fixture's root class changes with its reason'"
      - "docs/build-plan/10-queue-card-ui.md §Queue toolbar start, Start row (Human-approved, Mat 2026-11-28; D-1611)"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) the set above; (B) leave AC-52.6 as written and keep the toolbar below the selection at 700 px, which contradicts Mat's ruling at every width; (C) keep things as they are (no move). AC-52.6's line asserts the old right-end layout's wrap; every left-start layout puts the toolbar above (probe: top 61 against 126). The test's other checks (the pause click, the live chip) stay. Weakness: two files outside the homes' named list change one line each; row-check.py ac52-diff binds them to that line. Two-way."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1668
    stage: planning
    question: "How does the AC-55.2 fixture change?"
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "A: at Red, fixture-edit.py rewrites the header string by bytes (the toolbar root, found exactly once, moved first inside the line wrapper, without ml-auto) and records the result; red-unchanged binds it."
    source_tag: Local Canon
    precedents:
      - "ui/tests/unit/queue-card-slots.test.tsx:153 AC-55.2; ui/tests/unit/fixtures/queue-slot-baseline.json"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) a scripted edit at Red; (B) regenerate the fixture from the Green render, which makes the test pass by construction; (C) keep things as they are, which leaves AC-55.2 failing. A fixes the expectation before the code, so the Green has to meet it. Two-way."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1669
    stage: planning
    question: "How many mini-air runs, and what does each accept?"
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "A: three runs from snapshots: Red (row 4), interim after MEU-177 and MEU-180 (row 7, accepting only the MEU-178 titles and AC-52.6 as new failures), Green (row 11, exit 0)."
    source_tag: Local Canon
    precedents:
      - "Grouping D-1612; .agent/docs/e2e-remote-host.md"
      - "Grouping Session 108 split flag: 'MEU-177 and MEU-180 do not wait for the colour choice'"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) three runs; (B) two runs (Red, Green), which leaves MEU-177 and MEU-180 unproven in Electron until the colour is chosen; (C) keep things as they are (Session 105's two runs). The interim run lets MEU-177 reach review without the strip. Weakness: one more whole-suite run. Two-way."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1670
    stage: planning
    question: "May the plan change test files and the id registry that the owns list does not name?"
    resolution: autonomous
    class: source-conflict
    mandatory: [M-6]
    chosen: "A: yes, the paths listed under Lane Ownership, each named with its reason."
    source_tag: Local Canon
    precedents:
      - "Grouping Session 108 block, Layer / files: 'Tests: the contrast test …, the Downloader and queue Vitest files, ui/tests/e2e/downloader-advanced-gap.test.ts …'"
      - "D-1509 (Session 105): the same choice"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) change the named paths; (B) change only listed paths, which leaves every Tests row undone; (C) keep things as they are and stop for a corrected list. The block names the tests; the list leaves them out. The tiers keep sessions apart. Two-way."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1671
    stage: planning
    question: "What moves with the status slot, and does it get a test id?"
    resolution: autonomous
    class: product-preference
    mandatory: []
    chosen: "A: the whole slot block moves unchanged to between the options row and the Disclosure; no new id; tests find it as the parent of add-status."
    source_tag: Human-approved
    precedents:
      - "docs/build-plan/11-page-layout.md §Downloader add status position, Place and Kept rows"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) move the block unchanged; (B) move only the two paragraphs into the options row; (C) keep things as they are. B would put text-error inside a row next to the selects and change the hide-when-empty rule. A keeps STATUS_SLOT. Two-way."
    human_message_reference: "Mat, 2026-11-28: 'the progress message needs to be above the Advanced button'"
  - id: D-1672
    stage: planning
    question: "The grouping gives Session 108 P3; meu-status.yaml has P2 for MEU-177, MEU-178 and MEU-180. Which does the plan use?"
    resolution: autonomous
    class: technical
    mandatory: [M-6]
    chosen: "A: the session runs as the grouping's P3; the registry bands are not edited by this plan and the discrepancy is reported."
    source_tag: Local Canon
    precedents:
      - "C:/Temp/av-kit/2026-11-28-plans/s108/plan-meu-get-MEU-177.txt, -178, -180 (band P2)"
      - "Grouping §6 row 108 (P3)"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) report, do not edit; (B) set the bands to P3 in row 8; (C) keep things as they are silently. The priority does not change any row; the register is the triage owner's. Two-way."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1673
    stage: planning
    question: "When does each MEU reach ready_for_review?"
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "A: MEU-177 in row 8 after the interim run; MEU-178 and MEU-180 in row 12, because MEU-180's Help images row is proved by the one retake that follows MEU-178. MEU-180's code, tests, canon and issues land in rows 2, 6 and 8 without waiting."
    source_tag: Local Canon
    precedents:
      - "docs/build-plan/06-gui.md §Theme text and boot, Help images row"
      - "Grouping Session 108 split flag"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) as above; (B) two retakes, one after MEU-180 and one after MEU-178, which doubles the dev-PC Electron launches D-1665 asks about; (C) keep things as they are (all three at the end). Two-way."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1661
    stage: planning
    question: "Which colour is the queue toolbar's strip?"
    resolution: human
    class: product-preference
    mandatory: [M-5]
    chosen: "A emphasis band"
    recommendation: "A: the emphasis band. Dark #323d4a with edge #5e93a3; light #e8edf2 with edge #427c90. A go without a named candidate means A."
    options: ["A emphasis band", "B raised band", "C accent band", "D no strip (needs a plan amendment, S10)"]
    source_tag: Human-approved
    precedents:
      - "triage D-1604 made the colour Mat's; D-1500 (Mat chose the emphasis colour from a mockup)"
    research: {engine: none, sources: []}
    reasoning: "Mat's to choose (triage D-1604). The proposal measured each candidate in dark and light; A, the same quiet blue-grey as the URL section, meets every floor and matches the emphasis surface Mat chose in D-1500. His go named no candidate, which the brief reads as A."
    human_message_reference: "Mat, 2026-11-28: 'execute session 108' (a go without a named candidate; the plan reads it as A)"
  - id: D-1665
    stage: planning
    question: "Where are the Downloader and Convert help images retaken?"
    resolution: autonomous
    class: source-conflict
    mandatory: [M-6]
    chosen: "A dev PC by script, once, in row 10 after host-wait.py"
    recommendation: "A: on the dev PC, by script, once, in row 10 after host-wait.py, as Session 105 did (D-1506). It needs Mat's explicit lift of this session's no-Electron-on-this-PC rule for that one row."
    options: ["A dev PC by script, once", "B add a help-shots route to tools/e2e_remote.py first (a tools change outside this lane)", "C keep the old images (breaks the Human-approved Help images row)"]
    source_tag: Local Canon
    precedents:
      - "Grouping Session 108 Cloud/local: 'E2E and the help image retake on mini-air if the run book allows the retake there, else on the dev PC by script'"
      - "tools/e2e_remote.py --help: check, run, collect, release, summarize; no help-shots route"
      - "D-1506 (Session 105)"
    reasoning: "Handed to the agent: the standing hand-over takes the recommendation. Options: (A) the dev PC by script, once, after host-wait.py; (B) a help-shots route in tools/e2e_remote.py first, outside this lane; (C) keep things as they are (the old images), which breaks the Help images row. Two-way: the images can be retaken again."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations' (standing hand-over), with 'execute session 108' (2026-11-28)"
  - id: D-1680
    stage: execution
    question: "Row 2: the CLASS_TOKEN_CHECK scan of AC-180.2 meets text-white and bg-black/50 in the renderer. D-1666's text names only transparent, current and inherit as words without a token. Fail the scan on white and black, or skip them as the plan-time scan class-token-scan.py does?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: skip white and black with transparent, current and inherit, as the plan-time scan that D-1666 cites does. Tailwind defines both as built-in colours, not theme tokens; the scan still flags text-muted and bg-nothing and passes text-fg-muted, bg-accent/12 and text-xs."
    source_tag: Local Canon
    precedents:
      - "D-1666 and the plan-time scan class-token-scan.py it cites"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. B, failing on white and black, would force product changes outside this plan's scope (text-white and bg-black/50 are used on purpose) and is the do-nothing-to-the-scan option's opposite; C, stopping for Mat, holds a check-wording question that has one clear answer."
    human_message_reference: null
  - id: D-1681
    stage: execution
    question: "Row 5: eol-check.py refuses the slot lines moved inside DownloaderPage.tsx (mixed endings), because it treats them as inserted lines that must match the line before them. Change the move, or teach the check that a moved line keeps its own row-0 ending?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: eol-check.py accepts a line whose bytes, ending included, appear in the row-0 copy of the same file (a moved line keeps its own ending, as plan :36 asks); two selftest cases added, 26 of 26 pass, ruff clean. The product edit is unchanged."
    source_tag: Local Canon
    precedents:
      - "Plan :36: in a mixed file each line keeps its own ending"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. B, rewriting the moved lines to the neighbour's ending, would change bytes the plan says must keep their own; C, stopping, holds a defect in this session's own checker."
    human_message_reference: null
  - id: D-1682
    stage: execution
    question: "Row 6: the cell exits on the full Vitest suite's non-zero code before row-check.py fail-only reads the receipt, so the cell can never pass while the six MEU-178 Reds fail by design. Stop, or run fail-only on the same receipt?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: run the cell's fail-only command, unchanged, by hand on the same receipt (qtt-row6-full.txt, 6 failed, 1836 passed): exactly AC-178.1 to AC-178.5 and AC-55.2 failed, 0 problems (R/qtt-row6-fail-only.txt). The note in row 6 says so. Any later cell with the same early exit is handled the same way and noted."
    source_tag: Local Canon
    precedents:
      - "The cell's own stated pass condition: the only failures may be the six MEU-178 Reds"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The cell's text and its command disagree; the text states the intent and fail-only is the check it names. B, stopping, would hold a clerical defect in the cell."
    human_message_reference: null
  - id: D-1683
    stage: execution
    question: "Row 8 runs with the E2E rows 4 and 7 blocked (B-4, B-7, the mini-air's Node 24.21.0). Set MEU-177 to ready_for_review and resolve all four issues as the cell says, or hold what the unrun Electron ACs prove?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: as in Session 107 (B-6, B-9, approved at review): MEU-177 stays pending (AC-177.3 to AC-177.5 unrun); DOWNLOADER-ADD-STATUS-BELOW-ADVANCED (AC-177.3, AC-177.4) and BOOT-THEME-LATE-ANSWER-OVERRIDES (AC-180.6) stay open; HELPCARD-TEXT-MUTED-NO-TOKEN (AC-180.1, AC-180.2) and LIGHT-ERROR-TEXT-BELOW-AA (AC-180.3, AC-180.4) resolve, because unit tests and checks prove each fix in full. The canon notes for 11 and 06 are written; the two held issues and MEU-177's status follow when rows 4, 7 and 11 run on a host with Node 26.13.0."
    source_tag: Local Canon
    precedents:
      - "Session 107 B-6 and B-9: MEU-176 and MEU-179 stayed pending, their issues open"
      - "D-1673: MEU-177 waits for the interim run"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. B, resolving all four, would close issues whose fix no run has shown in the app; C, resolving none, would hold two fixes that need no Electron run; D, stopping, holds a choice the precedent settles."
    human_message_reference: null
  - id: D-1684
    stage: execution
    question: "Rows 4 and 7 are blocked (B-4, B-7): the mini-air's Node is 24.21.0 and the E2E host check exits 25 (node-version). Mat named DELL-7020 as the E2E host. Run rows 4, 7 and 11 there, and how?"
    resolution: human
    class: two-way
    mandatory: []
    chosen: "A: rows 4, 7 and 11 run on DELL-7020 with AVKIT_E2E_HOST_CONFIG=~/.config/av-kit/e2e-host-dell-7020.json (label dell-7020, user liz, root C:\\avkit-e2e). A portable Node 26.13.0 (SHA-256 checked against nodejs.org SHASUMS256) and the mini-air's ffmpeg 9.0.2 essentials build live under C:\\avkit-e2e\\tools; the fleet Node 24.21.0 is untouched. The task \\avkit\\avkit-e2e is registered as on the mini-air (Interactive, Limited, PT2H, IgnoreNew). known-failures.json has no gated entries for dell-7020, so its two mini-air clipboard specs run in the main stage. The cells' commands are unchanged; the mini-air receipts that B-4 and B-7 cite keep -miniair names. The host check passed (R/qtt-dell-check-1.json, exit 0). This amends D-1612 (E2E on the mini-air) for this session only."
    source_tag: Human-approved
    precedents:
      - "D-1612: the E2E host is the mini-air"
      - "B-4 and B-7: the mini-air check exits 25"
    research: {engine: none, sources: []}
    reasoning: "Mat named the host. A portable Node under the av-kit root meets AC-51's Node 26.13.0 without touching the fleet install; the same ffmpeg build keeps media specs comparable with the mini-air."
    human_message_reference: "Mat 2026-11-28: 'use DELL-7020 fleet member to run E2E testing'"
  - id: D-1685
    stage: execution
    question: "Row 4's Red on DELL-7020 (run r20261129T002507Z-6b2b7d6) ends new-failures exit=40 with every planned Red failed by an expect and every guard passed, but remote-check red finds 19 problems in 8 more new rows, all in files this plan does not touch: 6 clipboard specs skipped (known-failures.json gates them for the mini-air label only, so AVKIT_E2E_CLIPBOARD_GATED is never set on dell-7020) and 2 capture-picker specs failed (the framework-dependent net8.0-windows picker stub exits 0x80008083; DELL-7020 has no .NET runtime). S9 makes this a finding and forbids editing known-failures.json or retrying to green. Accept the Red, change the host, or stop?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: accept row 4's Red on its evidence: AC-177.3, AC-177.4, AC-178.8 (8 rows), AC-178.10 (4), AC-180.6, AC-159.5 and AC-52.6 (both files) failed by an expect; AC-178.9 passed 4 times and AC-159.2 to AC-159.4 once each (R/qtt-row4-remote-check.txt). The 8 host rows are a finding (E2E-HOST-DELL-7020 parity: a gated entry for the dell-7020 label and the .NET 8 Desktop Runtime), carried to the handoff for Mat; this session neither edits known-failures.json nor installs a runtime on DELL-7020. Rows 7 and 11 run on DELL-7020 under the same rule: their pass condition holds when the only rows outside it are these same 8 host rows, each with the same status as here, and remote-check's other lines pass."
    source_tag: Local Canon
    precedents:
      - "S9: a finding; never edit known-failures.json, never edit the failing test, never retry to green"
      - "D-1684: E2E on DELL-7020"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The rows the plan checks all behave as planned; the extra rows come from the host and from files outside the diff, and repeat in every DELL-7020 run. B, installing .NET 8 machine-wide on DELL-7020, changes a fleet machine beyond D-1684 and still leaves the 6 clipboard rows, which only a known-failures.json edit (S9) can gate. C, moving back to the mini-air, needs a Node change there that D-1684 avoided. D, stopping, holds the session on a finding S9 classes as recordable."
    human_message_reference: null
  - id: D-1686
    stage: execution
    question: "D-1683 held DOWNLOADER-ADD-STATUS-BELOW-ADVANCED, BOOT-THEME-LATE-ANSWER-OVERRIDES and MEU-177 at row 8 until rows 4 and 7 ran. Both have now run on DELL-7020 (D-1684) and pass under D-1685: row 7's interim run r20261129T004250Z-4c82d19 passed AC-177.3, AC-177.4, AC-159.2 to AC-159.5 and AC-180.6. Finish row 8's held part now, or wait for row 11?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: finish it now, as row 8's cell orders after the interim run (D-1673): issue-resolve.py resolves the two issues (R/issue-resolve-set-row8b.json, guarded by the qtt-issues.sha256 that row 8 recorded), the register is rendered and its new hash recorded for row 12, MEU-177 goes to ready_for_review, and canon-edit.py's 11 and 06 notes are rewritten in place to the outcome (heading 'Delivered (Session 108).', the Electron proof named with its host), so row-check canon still applies them to the row-0 before-copies. row-check.py register --part 177-180 checks all four row 8 issues again. MEU-180 waits for row 12 with MEU-178, as planned."
    source_tag: Local Canon
    precedents:
      - "D-1673: MEU-177 waits for the interim run"
      - "D-1683: the two issues and MEU-177 wait for their Electron ACs"
      - "D-1685: the DELL-7020 pass rule"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The interim run is the proof D-1673 and D-1683 named. B, waiting for row 11, delays a step the plan places at row 8 and changes nothing row 11 checks; C, leaving the notes saying the E2E has not run, would leave canon false."
    human_message_reference: null
  - id: D-1687
    stage: execution
    question: "canon-edit.py's 10 note was written at row 8 while the E2E rows were blocked; it says the Electron E2E has not run, cites B-4, B-7 and B-11, and keeps QUEUE-TOOLBAR-RIGHT-ALIGNED open and MEU-178 pending. Rows 4 and 11 have now run on DELL-7020 (D-1684) and pass under D-1685. Row 12 re-reads the note before --part 178. Rewrite the note to the outcome, or run it as written?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: rewrite NOTE_10 in place before row 12 runs, as D-1686 did for the 11 and 06 notes: heading 'Delivered (Session 108).'; AC-178.8 and AC-178.10 failed by an expect before the move (row 4, run r20261129T002507Z-6b2b7d6) and pass after it (row 11, run r20261129T005550Z-9094ca3), and the guard AC-178.9 passed in both, on DELL-7020; QUEUE-TOOLBAR-RIGHT-ALIGNED resolved and MEU-178 ready_for_review. Its first three bullets (D-1660 to D-1662, Mat's words, AC-52.6 and the fixture) are unchanged. The edit's old text, the 10 file's anchor, is unchanged, so S13 holds."
    source_tag: Local Canon
    precedents:
      - "D-1686: the 11 and 06 notes rewritten to their outcome"
      - "D-1685: the DELL-7020 pass rule"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. B, running the note as written, would write canon that contradicts the row 11 run and the register. C, a second note after the first, leaves the false line in the file."
    human_message_reference: null
  - id: D-1688
    stage: execution
    question: "H1-2's gate step e2e-remote runs remote-check.py green on row 11's receipts; on DELL-7020 that ends 2 problems (exit 40, new not empty) from the 8 host rows D-1685 accepted for row 11, so the fail-fast gate stops there and snapshot-bound and identity-after never run. How does the gate apply D-1685?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: a new plan script, host-parity.py, is the e2e-remote step: it runs remote-check.py green unchanged and prints its lines, then passes only when green has no problem, or when its only problems are the exit-40 and new-not-empty lines, the baseline (row 4's run) ended new-failures exit=40 on the same host label, every new row is a new row of the baseline with the same status and the same report status, result and first error message, and no new row's file is a snapshot path. It names no test. Its --selftest (9 fixtures, one per refusal) is a gate step; ruff and the line-endings check cover it. On the real runs it passes with 0 problems on 8 rows."
    source_tag: Local Canon
    precedents:
      - "D-1685: the DELL-7020 pass rule for rows 7 and 11"
      - "the gate's 'no step excuses a failing test by name'"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The gate re-checks row 11, which D-1685 already passed; the rule has to run in the gate, not be read around it. B, a list of the 8 titles in the gate, excuses tests by name, which the gate forbids. C, letting the gate stop at e2e-remote, leaves snapshot-bound and identity-after unrun and no gate record for the handoffs. D, editing remote-check.py's green, changes a check rows 4 to 11 already used."
    human_message_reference: null
  - id: D-1689
    stage: execution
    question: "H1-2's gate, run 2, stopped at fixture-edit-selftest (exit 1): its run() cases copied the live fixture into both temp folders and its last check compared the live fixture with the row-0 bytes. Row 3 edited the live fixture (D-1668), so after Red the temp 'row-0' copy held the edited bytes, every run() case was refused, and the selftest crashed reading a record it never wrote. Run 1 had stopped earlier, at home-path, on D-1684's text naming the host config by its full home path. How are the two fixed?"
    resolution: autonomous
    class: two-way
    mandatory: []
    chosen: "A: fixture-edit.py's selftest writes the row-0 bytes (source_bytes(), the R/baseline-copies copy) into both temp folders, and its last check compares the live fixture with the bytes it held when the selftest started; the unused shutil import goes. transform(), run(), --out and --check are unchanged; the selftest passes 0 failures, ruff clean, 0 CR. D-1684's text names the host config as ~/.config/av-kit/e2e-host-dell-7020.json; check_home_path ok. The gate runs again from the start."
    source_tag: Local Canon
    precedents:
      - "D-1668: row 3 edits the live fixture and records it"
      - "the plan's 'write no home path'"
    research: {engine: none, sources: []}
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The selftest's own comment says run() works only from the row-0 bytes; it read the live file, which equals the row-0 bytes only before row 3, so the cases tested nothing a Red-era tree can hold. Seeding from source_bytes() tests the same refusals the script makes at row 3. B, dropping the selftest from the gate, removes a check the plan lists. C, restoring the live fixture to run it, undoes the Red."
    human_message_reference: null
open_decisions: []
```

Expert pass: inline, not independent.

### D-1661: Which colour is the queue toolbar's strip?

**I recommend A: the emphasis band — the same quiet blue-grey surface and teal edge as the URL section above it.** It adds no new colour, its edge stays above 4:1 in both themes (4.19 dark, 4.30 light), and its labels read at 10.36 dark and 12.42 light. It can fail in one way: in the light theme the step from the page is small (1.09), so the edge does most of the work. Changing the choice later means changing four values; no test changes.

- B: the raised band — the menu surface with a slate edge. The clearest dark step (1.56), but the thinnest dark edge (3.03), and in light it is a white strip on a near-white page (1.08).
- C: the accent band — the accent as the edge. The strongest edge (10.29 dark, 6.73 light) and the loudest; a cyan outline next to cyan buttons reads as "selected".
- D: no strip — the controls move to the left with no background. It drops the background you asked for, so it needs the plan changed (S10); MEU-177 and MEU-180 are not affected.

If you say go without naming a candidate, the work starts on A.

Refs: `docs/proposals/2026-11-28-queue-toolbar-strip-mockup.html`; 10 §Queue toolbar start, Strip and Proposal rows; `C:/Temp/av-kit/2026-11-28-plans/s108/plan-contrast.txt`; triage D-1604; G26, G32; M-5.

### D-1665: Where are the Downloader and Convert help images retaken?

The toolbar move changes the Downloader and Convert help images, so the home asks for them to be taken again by script. The grouping says "on mini-air if the run book allows the retake there, else on the dev PC by script". The run book's tool runs only the E2E suite and copies back only results and logs, so it cannot. This session's own rule says never start Electron on this PC.

**I recommend A: let row 10 run the help-image script on this PC once**, after the load check, with scratch app data, as Session 105 did. It needs your explicit word lifting the no-Electron rule for that one row.

- B: first add a help-shots route to `tools/e2e_remote.py` and its host scripts, then retake on mini-air. That is a tools change outside this session's files, with its own tests and review.
- C: keep the old images. The help would show the toolbar at the right while the app shows it at the left; that breaks the Help images row.

Recorded 2026-11-28 at row 0: A, under the standing hand-over with 'execute session 108'. Row 10 runs the script once, after host-wait.py.

Refs: grouping Session 108 Cloud/local; `.agent/docs/e2e-remote-host.md`; D-1506; 06 §Help quick start (residual), Images and Drift rows; M-6.

### D-1660 and D-1662 to D-1673

Recorded above as autonomous. In plain words: the controls get a line of their own at the top of the queue header, so the checkbox and chips stay together below (D-1660); the strip is two new colour values and one class, with measured floors (D-1662); the light error red becomes `#b91c1c`, a red the app already uses (D-1663); a late start-up answer no longer overrides a theme the user just picked (D-1664); a unit test catches a colour class with no colour behind it (D-1666); five existing test lines change, each because the layout Mat asked for makes the old line false (D-1667), the queue markup fixture among them, edited before the code (D-1668); three Electron runs on mini-air, one of them after MEU-177 and MEU-180 so they do not wait for the colour (D-1669); test files outside the ownership list (D-1670); the status line moves as it is (D-1671); the plan runs at the grouping's P3 and reports the registry's P2 (D-1672); MEU-177 reaches review first (D-1673). For each, "keep things as they are" was an option and its cost is in the entry's reasoning.

## Research References

- WCAG 2.1 Understanding 1.4.3 Contrast (Minimum) and 1.4.11 Non-text Contrast, as already applied in this repository (`ui/tests/unit/light-accent-contrast.test.ts`; Session 105 `plan-research-wcag.txt`). No new external source was needed.
- Local: `.agent/docs/emerging-standards.md` G1, G26, G31, G32; `.agent/docs/e2e-remote-host.md`; Session 88 RULE-1 (the header probe).

## Planning receipts

All under `C:/Temp/av-kit/2026-11-28-plans/s108/`, read-only against the repository:

| Receipt | What it shows |
|---|---|
| `contrast.py`, `plan-contrast.txt`, `plan-contrast.json` | The three strip candidates and no strip in both themes, the light error candidates, the dark error, the calibration |
| `probe.mjs`, `probe.json`, `probe.txt`, `plan-probe-run.txt`, `probe-*.png`, `app.css` | The RULE-1 probe: three layouts at 1280 x 800 and 700 x 650, four states, two chip sets, in headless Chromium against the app's built CSS (never Electron) |
| `build-mockup.py`, `plan-mockup-build.txt`, `render-mockup.mjs`, `render-sections.mjs`, `plan-mockup-render.txt`, `mockup-*.png`, `sec-*.png` | The proposal's build and the renders used to check it |
| `class-token-scan.py`, `plan-class-token-scan.txt` | The class-token scan: 40 tokens, 3 words flagged, all in `HelpCard.tsx` |
| `plan-meu-get-MEU-177.txt`, `-178.txt`, `-180.txt`, `plan-meu-stats.txt` | The registry rows (band P2) and the counts |
| `plan-paths.txt` | `HEAD` `b4d11f3`; graphify and the GUI reference docs absent |
| `s105-closeout-rows.txt` | Session 105's closeout rows, the template for H1 and H2 |
| `build-task.py`, `plan-task-build.txt` | How `task.md` was written |
| `plan-task-lint.txt` | `tools/lint_task_contract.py` on `task.md` |
| `decision-probe.py`, `plan-decision-probe.txt` | The closeout validator's `decision_sources` reader on this plan's Decision Log, alone (refused by design, HDP-18), with the grouping, and with the grouping and the register |

**Plan-time finding: the register entries' Decision Logs (resolved before review).** With the grouping, the reader returns D-1609 to D-1612, D-1660, D-1662 to D-1664 and D-1666 to D-1673 (D-1661 and D-1665 are open). The planner found each of the five issues refused alone: the triage entries held their lists (`precedents:` and others) at the key's own indent, which the validator's YAML subset reads as "mixes a mapping and a sequence at one indentation". The orchestrator, which wrote those entries at triage, re-indented the lists of all eight 2026-11-28 triage entries by two spaces (27 blocks; CRLF kept; the parsed YAML unchanged). `C:/Temp/av-kit/2026-11-28-plans/register-probe.txt` shows the reader accepting the plan, the grouping and the register for this session's five issues (D-1603, D-1604, D-1606 to D-1608 returned). H2-2's `--decision-issue` check is therefore expected to pass.

**GUI compliance (create-plan Step 4A).** `docs/gui-element-reference.md`, `docs/gui-button-index.md`, `docs/gui-input-field-index.md`, `docs/gui-output-index.md` and `.agent/docs/gui-standards-enforcement.md` are absent: `gui-refs-not-shipped`, as the step provides. The shipped emerging standards were checked: G1 (the toolbar's controls stay real buttons with their labels; AC-178.1, AC-178.2), G26 (the strip is not hue alone: an edge at 3:1 and a step, AC-178.5), G31 (one accent; candidate A adds no hue, C is flagged in the brief), G32 (tokens, no raw colour, AC-178.3, AC-178.4, AC-180.2) and E2 (the Electron tests are written in row 4, run Red there, interim in row 7 and Green in row 11).

**Proposed commit message** (LF, no AI attribution trailer; Mat commits or directs it):

```text
feat(ui): show the add status above Advanced, start the queue controls on a strip at the left, and fix three theme gaps (MEU-177, MEU-178, MEU-180)

The Downloader's add progress and its errors now show between the options
row and the Advanced button, collapsed or open; the line keeps its ids, its
text and its hide-when-empty rule. On the Download and Convert pages the
queue controls start at the left of the queue header, on a line of their
own on a strip in the chosen candidate A (the quiet blue-grey of the URL
section, from two new theme tokens with an edge); Clear finished keeps its
x while the status text changes, and the Transcript page is unchanged.
A unit test holds 4.5:1 for the labels and 3:1 for the edge. The How it
works card's muted text uses the fg-muted token, a unit test fails any
colour class without a token, the light error red is #b91c1c (4.5:1 on the
page, the cards and the emphasis surface; the dark red is unchanged), and a
theme the user picks while the app starts is no longer overridden by a late
settings answer. Two Electron tests that pinned the old toolbar place, the
gap test's slot lookup and the queue markup fixture change with that
reason. The Download and Convert help images are taken again by script. No
test id is removed or renamed. No API, IPC, setting or MCP change.
```

## Validation stage contract

| Stage | Checks | Where |
|---|---|---|
| Plan review | This plan, `task.md` and the proposal, against Mat's words, the three homes and the code reads above | `qtt-plan-2026-11-28-queue-toolbar-and-theme-fixes` (dispatched by the orchestrator) |
| Row checks | Each row's validation command | `task.md` |
| Session gate | §Session gate | H1-2 |
| Execution review | The delta from `baseline.sha` in the §Files Modified paths, against AC-177.1 to AC-177.6, AC-178.1 to AC-178.13 and AC-180.1 to AC-180.9 | `qtt-execution-2026-11-28-queue-toolbar-and-theme-fixes` |
