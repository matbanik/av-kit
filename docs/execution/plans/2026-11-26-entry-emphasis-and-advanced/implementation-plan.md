---
project: "2026-11-26-entry-emphasis-and-advanced"
date: "2026-11-26"
source: "Mat's report of the Download and Transcript pages and the Downloader's Advanced panel, 2026-11-26 (USER_EXPLICIT), registered as GUI-ENTRY-SECTIONS-NO-EMPHASIS (triage D-1403), DOWNLOADER-ADVANCED-LOOKS-LIKE-TEXT (D-1404) and DOWNLOADER-COOKIE-PROFILE-UNLABELED (D-1405); homes in docs/build-plan/11-page-layout.md §Residuals registered 2026-11-26"
grouping_source: ".agent/context/grouping/2026-11-26-ui-findings-and-auto-update-session-grouping.md"
meus: ["MEU-171", "MEU-172"]
status: "draft"
template_version: "2.3"
---

# Implementation Plan: the URL sections and How it works stand out, Advanced reads as a button, and the profile field says what it is

> **Project**: `2026-11-26-entry-emphasis-and-advanced` (Session 105)
> **Build Plan Section(s)**: 11 §Residuals registered 2026-11-26 (`docs/build-plan/11-page-layout.md`): §Entry section emphasis (anchor `entry-section-emphasis-residual`, MEU-171, matrix 11.15) and §Downloader Advanced affordance (`downloader-advanced-affordance-residual`, MEU-172, matrix 11.16). Parent canon: 11 §Queue scroll container rule, §Shared layout primitives, §Downloader Advanced gap (residual); 06 §Downloader Page, §Light accent contrast (residual), §Help quick start (residual).
> **Source request**: Mat, 2026-11-26: "Download and transcript pages need to have section where URL is being inserted in diffrent background color to guide the users eye to it and mark it by importance. Consider the color scheme and propose color blind neatural color that still grabs attention but is not too jarring. The same goes for "How it works" section. For Downloader page Advanced button. It is not clear that advanced button expands since it looks like just a text not a button. Once expanded it also should have highlight backgroud diffrent from others to make it unique enough for user to udnerstand what it does. When picking browser there is input field that has not label and no idication of what it does."
> **Known issues**: `GUI-ENTRY-SECTIONS-NO-EMPHASIS`, `DOWNLOADER-ADVANCED-LOOKS-LIKE-TEXT`, `DOWNLOADER-COOKIE-PROFILE-UNLABELED`.
> **Proposal**: `docs/proposals/2026-11-26-entry-emphasis-and-advanced-mockup.html` (a local file; open it in a browser). It is the one thing Mat looks at.
> **Status**: `draft`. `plan_to_exec_gate: human`. The grouping's run parameters for this session are `decisions=hdp · commit_plan=false · exec_after_plan=false · commit_exec=false · push=never`: execution starts only on Mat's word, and nothing is committed or pushed by this plan. Mat ruled the grouping's D-1413 on 2026-11-26: 'drafts stand'. One decision is Mat's: the colour (D-1500). His go named no candidate, so the work starts on A (§User Review Required), and row 0 records it.

---

## Goal

**Goal anchor:** After this session, the place where a user pastes a URL on the Download and Transcript pages and the How it works card sit on their own surface with an edge, in a colour Mat picked from a measured proposal; the Downloader's Advanced control looks like a button that opens, its open panel sits on that same surface, and the browser profile field has a label, a hint and the close-the-browser note.

What the code shows today (read 2026-11-26 at `c0acc89`; named by test id, because Session 104 changes the same panel first):

1. **No emphasis token.** `ui/src/renderer/src/styles.css` holds the dark tokens in `@theme {` and the light ones in `:root:not(.dark) {`. No token names an emphasis surface. The page is `#282a36` dark and `#f5f6fa` light; a card border against the page measures 1.56:1 dark and 1.36:1 light.
2. **The entry rows are plain rows.** The Download page's URL row (the element that holds `url-input` and `add-btn`) is `flex flex-wrap items-end gap-2`. The Transcript page's channel row (`channel-input` and `add-btn`) is `flex flex-wrap items-center gap-2`. Neither has a test id or a surface.
3. **The How it works card is a bordered box on the page colour.** `components/help/HelpCard.tsx` renders `<section data-testid="help-card" className="border border-border rounded-md p-3 mb-4">` on six pages: Downloader, Transcript, TTS, Convert, Capture and Settings.
4. **Advanced is a ghost button with no chevron.** The Downloader mounts `<Disclosure id="downloader-add-advanced" title="Advanced" testId="add-advanced-toggle" …>` with the defaults `variant = 'ghost'` and `chevron = false`. `Disclosure` already takes `variant` and `chevron`, and `Button` already has `secondary` (`bg-accent/12 text-accent hover:bg-accent/20`). The panel's content wrapper is `flex flex-col gap-3 pt-2` with no surface.
5. **The profile field is a bare input.** `cookie-profile` is an `<input>` with no label, while `cookie-browser` beside it sits in `<label className="flex flex-col gap-1" hidden=…>Browser…</label>`. No "close the browser" text exists in the page; 06 §Downloader Page asks for both (`Profile:` in the wireframe, the Test Cookies warning in the field table).
6. **yt-dlp does not use a "default" profile.** With no profile named, `yt_dlp/cookies.py` takes, for Firefox and the Chromium-family browsers, the cookie database with the newest modification time (`_newest(…)` compares `os.lstat(path).st_mtime`; its comment says "take the most recently used one", but a file time is a heuristic, not the browser's record of use), and for Safari it reads fixed cookie-file locations; yt-dlp 2026.10.26 in `.venv`. The home's Profile row says "default profile".

## Context Tool Decision

```yaml
context_tool_decision:
  phase: planning_and_execution
  eligible_tools: []
  decision: not_applicable
  eligibility_basis: "graphify-out/ and ui/graphify-out/ are absent (2026-11-26). The change is one stylesheet, three renderer components, test files and docs, all read at plan time; a bypass class."
  human_message_reference: null
```

## Harness, driver and reviewer route

- **Driver:** Claude Code in VSCode on Mat's Windows host (`.agent/context/harness.local.md`, block `### Claude Code`; `fresh_worker: Agent tool + .claude/agents/`). Validation runs through `rtk proxy` with the receipt pattern.
- **Receipts:** `C:/Temp/av-kit/2026-11-26-entry-emphasis-and-advanced/eea-*` (called `R` below). Every row runs with `$env:PYTHONIOENCODING='utf-8'`, `$env:RECEIPTS_DIR='C:/Temp/av-kit'` and `$env:ELECTRON_RUN_AS_NODE=$null`.
- **Working directory:** `P:/av-kit` on `main`. No branch, no worktree. Vitest and npm commands for the UI `Set-Location 'P:\av-kit\ui'` in pwsh and return; the Bash tool is not used for Vitest.
- **Electron E2E:** on the mini-air host only, through `uv run python tools/e2e_remote.py run <commit>` (run book `.agent/docs/e2e-remote-host.md`; grouping D-1411). Uncommitted work travels as a snapshot commit that moves no ref (`snapshot-commit.py`, copied from `docs/execution/plans/2026-11-20-e2e-devpc-clipboard/`). Vitest, the type check and lint stay on the dev PC. The help-image retake runs on the dev PC by script (D-1506).
- **Reviewer:** Codex through `tools/Invoke-CodexDispatch.ps1` (`avkit_independent_reviewer`) with `$env:AGENT_MODEL_REGISTRY_HOME='P:/.agent'`. Ledger loops: `eea-plan-2026-11-26-entry-emphasis-and-advanced` and `eea-execution-2026-11-26-entry-emphasis-and-advanced`. Caps from `.agent/review-limits.json` (3 plan rounds, 6 execution rounds). The orchestrator dispatches the plan review; this plan's author does not.
- **Never in these rows without Mat's words:** commit, push, tag, release, publish, a change to a known-failures list, a retry or raised timeout on a failing test, a change to an existing test's assertion.
- **No manual check:** every behaviour check is a test or a script. No row asks Mat to click through the app.
- **Review prompts** forbid opening `P:/av-kit/.mcp.json`, any `mcp-token.txt`, `~/.claude.json`, any `.env`, `.claude/settings.local.json` and anything under `.agent/fleet/hub`.

## Handoff Set

| Scope | Canonical handoff |
|---|---|
| MEU-171 Entry section emphasis | `.agent/context/handoffs/2026-11-26-entry-emphasis-and-advanced-MEU-171-handoff.md` |
| MEU-172 Downloader Advanced affordance | `.agent/context/handoffs/2026-11-26-entry-emphasis-and-advanced-MEU-172-handoff.md` |

Rolling reviews:

- `.agent/context/handoffs/2026-11-26-entry-emphasis-and-advanced-plan-critical-review.md`
- `.agent/context/handoffs/2026-11-26-entry-emphasis-and-advanced-implementation-critical-review.md`

## Work Packages and Context Lifecycle

| ID | Work | depends_on | context_strategy | durable_outputs |
|---|---|---|---|---|
| WP-1 | Baseline, the palette choice and the plan-local scripts (row 0) | — | shared | `baseline.sha`, `baseline-scope.json`, `baseline-eol.json`, `baseline-pins.json`, `palette.json`, `palette-choice.txt`, the copied scripts, `row-check.py`, `remote-check.py` |
| WP-2 | Every Red before any product change: MEU-171 unit, MEU-172 unit, then the E2E Red on mini-air (rows 1 to 3) | WP-1 | shared | The two unit test changes, the two E2E specs, the `test-ids.ts` block, the Red run folder |
| WP-3 | Greens: MEU-171, then MEU-172 (rows 4 and 5) | WP-2 | shared | `styles.css`, `HelpCard.tsx`, `DownloaderPage.tsx`, `TranscriptPage.tsx` |
| WP-4 | Help images retaken by script on the dev PC (row 6) | WP-3 | shared | The 14 `.webp` files and `manifest.json` |
| WP-5 | Electron E2E Green on mini-air (row 7) | WP-4 | shared | The snapshot receipt, the Green run folder |
| WP-6 | Canon, registers and status (row 8) | WP-5 | shared | 11 and 06 text; the three issues; MEU-171 and MEU-172 status; `BUILD_PLAN.md` |
| WP-7 | Closeout (H1, H2) | WP-6 | `compact_continue` | The two handoffs, the review, the reflection, the commit draft |

## Lane Ownership

Copied from the grouping's `## Session Ownership` (D-1412):

```yaml
entry-emphasis-and-advanced:
  tier: 3
  owns:
    - ui/src/renderer/src/styles.css
    - ui/src/renderer/src/features/downloader/DownloaderPage.tsx
    - ui/src/renderer/src/features/transcript/TranscriptPage.tsx
    - ui/src/renderer/src/components/help/HelpCard.tsx
    - ui/src/renderer/src/assets/help/
    - docs/build-plan/11-page-layout.md
    - docs/proposals/2026-11-26-entry-emphasis-and-advanced-mockup.html
    - docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/
```

Paths this plan changes that the list does not name (D-1509). The grouping's own Session 105 block names the tests and "06 §Downloader Page" as this session's files; this session is tier 3 and runs last, so no other session of this grouping is writing when these rows run.

| Path | Why | Who else writes it in this grouping |
|---|---|---|
| `ui/tests/unit/entry-emphasis.test.ts` (new) | The home's Tests row (unit) | No one |
| `ui/tests/unit/downloader-page.behavior.test.ts` | The home's Tests row (unit); one appended block | Session 104 (tier 1) |
| `ui/tests/e2e/entry-emphasis.test.ts`, `ui/tests/e2e/downloader-advanced-affordance.test.ts` (new) | The homes' Tests rows (Electron E2E) | No one |
| `ui/tests/e2e/test-ids.ts` | The id registry; one block appended at the end | Session 104 (tier 1) |
| `docs/build-plan/06-gui.md` | The grouping's Docs line; two cells of the §Downloader Page field table | Sessions 104 and 106, in other rows |
| `known-issues.yaml`, `known-issues.md`, `meu-status.yaml`, `meu-registry.md`, `docs/BUILD_PLAN.md`, the grouping's §6 row 105, `current-focus.md`, `docs/execution/metrics.md`, the handoffs, the reviews, the reflection | Closeout registers, written through their tools in row 8 and in H1 and H2 | Every session, at its own closeout |

`DownloaderPage.tsx` is in this list and also inside `ui/src/renderer/src/features/downloader/`, which Session 104's list holds as a folder. The two sessions are in different tiers, so they never write it at the same time; this plan names every element by test id for that reason.

## User Review Required

> [!IMPORTANT]
> **One thing needs you: the colour (D-1500).** Open `docs/proposals/2026-11-26-entry-emphasis-and-advanced-mockup.html`. It shows three candidates on both URL sections, the How it works card and the open Advanced panel, in dark and light, each as you see it and as someone with deuteranopia, protanopia or tritanopia sees it, and in greyscale, with the measured contrast beside each. I recommend candidate A. If you say go without naming a candidate, the work starts on A, and changing your mind later means changing four colour values.
>
> **What changes for you:**
>
> - The URL row on Download, the channel row on Transcript and the How it works card on all six pages get a tinted surface with a visible edge.
> - Advanced on the Download page becomes a tinted button with a chevron that turns when it opens. Its open panel sits on the same tinted surface.
> - The profile field gets the label `Profile`, the hint `Leave empty to let yt-dlp choose.` and, in Browser mode, the note `Close the browser first.` above Test Cookies.
> - The seven help images are taken again by script, because the pages they show look different.
>
> **What does not change:** no test id is removed or renamed; the queue's scroll area, the 16 px gap under Advanced, the order of the panel's fields and what each cookie mode shows stay; no API, IPC, setting or MCP tool changes.
>
> Starting the work, committing and pushing stay yours.

## Proposed Changes

### Single-statement contracts

| Name | Contract |
|---|---|
| `EMPHASIS_TOKENS` | `styles.css` declares `--color-emphasis` and `--color-emphasis-edge` exactly once in the `@theme {` block (dark) and exactly once in the `:root:not(.dark) {` block (light), each a plain six-digit hex. |
| `EMPHASIS_FRAME` | `styles.css` holds exactly one rule `.emphasis-frame`, after the `.outline-btn:hover` rule and outside any layer: `border: 1px solid var(--color-emphasis-edge); border-radius: var(--radius-md); background: var(--color-emphasis); padding: 0.75rem;`. That rule is the only place in `ui/src/renderer/src` outside the two theme blocks that names either token. A component uses the class, never the tokens, a Tailwind colour utility built from them, or a raw colour. |
| `EMPHASIS_WHERE` | Exactly four elements carry `emphasis-frame`: the `help-card` section; the Download URL row (`download-url-section`); the Transcript channel row (`transcript-channel-section`); the Advanced panel's content wrapper (`add-advanced-surface`, MEU-172). No element inside a frame carries the class again. |
| `EMPHASIS_FLOORS` | In each theme, computed from `styles.css` with the model of `ui/tests/unit/light-accent-contrast.test.ts`: `fg`, `fg-muted` and `accent` on the surface, and `accent` on its own 12 % and 20 % tints over the surface, are each at least 4.5:1; the edge against the page is at least 3.0:1; the surface against the page is at least 1.05:1 by luminance. |
| `STATUS_TEXT_GROUND` | No element inside a frame carries a class that starts `text-error`, `text-warning`, `text-success` or `text-status-`, and no `StatusChip`. This class list is the whole rule. On the two entry rows the status and error lines stay outside the frames, where they are today; a line in muted text (`text-fg-muted`) may sit inside a frame whatever its role, as Session 104's cookie-test result does in the Advanced panel. |
| `PALETTE_VALUES` | The four hex values of the chosen candidate, from the table below. `PLAN/palette-choice.txt` holds one letter (`A` unless Mat named another), `PLAN/palette.json` holds the table, and `row-check.py palette` requires `styles.css` to hold exactly that candidate's values. No test names a hex value: the tests assert the floors and that the page shows the token. |
| `ADVANCED_TRIGGER` | The Downloader's `Disclosure` call passes `variant="secondary"` and `chevron`. `components/ui/Disclosure.tsx` and `Button.tsx` do not change. |
| `ADVANCED_SURFACE` | The Advanced panel has exactly one child, `<div data-testid="add-advanced-surface" className="emphasis-frame mt-2 flex flex-col gap-3">`, and every field of the panel is inside it, in today's order. |
| `PROFILE_LABEL` | `cookie-profile` sits in a visible `<label>` whose text is `Profile`, shown and hidden as the Browser label is. The input keeps its own `hidden` attribute, its test id and its handlers, and gains `aria-describedby="cookie-profile-hint"`. |
| `PROFILE_HINT` | `<p id="cookie-profile-hint" data-testid="cookie-profile-hint" className="text-sm text-fg-muted">` with the text `Leave empty to let yt-dlp choose.`, after the label, shown in Browser mode only. |
| `BROWSER_NOTE` | `<p data-testid="cookie-browser-note" className="text-sm text-fg-muted">` with the text `Close the browser first.`, after `cookie-file` and before `cookie-test-btn` in document order, shown in Browser mode only. |
| `IDS_APPENDED` | `download-url-section`, `add-advanced-surface`, `cookie-profile-hint` and `cookie-browser-note` join `DOWNLOADER_TEST_IDS`; `transcript-channel-section` joins `TRANSCRIPT_TEST_IDS`; one block of five constants is appended at the end of `ui/tests/e2e/test-ids.ts`, and every byte that was there stays. |

### Palette (`PALETTE_VALUES`)

Measured by `C:/Temp/av-kit/2026-11-26-plans/s105/contrast.py` against the tokens in `styles.css` (receipt `plan-contrast.txt`; calibration `#767676` on white = 4.54). B dark's step is 1.2448, so the table says 1.24; the receipt prints 1.25 because `contrast.py` rounds to three places before it prints two. "Step" is the surface against the page; "edge" is the edge against the page. Simulations: Machado, Oliveira and Fernandes 2009, severity 1.0.

| Candidate | Theme | `--color-emphasis` | `--color-emphasis-edge` | fg | fg-muted | accent on 12 % tint | accent on 20 % tint | Edge | Step |
|---|---|---|---|---|---|---|---|---|---|
| **A accent wash** (recommended) | dark | `#323d4a` | `#5e93a3` | 10.36 | 8.32 | 5.90 | 4.88 | 4.19 | 1.29 |
| | light | `#e8edf2` | `#427c90` | 12.42 | 6.43 | 5.19 | 4.57 | 4.30 | 1.09 |
| B neutral band | dark | `#363948` | `#8490b8` | 10.73 | 8.62 | 6.14 | 5.03 | 4.52 | 1.24 |
| | light | `#e9ecf2` | `#64748b` | 12.36 | 6.40 | 5.16 | 4.58 | 4.41 | 1.10 |
| C violet wash | dark | `#3a374d` | `#9074bf` | 10.74 | 8.63 | 6.18 | 5.02 | 3.69 | 1.24 |
| | light | `#edeaf8` | `#8851e0` | 12.35 | 6.40 | 5.14 | 4.56 | 4.52 | 1.10 |
| D keep things as they are | both | none | none | — | — | — | — | 1.56 dark, 1.36 light (the card border) | 1.00 |

Candidate A simulated, step and edge: dark 1.28 and 4.05 (deuteranopia), 1.30 and 4.43 (protanopia), 1.29 and 4.22 (tritanopia), 1.28 and 4.16 (greyscale); light 1.09 and 4.50, 1.08 and 4.02, 1.09 and 4.30, 1.09 and 4.33. Accent text straight on the surface: A 7.98 dark and 6.17 light; B 8.26 and 6.14; C 8.27 and 6.13.

Weighed against the accent and the status hues (the home's Accent and status row, G31):

- **A** is the accent itself, washed down. It adds no second hue, so the single-accent rule holds. Its dark surface is the same value as the fill of the Downloading and Processing pills; the pills are small and sit in the queue, the frames are large and sit above it.
- **B** adds no new hue: it is a muted blue-grey, a lighter band of the page's own surface colour. Its light edge is the same value as `--color-status-canceled`.
- **C** is a second accent. It departs from the single-accent rule, so it is in the proposal only as Mat's to pick. Its dark edge is the weakest of the three (3.69, and 2.96 against its own surface).
- None of the three is near the warning, pending or error hues.

### MEU-171: Entry section emphasis

1. **`styles.css` (CRLF).** Add the two tokens to each theme block (`EMPHASIS_TOKENS`) with the chosen candidate's values (`PALETTE_VALUES`), and the one rule (`EMPHASIS_FRAME`). The rule is outside a layer, so it wins over a padding, border, radius or background utility on the same element; the four call sites carry none.
2. **`HelpCard.tsx` (LF).** The section becomes `<section data-testid="help-card" className="emphasis-frame mb-4">`. The frame has the same 1 px border, 6 px radius and 0.75 rem padding as today's classes, so the card's size does not change. Nothing else in the file changes.
3. **`DownloaderPage.tsx` (mixed line endings; each line keeps its own).** The URL row becomes `<div data-testid="download-url-section" className="emphasis-frame flex flex-wrap items-end gap-2">`. `url-input` and `add-btn` stay its only controls. The options row, the status wrapper and the SABR chip stay outside it.
4. **`TranscriptPage.tsx` (CRLF).** The channel row becomes `<div data-testid="transcript-channel-section" className="emphasis-frame flex flex-wrap items-center gap-2">`. The hint and status element that follows it stays outside.
5. **Ids.** `download-url-section` and `transcript-channel-section` join the two id lists (`IDS_APPENDED`).
6. **Help images (row 6).** After both Greens: `npm --prefix ui run build`, then `npm --prefix ui run help:shots` on the dev PC with `ELECTRON_RUN_AS_NODE` cleared. The script rewrites the 14 `.webp` files and `manifest.json`. `quick-start.json` and the steps do not change, so every `stepsHash` stays.

The two entry rows grow by 26 px in height (the frame's padding and border). The kept E2E pins that measure the page (`download-queue.test.ts` AC-52.6, AC-53.1/.2/.5 and AC-53.2/.3/.4, `downloader-advanced-gap.test.ts`) run unchanged in row 7; if one fails, the frame's padding is the lever, never the test (S9).

### MEU-172: Downloader Advanced affordance

1. **Trigger (`ADVANCED_TRIGGER`).** Add `variant="secondary"` and `chevron` to the Downloader's `Disclosure` call. The trigger then renders as `btn-secondary` with the chevron `downloader-add-advanced-chevron`, whose `data-state` is `closed` or `open`.
2. **Open panel (`ADVANCED_SURFACE`).** The panel's content wrapper changes from `flex flex-col gap-3 pt-2` to the framed wrapper. The `Disclosure`'s own `className="border-t border-border pt-2"` stays.
3. **Profile (`PROFILE_LABEL`, `PROFILE_HINT`).** In place of the bare input: `<div className="flex flex-col gap-1" hidden={!cookieBrowserVisible(cookieMode)}>` holding `<label className="flex flex-col gap-1">Profile<input data-testid="cookie-profile" … /></label>` and the hint. The hint is outside the label so it is the field's description, not part of its name.
4. **Note (`BROWSER_NOTE`).** One paragraph before the element that holds `cookie-test-btn` (the button today; its row if Session 104 wrapped it).
5. **Ids.** `add-advanced-surface`, `cookie-profile-hint` and `cookie-browser-note` join `DOWNLOADER_TEST_IDS` (`IDS_APPENDED`).

Whatever Session 104 added to the panel (`cookie-test-result`, a busy state on `cookie-test-btn`, a longer `sabr-status` text) stays as it finds it: this plan moves the panel's children into the framed wrapper as one block and adds three elements.

### Test pins (kept; these files do not change)

| File | What it pins |
|---|---|
| `ui/tests/unit/layout-primitives.test.ts` | AC-65.6: the `Disclosure` default is `btn-ghost` with no chevron. AC-51.6: the registry prefix of `test-ids.ts`, byte for byte |
| `ui/tests/unit/capture-action-row.test.ts` | AC-81.13: the same registry prefix |
| `ui/tests/unit/downloader-page.test.ts` | AC-20.16 (every id exists and is registered), AC-20.18, AC-20.19 (no hex in a class name), the queue scroll container rule |
| `ui/tests/unit/light-accent-contrast.test.ts` | AC-126.1 to AC-126.7 |
| `ui/tests/unit/help-card.test.ts`, `help-quick-start.test.tsx`, `help-shots-privacy.test.ts` | The help card, the image drift rule and the image privacy rule |
| `ui/tests/unit/transcript-page.behavior.test.ts` | The Transcript page's composition |
| `ui/tests/e2e/downloader-advanced-gap.test.ts` | AC-159.2 to AC-159.5: the eight ids, their order, what each mode shows, the status slot, the 16 px gap |
| `ui/tests/e2e/download-queue.test.ts` | AC-52.6, AC-53.1/.2/.5 and AC-53.2/.3/.4 (the titles as written): the form's width, the URL row's alignment, `aria-expanded`, the queue region |
| `ui/src/renderer/src/components/ui/Disclosure.tsx`, `Button.tsx`, `components/help/quick-start.json` | Product files this plan reads and does not change |
| `ui/tests/unit/layout-canon.test.ts`, `queue-canon.test.ts`, `gui-actions-audit.test.ts` | They read `11-page-layout.md` and `06-gui.md` as text; row 8 runs them after the canon edit |

`ui/tests/unit/downloader-page.behavior.test.ts` gains one appended block and loses nothing: `row-check.py appended-only` removes the block between its two marker comments and compares the rest with the baseline bytes.

### Boundary Inventory

| Surface | Schema Owner | Field Constraints | Extra-Field Policy |
|---|---|---|---|
| None new | — | The profile input keeps its value, its handlers and the setting it writes. No request, reply, IPC message, setting or MCP input changes. | — |

### Acceptance Criteria

| AC | Type | Description | Source | Negative Test |
|---|---|---|---|---|
| AC-171.1 | Unit | `EMPHASIS_TOKENS`: both tokens, once in each theme block, each a plain six-digit hex | Local Canon: 11 §Entry section emphasis, Tokens row (G32) | A token missing from one block, written twice, or written as `rgb(…)` or with alpha fails |
| AC-171.2 | Unit | `EMPHASIS_FLOORS`, text: in both themes `fg`, `fg-muted` and `accent` on the surface, and `accent` on its 12 % and 20 % tints over the surface, are at least 4.5:1, computed from `styles.css` | Local Canon: the home's Contrast row; 06 §Light accent contrast (residual) | The helper returns 4.54 for `#767676` on white and is below 4.5 for `#777777`; a surface set to the accent fails |
| AC-171.3 | Unit | `EMPHASIS_FLOORS`, not by hue alone: in both themes the edge against the page is at least 3.0:1 and the surface against the page at least 1.05:1, both by luminance | Local Canon: the home's Not by hue alone row (G26); Research-backed: WCAG 2.1 1.4.11 for 3.0 (D-1501) | A surface equal to the page fails the step; an edge equal to `--color-border` fails the edge |
| AC-171.4 | Unit | `EMPHASIS_FRAME`: one `.emphasis-frame` rule with the four declarations; the token names appear nowhere else under `ui/src/renderer/src`; `HelpCard.tsx`, `DownloaderPage.tsx` and `TranscriptPage.tsx` hold no hex, `rgb(`, `hsl(` or `oklch(` colour | Local Canon: the home's Tokens row ("No component holds a raw colour") | A second rule, a token named in a component, or a raw colour in one of the three files fails |
| AC-171.5 | Unit | `EMPHASIS_WHERE` for MEU-171: the `help-card` section's class is `emphasis-frame mb-4`; the two entry rows carry their test id and class string; `emphasis-frame` appears once in `HelpCard.tsx` and once in `TranscriptPage.tsx`; the two new ids are in their page's id list and in `test-ids.ts` | Human-approved: the home's Where row (D-1403); D-1502 | The class on the wrong element, or an id missing from a list, fails |
| AC-171.6 | Check | The files in §Test pins are byte-identical to the baseline and their tests pass | Local Canon: the home's Pins row | `row-check.py pins-unchanged` fails on any changed pin file |
| AC-171.7 | Electron E2E | Download page, dark and light: `--color-emphasis` resolves to a six-digit hex; the computed background of `download-url-section` equals the token's colour and differs from the page's; its border colour equals the edge token's; `url-input` and `add-btn` are inside it; `quality-select` is not | Local Canon: the home's Tests row; Mat, 2026-11-16 ("This should be done with framework and scripts!") | The first assertion fails when the token is unset; a section on the page colour fails |
| AC-171.8 | Electron E2E | Transcript page, dark and light: the same for `transcript-channel-section`, with `channel-input` and `add-btn` inside | As AC-171.7 | As AC-171.7 |
| AC-171.9 | Electron E2E | Each of the six pages in `FEATURE_PAGES`, dark and light: the computed background of that page's `help-card` equals the token's colour and differs from the page's | Human-approved: the home's Where row ("on every page that has one"); the home's Tests row | A page whose card is on the page colour fails, by page name |
| AC-171.10 | Check | The help images are retaken by script: the same seven names in `manifest.json`, every `stepsHash` equal to the baseline's, 14 `.webp` files each at most 150 KB, the four Downloader and Transcript images different from the baseline bytes, and `help-quick-start.test.tsx` and `help-shots-privacy.test.ts` pass unchanged | Human-approved: the home's Help images row; 06 §Help quick start (residual), Images and Drift rows | `row-check.py help-images` fails on a missing name, a changed `stepsHash`, an oversize file or an unchanged Downloader or Transcript image |
| AC-171.11 | Check | 11 §Entry section emphasis ends with a Delivered note that names the tokens, the class, the chosen candidate and D-1500 to D-1502; no other byte of the home's table changes | Local Canon: the build plan is the spec | `row-check.py canon` fails when the note is missing or a table row moved |
| AC-172.1 | Unit | `ADVANCED_TRIGGER`: `add-advanced-toggle` has the class `btn-secondary` and the text `Advanced`; it holds exactly one `svg`, the chevron `downloader-add-advanced-chevron`; the chevron's `data-state` is `closed`, then `open` after a click | Human-approved: 11 §Downloader Advanced affordance, Trigger row (D-1404); D-1504 | A ghost trigger or a missing chevron fails |
| AC-172.2 | Unit | `ADVANCED_SURFACE`: the panel `downloader-add-advanced-panel` has one child, `add-advanced-surface`, with the class `emphasis-frame`; the eight ids of the gap test are inside it in today's order; `emphasis-frame` appears exactly twice in `DownloaderPage.tsx` | Human-approved: the home's Open panel row (D-1404); D-1503 | A field outside the surface, or a third frame in the file, fails |
| AC-172.3 | Unit | `PROFILE_LABEL` and `PROFILE_HINT`: in Browser mode `getByLabelText('Profile')` is `cookie-profile`; its `aria-describedby` names the hint; the hint's text is the contract's; in the None and File modes the label and the hint are hidden | Spec: 06 §Downloader Page (`Profile:`); the home's Profile row; D-1505 | An input with no label, or a hint shown in File mode, fails |
| AC-172.4 | Unit | `BROWSER_NOTE`: shown in Browser mode only, with the contract's text and classes; it follows `cookie-file` and precedes `cookie-test-btn` in document order | Spec: 06 §Downloader Page (the Test Cookies warning); the home's Profile row; D-1505 | A note shown in None mode, or after the button, fails |
| AC-172.5 | Unit | `STATUS_TEXT_GROUND` in the panel: in each cookie mode, no element inside `add-advanced-surface` carries a status text class | Local Canon: the home's Accent and status row for MEU-171 (G31); D-1502 | A `text-error` line inside the surface fails |
| AC-172.6 | Unit | `IDS_APPENDED` for MEU-172: the three ids are in `DOWNLOADER_TEST_IDS` and in `test-ids.ts`, and every id that was in `DOWNLOADER_TEST_IDS` at the baseline is still there | Local Canon: the home's intro ("No test id is removed or renamed") | A removed or renamed id fails |
| AC-172.7 | Electron E2E | Download page, dark and light: the trigger's class holds `btn-secondary`; its computed background is not transparent and differs from the page's; the chevron's `data-state` goes `closed` to `open` on a click | Local Canon: the home's Tests row ("the trigger has a border or background") | A transparent trigger fails |
| AC-172.8 | Electron E2E | Download page, panel open, dark and light: the computed background of `add-advanced-surface` equals the token's colour and differs from the page's | Local Canon: the home's Tests row ("the open panel's background differs from the page's") | A panel on the page colour fails |
| AC-172.9 | Electron E2E | Download page, panel open: in Browser mode the `Profile` label, the hint and the note are visible; in the None and File modes none of the three is | Spec: 06 §Downloader Page; the home's Profile row | A hint visible in None mode fails |
| AC-172.10 | Check | Kept: `downloader-advanced-gap.test.ts` (AC-159.2 to AC-159.5) and `download-queue.test.ts` (AC-52.6, AC-53.1/.2/.5 and AC-53.2/.3/.4, the titles as written) pass unchanged in the row 7 run; AC-65.6 passes; `Disclosure.tsx` and `Button.tsx` are byte-identical to the baseline | Local Canon: the home's Kept row and the Trigger row ("the `Disclosure` default stays") | `remote-check.py green` fails when one of those titles is not `passed` |
| AC-172.11 | Check | 11 §Downloader Advanced affordance ends with a Delivered note; its Profile row says "the profile yt-dlp chooses" where it said "the browser's default profile", and quotes the note as "Close the browser first." where it said "Close browser first"; 06 §Downloader Page's `Browser Profile` cell names the label and the hint, and its Test Cookies cell names the note's text | Local Canon: the build plan is the spec; D-1505 | `row-check.py canon` fails when an old phrase remains or a new one is missing |

AC-171.9 is one test per page, each titled `AC-171.9 <page>`. Every E2E test's first assertion is a plain `expect` on a value read once (the token's value, the trigger's class, an element count), so the Red fails by assertion and never by a timeout.

### Spec Sufficiency Table

| Behavior | Classification | Resolution |
|---|---|---|
| Which colour | Human-approved, open | D-1500 (Mat's); the proposal and `PALETTE_VALUES` |
| Token names, one class, the floors | Local Canon plus a number the home does not give | D-1501 |
| Exactly which elements are framed, and what stays outside | Human-approved Where row; the element choice is not in the spec | D-1502 |
| The open panel's surface: the same tokens, or a second pair | The home's Open panel row reads two ways | D-1503 |
| The trigger: fill or outline; an icon | The home says "border or background"; the issue's path says "bordered" | D-1504 |
| The label, hint and note texts | Spec for the label; the hint's "default profile" conflicts with yt-dlp | D-1505 |
| Where the help images are retaken | The grouping leaves it to the run book | D-1506 |
| The E2E shape and what the snapshot holds | Grouping D-1411; the run book | D-1507 |
| Two things found beside the work | Not in the spec | D-1508 |
| Paths outside the `owns` list | The grouping's files line against its list | D-1509 |

### Files Modified

| File | Action | Summary |
|---|---|---|
| `ui/src/renderer/src/styles.css` (CRLF) | modify | Two tokens in each theme block; the `.emphasis-frame` rule |
| `ui/src/renderer/src/components/help/HelpCard.tsx` (LF) | modify | The section's class |
| `ui/src/renderer/src/features/downloader/DownloaderPage.tsx` (mixed) | modify | The URL row; the `Disclosure` call; the panel wrapper; the Profile label and hint; the note; four ids |
| `ui/src/renderer/src/features/transcript/TranscriptPage.tsx` (CRLF) | modify | The channel row; one id |
| `ui/src/renderer/src/assets/help/*.webp` (14), `manifest.json` | regenerate | By `help:shots` |
| `ui/tests/unit/entry-emphasis.test.ts` (LF) | `DECLARED_NEW` | AC-171.1 to AC-171.5 and two helper guards |
| `ui/tests/unit/downloader-page.behavior.test.ts` (mixed) | modify | One block of tests AC-172.1 to AC-172.6, appended just before the line that closes `describe('MEU-46 DownloaderPage queue surface'`, between two marker comments |
| `ui/tests/e2e/entry-emphasis.test.ts` (LF) | `DECLARED_NEW` | AC-171.7 to AC-171.9 |
| `ui/tests/e2e/downloader-advanced-affordance.test.ts` (LF) | `DECLARED_NEW` | AC-172.7 to AC-172.9 |
| `ui/tests/e2e/test-ids.ts` (CRLF) | modify | Five constants appended at the end |
| `docs/build-plan/11-page-layout.md` (CRLF) | modify | Two Delivered notes; two phrases of the Profile row |
| `docs/build-plan/06-gui.md` (CRLF) | modify | Two cells of the §Downloader Page field table |

Read, never changed: every file in §Test pins; `ui/tests/help-shots/stage.ts`; `ui/tests/e2e/electron-app.ts`; `tools/e2e_remote.py`; `tools/e2e_host/known-failures.json`.

### Project files

| File | Action |
|---|---|
| `docs/proposals/2026-11-26-entry-emphasis-and-advanced-mockup.html` | Written at plan time; not changed by execution |
| `PLAN/baseline.ps1`, `session-gate.ps1`, `red-check.py`, `identity.py`, `eol-check.py`, `host-wait.py`, `issue-resolve.py`, `crlf.py`, `snapshot-commit.py` | `DECLARED_NEW`, copied in shape from `2026-11-22-tray-show-and-baseline-fixes/` and `2026-11-20-e2e-devpc-clipboard/` with this plan's paths |
| `PLAN/row-check.py`, `remote-check.py`, `canon-edit.py`, `side-findings.py`, `palette.json`, `palette-choice.txt` | `DECLARED_NEW` |
| The two handoffs, the implementation review, `docs/execution/reflections/2026-11-26-entry-emphasis-and-advanced-reflection.md` | `DECLARED_NEW` at closeout |
| `known-issues.yaml`, `known-issues.md`, `meu-status.yaml`, `meu-registry.md`, `docs/BUILD_PLAN.md`, the grouping's §6 row 105, `current-focus.md`, `docs/execution/metrics.md` | Through their tools, in row 8, H1-3, H2-2 and H2-3 |

## Out of Scope

| Item | Kind | Deferred-to MEU | Basis |
|---|---|---|---|
| The `Disclosure` default and its other call sites (TTS, Capture) | Kept | None | The home's Trigger row: "The change is at the Downloader's call site; the `Disclosure` default stays." |
| What Test Cookies says and does, and the SABR status text | Other session | MEU-169, MEU-170 (Session 104) | The grouping's Session 104 block |
| Emphasis on any other section (the options row, the TTS text box, the Convert drop zone, Settings) | Not asked | None | The home's Where row names three places |
| `HelpCard.tsx` uses a class `text-muted` that no token generates (three places) | Side finding | A new issue, registered in row 8 | D-1508 |
| Light theme: `text-error` on the page colour measures 4.47:1, below 4.5 | Side finding | A new issue, registered in row 8 | D-1508 |
| A second emphasis colour for the open panel | Not chosen | None | D-1503; the home says "built from the MEU-171 tokens" |
| An icon on the Advanced trigger | Not chosen | None | D-1504 |
| The 06 wireframe sketch of the Downloader | Kept | None | It already shows `Profile:` and the close-browser line; only the field table's two cells change |
| A manual look at the app | Not used | None | Mat, 2026-11-16 ("This should be done with framework and scripts!") |

## BUILD_PLAN.md Audit

`docs/BUILD_PLAN.md` and `.agent/context/meu-registry.md` are rendered from `.agent/context/meu-status.yaml`. Row 8 sets MEU-171 and MEU-172 to `ready_for_review` with `tools/meu_status.py update` and renders; H2-2 sets them to `approved` after the review. The check is `uv run python tools/meu_status.py render --check`. No count or description in `BUILD_PLAN.md` is edited by hand.

## Verification Plan

### 1. Baseline (row 0)

`baseline.ps1` prints `HEAD` (recorded, never compared with a pinned commit), `git status`, `git worktree list` and one host-load sample. It writes `baseline.sha`, `baseline-dirty.txt`, `baseline-dirty-hashes.json`, `baseline-scope.json` (each §Files Modified path, each "Read, never changed" path and each register file of §Project files to its SHA-256 or `absent`; row 8's `issue-resolve.py --expect-sha256` reads the `known-issues.yaml` entry), `baseline-eol.json` (per file: LF, CRLF or mixed with both counts) and `baseline-pins.json`, and copies the scope files and the 15 help files to `R/baseline-copies/`. It checks the free names: `AC-171.`, `AC-172.`, `emphasis-frame`, `--color-emphasis` and the five new test ids appear nowhere outside this plan folder, the proposal, the grouping and 11's two homes; D-1500 to D-1539 only in this plan folder and the grouping. It finds every anchor of §Goal by text (the two entry rows, the `help-card` section, the `Disclosure` call, the panel wrapper, the bare `cookie-profile` input, the two theme blocks, the `.outline-btn:hover` rule, the line that closes the MEU-46 `describe`), each exactly once. It writes `palette.json` from §Palette and `palette-choice.txt`, and records D-1500 as ruled, with Mat's words, in this plan's Decision Log. The tree is dirty at plan time with the triage, grouping and plan files of 2026-11-26, and at execution time with the uncommitted work of Sessions 104, 103 and 106; all of it is recorded, not touched.

### 2. Order

All three Reds first (rows 1 to 3), then the two Greens (rows 4 and 5), then the retake (row 6), then the Green E2E run (row 7), then canon (row 8). A Red row changes no product file and passes when the named tests fail by assertion (`red-check.py` for Vitest, `remote-check.py red` for the remote run). Expectations do not change in Green: rows 1 to 3 record the hashes of the test files and of the appended block, and later rows check them with `row-check.py red-unchanged`.

### 3. Dev PC checks

- Vitest through pwsh with `Set-Location 'P:\av-kit\ui'`: `npm run test -- <files>`.
- `npm --prefix ui run typecheck`; `npm --prefix ui run lint`; `npm --prefix ui run build`.
- `npm --prefix ui run help:shots` (row 6 only, after `host-wait.py`).
- `row-check.py` subcommands: `red-record` (rows 1 to 3: the hashes of the Red files and, with `--failed N`, the exact count of failed tests in the Vitest receipt), `red-unchanged`, `appended-only`, `pins-unchanged`, `palette`, `help-images`, `snapshot-paths`, `scope` (the gate's `scope-paths` step), `api-skip` (H1-4), `canon`, `register`; `eol-check.py` on every scope path.
- Row 8 writes two more plan-local scripts: `canon-edit.py` (S13) and `side-findings.py`, which adds each of the two D-1508 findings through `tools/issue_triage.py add` only when no open issue already holds it.

### 4. Electron E2E (rows 3 and 7)

Electron tests run only on mini-air, and `tools/e2e_remote.py run` runs the whole suite (238 tests in 30 spec files at the last recorded run). There are two runs (D-1507).

- **Snapshot.** `row-check.py snapshot-paths` lists every path that differs from `HEAD`, except paths under `docs/` and `.agent/`, which the host's build and suite do not read. It marks each path outside §Files Modified as `carried` (another session's uncommitted work, which the working tree's build needs). It refuses a path under `.agent/fleet/`. `snapshot-commit.py --out R/eea-row<n>-snapshot.json` builds the commit and `--verify` binds it; it moves no ref, index or `HEAD`.
- **Run.** `tools/e2e_remote.py check`, then `tools/e2e_remote.py run <commit>`. The row's evidence is the tool's last stdout line, `e2e-remote: <reason> exit=<n> run=<run-id> receipts=<folder>`, and that folder.
- **Red (row 3)**, taken when the two specs and the `test-ids.ts` block exist and no product file has changed. It passes as a Red only when the last line says `new-failures exit=40` and `remote-check.py red` finds, in the folder's `summary.json` and `host/report.json`, that every `new` entry is in one of the two new spec files with status `unexpected`, that the AC ids in `new` are exactly AC-171.7, AC-171.8, AC-171.9, AC-172.7, AC-172.8 and AC-172.9, and that each failed by an `expect` assertion and not by a timeout or a launch error.
- **Green (row 7)**, taken after row 6. Exit 0 is the only pass. `remote-check.py green` requires `new` to be empty and the titles that start with the six ids above, AC-159.2 to AC-159.5, AC-52.6, `AC-53.1/.2/.5` and `AC-53.2/.3/.4` to be `passed` (the two kept titles start with these combined ids; no title starts `AC-53.3` or `AC-53.4`).
- `host-busy` (22) and `host-locked` (23) mean wait and run again; they are never a pass. `build-stale` (27) is recorded and not retried in the session. After `poll-timeout` (30) the lock is kept: `collect <run-id>` or `release <run-id>`.

The help-image retake does not run on mini-air: the run book's tool has no `help:shots` path and copies back only results and logs, and the images must land in the working tree (D-1506).

### Session gate (H1-2)

`session-gate.ps1`, fail-fast, later steps printed `not_run`, last line `session-gate: all steps exit 0`:

| Stage | Steps |
|---|---|
| Identity | `identity.py` before and after (`tested_state`) |
| Static | `ui-types`, `ui-lint`, `task-contract`, `scope-paths`, `line-endings`, `home-path` (`tools/check_home_path.py`), `pins-unchanged`, `red-unchanged`, `appended-only`, `palette`, `help-images`, `canon`, `register`, the script selftests, `ruff format --check` and `ruff check` on this plan folder's Python |
| Targeted | Vitest on `entry-emphasis.test.ts`, `downloader-page.behavior.test.ts` and the §Test pins unit files |
| Fresh full | `ui-tests`, `ui-build`, `state-render`, `issues-render`, and `e2e-remote`: row 7's run folder holds exit 0 for a snapshot that `--verify` still binds (a changed snapshot path runs row 7 again, once) |
| Skipped, with reason | pytest, the `mcp-server` tests and the OpenAPI check: no file they read changes. The dev PC's `test:e2e`: grouping D-1411 puts Electron E2E on mini-air |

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
| S9 | Row 7 exits 40, or row 3 ends in anything but the Red of §Verification Plan 4 | A finding. If the `new` list names a kept page-measure test, change the frame's padding under a recorded execution decision and run the row again once. Never edit `tools/e2e_host/known-failures.json`, never edit the failing test, never retry to green |
| S10 | Mat names a candidate after row 4 | Change `palette-choice.txt` and the four values, then run rows 4, 6 and 7 again. No test changes |
| S11 | Mat answers D-1500 with "keep things as they are" | Stop. MEU-171 has no colour to build and MEU-172's panel has no tokens: a change of scope that needs a plan amendment |
| S12 | A help image is over 150 KB, or the privacy test fails after the retake | Stop; never hand-edit an image or the manifest |
| S13 | `canon-edit.py` cannot find one of its target texts exactly once (Session 104 or 106 rewrote the cell) | Re-read the cell, record an execution decision with the new target, never widen the edit |

## Decision Log

> [!NOTE]
> D-1500 was Mat's; it is **ruled A** under his 2026-11-26 go (recorded at row 0). D-1501 to D-1509 are autonomous, made under Mat's hand-over (USER_EXPLICIT 2026-11-18: 'make the decisions always the recommenations'). Each brief keeps a do-nothing option. The M items:
>
> - **M-1 clear.** No push, tag or release.
> - **M-2 clear.** No user data or secret is read; every Electron launch uses scratch app data.
> - **M-3.** D-1501 sets a new test floor (the 1.05 lightness step); handed to the agent.
> - **M-4 clear.** No API, IPC, preload, OpenAPI, setting or MCP change.
> - **M-5.** D-1500 is the palette, which triage D-1403 made Mat's; it stays open. D-1502 to D-1505 choose user-visible layout and texts; handed to the agent.
> - **M-6.** D-1503 and D-1504 (the home's wording against the issue's), D-1505 (the home's "default profile" against yt-dlp's source) and D-1509 (the grouping's `owns` list against its own files line); handed to the agent.
> - **M-7 clear.** No existing assertion changes. Every pinned test passes unchanged; one test file gains an appended block.
> - **M-8.** None now. "Keep things as they are" on D-1500 would be one (S11).
> - **M-10.** Starting execution is Mat's (`plan_to_exec_gate: human`).
> - **M-11 clear.** Nothing is skipped or waived; the dev PC's Electron run is replaced by the mini-air run that D-1411 rules.
>
> Carried from the grouping §8 and not restated: D-1410 (four sessions, order 104, 103, 106, 105), D-1411 (Human-approved: Electron E2E on mini-air), D-1412 (tiers and `owns` lists; no lanes), D-1413 (**ruled by Mat**, 2026-11-26: 'drafts stand'), D-1414 (one pass to plan drafts). Triage D-1403 to D-1405 are read from `known-issues.yaml`. Execution decisions take D-1510 to D-1539.

```yaml
decision_log:
  - id: D-1501
    stage: planning
    question: "What are the emphasis tokens called, how do components use them, and which measured floors does the unit test hold?"
    resolution: autonomous
    class: governance-value
    mandatory: [M-3]
    chosen: "A: two tokens, --color-emphasis and --color-emphasis-edge, in both theme blocks; one class, .emphasis-frame, beside .outline-btn, as the only way a component uses them; floors of 4.5:1 for fg, fg-muted and accent on the surface and for accent on its 12 % and 20 % tints, 3.0:1 for the edge against the page, and 1.05:1 for the surface against the page (EMPHASIS_TOKENS, EMPHASIS_FRAME, EMPHASIS_FLOORS)."
    source_tag: Research-backed
    precedents:
      - "docs/build-plan/11-page-layout.md §Entry section emphasis, Tokens, Not by hue alone and Contrast rows (triage D-1403)"
      - "ui/src/renderer/src/styles.css — .outline-btn is a class built on tokens, outside any layer"
      - "ui/tests/unit/light-accent-contrast.test.ts — AC-126.1 to AC-126.7 read styles.css and hold 4.5:1; plan docs/execution/plans/2026-11-08-light-accent-contrast"
    research:
      engine: native
      sources:
        - "https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast.html — 3:1 against adjacent colours for the visual information needed to identify a component; read 2026-11-26"
        - "https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html — Machado, Oliveira and Fernandes 2009, the simulation matrices used for the proposal; read 2026-11-26"
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) two tokens, one class and the floors above; (B) two tokens used through Tailwind utilities at each call site, with the text floor only; (C) keep things as they are (no token; a border and a tint written at each call site). The home asks for tokens in both themes and no raw colour in a component, which rules C out of the home but it stays the do-nothing option. B spreads four class strings over three files and lets a fifth site pick only one of the two tokens; one class keeps the surface and its edge together, and the edge is what carries the cue in greyscale. The 4.5 and 3.0 floors are WCAG's and the repository already tests 4.5. The 1.05 step is new: it is the smallest step any of the three measured candidates has in the light theme (1.09) with a margin, so it tells 'a surface' from 'the page colour' without forcing a darker light band. Weakness: 1.05 is a judgement, not a standard; a later palette with a smaller step would need Mat. Two-way: one constant in one test."
  - id: D-1502
    stage: planning
    question: "Exactly which elements get the frame, what shape is it, and what stays outside it?"
    resolution: autonomous
    class: product-preference
    mandatory: [M-5]
    chosen: "A: a full frame (surface, 1 px edge, 6 px radius, 0.75 rem padding) on the row that holds the URL field and its Add button, on the row that holds the channel field and its Add button, and on the How it works card's own section; status lines, error lines, hints under the rows and the options row stay outside, and no status-coloured text goes inside a frame (EMPHASIS_WHERE, STATUS_TEXT_GROUND)."
    source_tag: Local Canon
    precedents:
      - "docs/build-plan/11-page-layout.md §Entry section emphasis, Where row (Human-approved, D-1403): the URL section, the channel section and the How it works card on every page that has one"
      - "docs/build-plan/11-page-layout.md §Entry section emphasis, Accent and status row (G31)"
      - "docs/build-plan/11-page-layout.md §Queue scroll container rule and §Downloader Advanced gap (residual)"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) a full frame on the input row only; (B) a left bar and a tint, no full edge; (C) a frame around the whole add form (the URL row, the options and Advanced); (D) keep things as they are. Mat asked for the section where the URL is inserted, so the row with the field and its button is the smallest thing that is that section; C would tint the options too and leave the Advanced panel nothing to differ from. B's edge is on one side only, so in greyscale the other three sides rest on a 1.09 step. Keeping status text outside means no warning or error hue is ever read against the new surface, so no status contrast has to be re-measured. Weakness: the two rows grow by 26 px, and a page-measure test could object; S9 names the lever. Two-way: one class on three elements."
  - id: D-1503
    stage: planning
    question: "Does the open Advanced panel use the same emphasis surface as the URL section, or a second one?"
    resolution: autonomous
    class: source-conflict
    mandatory: [M-5, M-6]
    chosen: "A: the same frame, from the same two tokens, on the panel's content wrapper (ADVANCED_SURFACE)."
    source_tag: Local Canon
    precedents:
      - "docs/build-plan/11-page-layout.md §Downloader Advanced affordance, Open panel row (Human-approved, D-1404): 'a highlight surface that differs from the page background and from the other sections, built from the MEU-171 tokens'"
      - "docs/build-plan/11-page-layout.md §Entry section emphasis, Accent and status row: a colour that departs from the single-accent rule needs Mat's ruling"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) the same frame; (B) a second pair of tokens so the panel differs from the URL section too; (C) keep things as they are (no surface on the panel). The home's row reads two ways: 'differs from the other sections' could include the URL section, but the same row says the surface is built from the MEU-171 tokens, and there are two of those. Read together, 'the other sections' are the plain ones. B needs a second palette choice from Mat and a second hue on one page. The proposal shows the open panel in every candidate, so Mat sees A before he rules on the colour and one line from him changes it. Weakness: the URL row and the open panel look alike; the trigger between them and the panel's own fields tell them apart. Two-way: one class."
  - id: D-1504
    stage: planning
    question: "What makes the Advanced trigger read as a button that opens?"
    resolution: autonomous
    class: product-preference
    mandatory: [M-5, M-6]
    chosen: "A: the existing secondary button look (a tinted fill and accent text) and the Disclosure's own chevron, at the Downloader's call site only; no other icon (ADVANCED_TRIGGER)."
    source_tag: Research-backed
    precedents:
      - "docs/build-plan/11-page-layout.md §Downloader Advanced affordance, Trigger row (Human-approved, D-1404): 'a visible border or background and a chevron that shows open and closed. The change is at the Downloader's call site; the Disclosure default stays.'"
      - ".agent/context/known-issues.yaml DOWNLOADER-ADVANCED-LOOKS-LIKE-TEXT resolution_path: 'a bordered button with a chevron that turns when open'"
      - "ui/tests/unit/layout-primitives.test.ts AC-65.6 — the Disclosure default is ghost with no chevron"
    research:
      engine: native
      sources:
        - "https://www.nngroup.com/articles/accordion-icons — of the standard icons only the caret did better than no icon at saying 'this opens in place'; read 2026-11-26"
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) secondary fill and chevron; (B) the outline button and chevron, which is the issue's word 'bordered'; (C) keep things as they are (ghost, no chevron). The home accepts a border or a background, so both A and B meet it; the issue's path is narrower than the home and the home is the later text. A's fill is visible over the whole button, in both themes and in greyscale, where B rests on a 1 px line on the page colour; and the sabr and Test Cookies buttons inside the panel are already secondary, so the trigger matches what it opens. Both props exist, so the change is two words. Weakness: one more tinted button near the Add button; Add stays the only solid one. Two-way: two props."
  - id: D-1505
    stage: planning
    question: "What do the profile label, its hint and the browser note say, and where do they show?"
    resolution: autonomous
    class: source-conflict
    mandatory: [M-5, M-6]
    chosen: "A: label 'Profile'; hint 'Leave empty to let yt-dlp choose.'; note 'Close the browser first.' in muted text above Test Cookies; all three in Browser mode only. The home's phrase 'the browser's default profile' is corrected in 11 by the canon row (PROFILE_LABEL, PROFILE_HINT, BROWSER_NOTE)."
    source_tag: Research-backed
    precedents:
      - "docs/build-plan/11-page-layout.md §Downloader Advanced affordance, Profile row (Spec: 06 §Downloader Page; triage D-1405)"
      - "docs/build-plan/06-gui.md §Downloader Page — the wireframe's 'Profile:' label and the field table's 'Close browser first!' warning"
    research:
      engine: native
      sources:
        - ".venv/Lib/site-packages/yt_dlp/cookies.py (yt-dlp 2026.10.26) — with no profile named, _newest(_find_files(...)) takes the cookie database with the newest modification time (os.lstat(path).st_mtime) for Firefox and the Chromium-family browsers; its comment says 'take the most recently used one', but a file time is a heuristic, not the browser's record of use; _extract_safari_cookies reads fixed cookie-file locations; read 2026-11-26"
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) the three texts above; (B) the home's wording as written, with the hint 'Leave empty to use the browser's default profile.'; (C) keep things as they are (no label, no hint, no note). B tells the user something the code does not do: yt-dlp has no default profile. For Firefox and the Chromium-family browsers it takes the cookie database with the newest modification time, a file-time heuristic and not the browser's record of use, so on a machine with a work and a home profile it can be either; Safari reads fixed cookie-file locations. A hint that names a rule ('the profile the browser used last') would promise more than that heuristic keeps, so A's hint says who chooses, not how. The label is the spec's own word. The note keeps the spec's sentence with an article and a full stop, in muted text and not a warning colour, so it does not put a status hue on the new surface. Source conflict (the home against yt-dlp's source); handed. Weakness: the hint does not say which profile yt-dlp takes; a user who needs a particular one types its name. The hint stays true if upstream changes its rule. Two-way: three strings."
  - id: D-1506
    stage: planning
    question: "Where are the help images taken again?"
    resolution: autonomous
    class: two-way
    mandatory: none
    chosen: "A: on the dev PC, by the existing script, once, after both Greens and before the Green E2E run (row 6)."
    source_tag: Local Canon
    precedents:
      - ".agent/context/grouping/2026-11-26-ui-findings-and-auto-update-session-grouping.md Session 105: 'the help image retake on mini-air if the run book allows the retake there, else on the dev PC by script'"
      - ".agent/docs/e2e-remote-host.md and tools/e2e_remote.py — subcommands check, run, collect, release, summarize; the run copies back results and logs only"
      - "docs/build-plan/06-gui.md §Help quick start (residual), Images and Drift rows; .agent/docs/commands.md — npm --prefix ui run help:shots"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) dev PC by script; (B) add a help-shots path to the remote tool and copy the images back; (C) keep things as they are (no retake). The run book does not allow the retake on the host: the tool has no such subcommand and brings back no product file, and the images must land in the working tree. B is a tooling change outside this session's files. C leaves seven images that show the old pages, which the home's Help images row rules out. Taking them once, after both Greens, means one retake carries both changes. Weakness: one Electron launch on the dev PC, where the grouping prefers the host; host-wait.py guards the load. Two-way: the script rewrites the same files."
  - id: D-1507
    stage: planning
    question: "What shape do the Electron tests take, and what does the snapshot sent to the host hold?"
    resolution: autonomous
    class: two-way
    mandatory: none
    chosen: "A: two new spec files, each test in both themes by toggling the dark class; one Red run and one Green run on the host; the snapshot holds every path that differs from HEAD outside docs/ and .agent/, with other sessions' paths marked carried."
    source_tag: Local Canon
    precedents:
      - "grouping §8 D-1411 (Human-approved): Electron E2E on mini-air during execution"
      - "docs/execution/plans/2026-11-20-e2e-devpc-clipboard/snapshot-commit.py — every scope path must differ from HEAD; moves no ref"
      - "ui/tests/e2e/help-quick-start.test.ts — the theme switch and the help card locator"
      - "ui/tests/e2e/downloader-advanced-gap.test.ts — opening the panel and walking the cookie modes"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) as chosen; (B) add the checks to the existing gap and queue specs; (C) keep things as they are (unit tests only). The home's Tests rows ask for Electron proof in both themes, which rules C out of the home. B would edit pinned specs. Sessions 104, 103 and 106 run first and do not commit, so the working tree the host must build holds their product changes too, some in the same file; a snapshot of this plan's paths alone would not build the tree that was tested on the dev PC. docs/ and .agent/ are left out so that row 8's canon edits do not unbind the Green run. Weakness: a failure in another session's carried work shows up in this session's run; remote-check.py names the file of each new failure so it is told apart. Two-way: the snapshot moves no ref."
  - id: D-1508
    stage: planning
    question: "What happens to the two things found beside the work?"
    resolution: autonomous
    class: two-way
    mandatory: none
    chosen: "A: register both as new issues in row 8 and fix neither here: HelpCard's text-muted class that no token generates, and the light theme's error text at 4.47:1 on the page colour."
    source_tag: Local Canon
    precedents:
      - "AGENTS.md — out-of-scope findings are registered, not fixed in passing"
      - "C:/Temp/av-kit/2026-11-26-plans/s105/plan-contrast.txt — error text on the page: 4.53 dark, 4.47 light"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) register both; (B) fix both here; (C) keep things as they are (say nothing). Neither is in the home's rows. Fixing the error colour changes a status token that every page uses and that AC-126 sits beside; fixing text-muted changes how three lines of every help card look. Each deserves its own row and its own test. C loses two measured facts. Row 8 searches the register first and adds an issue only if none holds the same finding. Two-way: an issue can be closed."
  - id: D-1509
    stage: planning
    question: "May this plan change paths that its owns list does not name?"
    resolution: autonomous
    class: source-conflict
    mandatory: [M-6]
    chosen: "A: yes, for the paths in the Lane Ownership table only: the test files, the id registry, two cells of 06 and the closeout registers."
    source_tag: Local Canon
    precedents:
      - ".agent/context/grouping/2026-11-26-ui-findings-and-auto-update-session-grouping.md Session 105 files line: a contrast test that reads styles.css, the Downloader tests, the help specs; 'Docs: 11 (the two homes), 06 §Downloader Page'"
      - "grouping §8 D-1412: tiers and owns lists; this session is tier 3"
      - "docs/execution/plans/2026-11-26-ytdlp-challenge-and-cookie-test/implementation-plan.md D-1467 — the same question for Session 104, answered the same way"
    research:
      engine: none
      sources: []
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. Options: (A) change the named paths; (B) change only listed paths, which leaves the homes' Tests rows and the 06 cells undone; (C) keep things as they are and stop for a corrected list. The grouping's own block for this session names the tests and the 06 section, and its list leaves them out; the block is the fuller text. The list exists to keep two sessions out of one file at one time, and tiers already do that here: this session runs last. Each shared file is touched by an append or by a two-cell edit that refuses when its target is not found exactly once. Weakness: the list and the plan differ until the grouping is corrected; the report says so. Two-way: every edit is small and named."
  - id: D-1500
    stage: planning
    question: "Which colour marks the URL sections, the How it works card and the open Advanced panel?"
    resolution: human
    class: product-preference
    mandatory: [M-5]
    chosen: "A: the accent wash. Dark #323d4a with edge #5e93a3; light #e8edf2 with edge #427c90 (palette-choice.txt holds A)."
    source_tag: Human-approved
    precedents:
      - "triage D-1403 made the palette Mat's; the brief below recommended A and said a go without a named candidate starts on A"
    reasoning: "Mat said go for the remaining executions and to take the primary recommendations without stopping, and named no candidate; the brief's own rule makes that A. Recorded at row 0 (2026-11-28)."
    human_message_reference: "Mat, 2026-11-26: 'drafts stand, go for 104 after the reviews finish and then execute rest as you see fit. Use HDP for decisions and pick recommendations as expect and do not stop for human decisions on techincal metters that are settled as primary recommendation for any of the 4 executions.'"
  - id: D-1510
    stage: execution
    question: Which copies of the plan-local scripts does row 0 start from?
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "Session 106's adapted copies (2026-11-26-app-auto-update) of red-check.py, identity.py, eol-check.py, issue-resolve.py, crlf.py and snapshot-commit.py, and Session 104's host-wait.py with its load-run.py (2026-11-26-ytdlp-challenge-and-cookie-test), each with this plan's folder, receipts and scope; row-check.py, remote-check.py and baseline.ps1 written in the shape of Session 106's."
    source_tag: Local Canon
    precedents:
      - "Session 106 D-1556: the same choice of the newest adapted copies over the named originals"
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The logic is the named sources' (2026-11-22-tray-show-and-baseline-fixes, 2026-11-20-e2e-devpc-clipboard); the later copies carry the fixes made since (the definition-only reserved-id rule, --changed-scope, the ruff-clean lines). Session 106 has no host-wait.py, so Session 104's is the newest."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1511
    stage: execution
    question: "The plan says the main E2E suite is 238 tests in 30 spec files; Session 106 left it larger (266 in its handover; 260 in 34 files at run r20261127T170013Z-02ecd38). What do rows 3 and 7 check?"
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "No count. remote-check.py reads the run's own summary.json: red binds the new list to the six AC ids in the two new files, green binds an empty new list and the named title prefixes; the counts are printed and recorded in the handoffs as measured."
    source_tag: Local Canon
    precedents:
      - "implementation-plan.md §Verification Plan 4 states the Red and Green conditions by AC id and title, not by count"
      - "aau-next-session-prompt.md: 'The main suite is now 266 tests (Session 105's plan says 238 in 30 spec files)'"
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The 238 was a description, not a gate; any count the plan fixed would go stale with the next session's tests. A Red that names only the six new ids and a Green with no new failure hold whatever the size of the suite."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1512
    stage: execution
    question: What does remote-check.py red accept as a failure by an expect assertion?
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "The first error message of the failing result names expect( and does not say Test timeout of, Timed out, a launch, a closed target or ECONN. A retried locator expectation that times out is refused as well: the plan asks each first assertion to be a plain expect on a value read once."
    source_tag: Local Canon
    precedents:
      - "implementation-plan.md §Verification Plan 4: each failed by an expect assertion and not by a timeout or a launch error"
      - "task.md row 3: each test's first assertion is a plain expect on a value read once"
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The stricter reading is the plan's own words; a looser one would let a missing element pass as Red."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1513
    stage: execution
    question: Does AC-171.4's raw-colour check refuse the transcript remove dialog's inline scrim, rgba(0,0,0,0.6)?
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "No. The check refuses a hex, rgb(, hsl( or oklch( as the AC lists them, word-bounded, so rgba( is outside it; the scrim is not an entry section and no row of this plan touches it."
    source_tag: Local Canon
    precedents:
      - "AC-171.4: no hex, rgb(, hsl( or oklch( colour in the three files"
      - "§Files Modified: TranscriptPage.tsx, the channel row; one id"
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The AC's literal list keeps the scope the plan approved; widening it would force an unplanned product edit."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1514
    stage: execution
    question: Row 8 sets the grouping's row 105 from `planning` to `executed (Session 105)`, but the cell reads `plan approved (round 2)`. Does canon-edit.py replace that cell?
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "Yes. canon-edit.py replaces `planning`, `planned` or `plan approved (round 2)` with `executed (Session 105)`, and still refuses any other cell (S13)."
    source_tag: Local Canon
    precedents:
      - "Session 106's canon-edit.py accepts `plan approved (round 3)` for its row 106, the text the orchestrator wrote after that plan's approval"
      - "Grouping §6 row 105: `plan approved (round 2)`, written after this plan's approval"
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The cell moved on after the plan was written; the row's intent is the executed status, and refusing would leave the grouping stale with no other owner to change it."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1515
    stage: execution
    question: Row 7's Green run r20261128T142224Z-53eb5b6 ended new-failures exit=40 on the new spec test AC-171.7. S9 forbids editing the failing test or retrying, and the test is not a kept page-measure test, so the padding lever does not apply. What does the row do?
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "Mark row 7 `[B]` (reason human-decision, block B-7, follow-up D-1516) and stop: row 8 and every H1 row depend on row 7's exit 0. The product files, the canon and register scripts, the gate and the dispatch drafts stay prepared and unrun."
    source_tag: Local Canon
    precedents:
      - "Plan §Stop Conditions S9: a finding; never edit the failing test, never edit known-failures.json, never retry to green"
      - "task.md §Evidence-First: `[B]` (c) a human-decision gate, with a durable decision link"
    reasoning: "Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations'. The assertion at entry-emphasis.test.ts:103 read the dark edge rgb(94, 147, 163) in the light pass, after the background had matched the light surface on the line before, so the root regained `dark` between two reads. The likely writer is the app's own boot load of /settings/ui (ui/src/renderer/src/lib/theme.ts useSyncDocumentTheme): after a 503 FETCH_FAILED it reports settled, lets the route render and retries, and a later answer applies the stored theme (dark by default) over the class the test toggled. The product CSS is right: AC-171.8 and the six AC-171.9 tests passed on the same frame in the same run. The fix is in the test's setup (wait for that load before toggling, S3), which S9 forbids here without Mat's word, so the row is a human-decision gate rather than a defect to work round."
    human_message_reference: "Mat, USER_EXPLICIT 2026-11-18, 'make the decisions always the recommenations'"
  - id: D-1516
    stage: execution
    question: "May the emphasis E2E tests wait for the app's own theme load before they switch themes, and then row 7 run once more on a new snapshot?"
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "A, ruled by the coordinator on 2026-11-28. `setDark` in ui/tests/e2e/entry-emphasis.test.ts and ui/tests/e2e/downloader-advanced-affordance.test.ts first waits until the root's `colorScheme` is set, which on a fresh scratch root only the boot GET /settings/ui answer does (no mirror exists); no fixed sleep, no retry around an assertion, no expectation and no product file changed. The two files are re-recorded as Red row 7-D1516 so red-unchanged binds the new bytes and the row 3 copies stay for the diff. One new snapshot and one row 7 run; a second failure stops the session. This departs from S9 ('never edit the failing test') under the ruling. Option B, a late boot answer overriding a theme already on screen, goes to the register through side-findings.py as BOOT-THEME-LATE-ANSWER-OVERRIDES for Mat; it is not fixed here."
    source_tag: Local Canon
    precedents:
      - "Plan §Stop Conditions S3: fix the test setup; never edit an expectation in Green"
      - "Coordinator's code read: ui/src/renderer/src/lib/theme.ts:147-153 sets settled on a retryable FETCH_FAILED while the retry continues, and the later success applies the stored theme"
    reasoning: "Handed to the agent: Mat, 2026-11-26, USER_EXPLICIT: 'drafts stand, go for 104 after the reviews finish and then execute rest as you see fit. Use HDP for decisions and pick recommendations as expect and do not stop for human decisions on techincal metters that are settled as primary recommendation for any of the 4 executions.' The coordinator ruled A, the brief's recommendation, and confirmed the cause in code. The wait changes only when the test toggles the theme; every assertion stays as written, so the run still proves AC-171.7 to AC-171.9 and AC-172.7 to AC-172.9."
    human_message_reference: "Mat, 2026-11-26, USER_EXPLICIT, 'drafts stand, go for 104 after the reviews finish and then execute rest as you see fit'; coordinator ruling on D-1516, 2026-11-28"
  - id: D-1517
    stage: execution
    question: "The first H1-2 gate run stopped at ui-tests: two tests in tests/unit/capture-tool-flow.behavior.test.ts, a file this session does not change, failed (AC-143.18 timed out at Vitest's 5 s limit; AC-143.19 then found no crop bar) while the PC's load sampled 59 to 91 %; may the whole gate run again, and on what condition?"
    resolution: autonomous
    class: technical
    mandatory: []
    chosen: "A: keep the first run's receipts as eea-gate-h1-r1.txt and eea-D6-*-r1.txt; wait until host-wait.py reports the load under its 50 % limit; run the display probe again (D-1594); then run the whole gate again, unchanged, once. No test is excused, deselected or given a longer timeout. If the second run fails in any step, stop and report it."
    source_tag: Local Canon
    precedents:
      - "D-1438 (Session 103) — the same rerun after main-process files timed out under another gate's load"
      - "eea-D6-ui-tests-r1.txt — 'Tests  2 failed | 1814 passed (1816)': AC-143.18 'Error: Test timed out in 5000ms.', AC-143.19 'capture-crop-bar: expected null not to be null'"
      - "eea-h12-diag-capture-tool-flow.txt — the same file alone: 'Tests  45 passed (45)', 'Duration  19.87s'"
      - "eea-h12-hostwait.txt — samples 63.7 %, 90.7 %, 59.0 %, then 'host-wait: ok (18.7 %, limit 50 %)'"
      - "eea-row5-full.txt — the same tree's full run: 'Tests  1816 passed (1816)'"
    research: { engine: none, sources: [] }
    reasoning: "Handed to the agent: Mat, 2026-11-26, USER_EXPLICIT: 'drafts stand, go for 104 after the reviews finish and then execute rest as you see fit. Use HDP for decisions and pick recommendations as expect and do not stop for human decisions on techincal metters that are settled as primary recommendation for any of the 4 executions.' Options: (A) rerun the whole gate once after the load falls, with the first receipts kept; (B) raise the file's timeout, which changes a test outside this plan's files and hides a real slow-down; (C) keep things as they are: stop with H1-2 unproven for a cause outside the session. The file's only link to this session is HelpCard's class name, which jsdom does not style; it passes alone and passed in row 5's full run of the same tree, so the failure measures the PC's load. Weakness of A: one more full run; a second failure is not excused, it stops the session."
    human_message_reference: "Mat, 2026-11-26, USER_EXPLICIT, 'drafts stand, go for 104 after the reviews finish and then execute rest as you see fit'"
open_decisions: []
```

Expert pass: inline, not independent.

### D-1500: Which colour marks the URL sections, the How it works card and the open Advanced panel?

**I recommend A: the accent wash — the app's own cyan, washed down to a quiet surface with a clearer cyan edge.** It adds no new colour to the app, so nothing competes with the warning, pending and error colours, and it keeps the largest step from the page in the dark theme (1.29) with an edge that stays above 4:1 in every simulated kind of colour vision and in greyscale. It can fail in one way: in the dark theme the surface is the same value as the fill of the Downloading and Processing pills, so a pill and a section share a tint. Changing the choice later means changing four colour values; no test changes.

- B: the neutral band — a muted blue-grey surface with a slate edge. The safest for colour vision, because its little hue is the page's own and the filters barely change it, and its edge is a little stronger (4.52 dark). It guides the eye less: it reads as "a panel", not as "start here".
- C: the violet wash — a second accent. It is the most distinct from everything else on the page, and it is the one that breaks the one-accent rule the app follows today; its dark edge is the weakest of the three (3.69).
- D: keep things as they are: the URL rows and the card stay on the page colour with the 1.56:1 border. The work on the Advanced button and the profile label would then need the plan changed, because the open panel's surface is built from these colours.

If you say go without naming a candidate, the work starts on A.

Refs: `docs/proposals/2026-11-26-entry-emphasis-and-advanced-mockup.html`; `docs/build-plan/11-page-layout.md` §Entry section emphasis, Proposal and Accent and status rows; `C:/Temp/av-kit/2026-11-26-plans/s105/plan-contrast.txt`; triage D-1403; G26, G31, G32; M-5.

### D-1516: May the emphasis tests wait for the app's own theme load before they switch themes?

Row 7's Green run `r20261128T142224Z-53eb5b6` passed 276 of 277 tests. The one failure, AC-171.7, read the dark border colour in the light pass. The background on the line before had already matched the light surface, so the app put `dark` back on the page between the two reads. The likely writer is the app's start-up theme load: after a failed first attempt it lets the page show and tries again, and the late answer applies the stored theme (dark) over the one the test chose. The colours themselves are right: AC-171.8 and the six AC-171.9 tests passed on the same frame.

**I recommend A: let the test wait for that load before it switches themes, then run row 7 once on a new snapshot.** **Ruled A by the coordinator on 2026-11-28 under Mat's hand-over; see the Decision Log.** Only `setDark` in `ui/tests/e2e/entry-emphasis.test.ts` changes; every expectation stays as it is (S3).

- B: as A, and also stop a late start-up answer from overriding a theme already on screen. That is a product change outside this plan; it would go in the register as its own issue.
- C: keep things as they are: row 7 stays `[B]`, row 8 does not run, MEU-171 and MEU-172 stay in progress, and the session does not reach review.

Refs: S9 and S3 (§Stop Conditions); D-1515; `ui/src/renderer/src/lib/theme.ts` `useSyncDocumentTheme`; task.md B-7.

### D-1501 to D-1509

Recorded above as autonomous. In plain words: two colour tokens and one class, with measured floors (D-1501); the frame goes on the row with the field and its button, and status text stays off it (D-1502); the open panel uses the same surface (D-1503); Advanced becomes a tinted button with a chevron (D-1504); the label says `Profile`, the hint says an empty field lets yt-dlp choose (it takes the newest cookie database by file time for Firefox and Chromium-family browsers, a heuristic and not the browser's record of use, and reads fixed locations for Safari), and the note says to close the browser (D-1505); the help images are retaken on the dev PC by script (D-1506); two new Electron specs run on mini-air from a snapshot (D-1507); two side findings are registered, not fixed (D-1508); and the plan changes the test files, the id registry and two cells of 06 although the ownership list does not name them (D-1509). For each, "keep things as they are" was an option and its cost is in the entry's reasoning.

## Research References

- WCAG 2.1 Understanding 1.4.11 Non-text Contrast: <https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast.html> (3:1 against adjacent colours). Receipt `plan-research-wcag.txt`.
- Machado, Oliveira and Fernandes (2009), "A Physiologically-based Model for Simulation of Color Vision Deficiency": <https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html>. Receipts `plan-research-cvd.txt`, `plan-research-cvd-2.txt`.
- Nielsen Norman Group, "Accordion Icons": <https://www.nngroup.com/articles/accordion-icons> (the caret is the safest icon for "opens in place"). Receipt `plan-research-disclosure.txt`.
- yt-dlp 2026.10.26, `yt_dlp/cookies.py` in `.venv` (with no profile named: the newest cookie database by file time for Firefox and Chromium-family browsers; fixed locations for Safari). Receipt `plan-ytdlp-profile.txt`.
- Local: `ui/tests/unit/light-accent-contrast.test.ts` (the contrast model); `.agent/docs/emerging-standards.md` G1, G26, G31, G32; `.agent/docs/e2e-remote-host.md`.

## Planning receipts

All under `C:/Temp/av-kit/2026-11-26-plans/s105/`, read-only against the repository:

| Receipt | What it shows |
|---|---|
| `contrast.py`, `plan-contrast.txt`, `plan-contrast.json` | The measured ratios of the three candidates in both themes, the simulations, the no-change values and the calibration |
| `explore.py` | How the candidate values were derived |
| `build-mockup.py`, `plan-mockup-build.txt`, `mockup-full.png`, `mock-*.png` | The proposal's build and the renders used to check it |
| `plan-precedent-sweep.txt` | The emphasis, tint and `Disclosure` uses in `ui/src` |
| `plan-research-wcag.txt`, `plan-research-cvd.txt`, `plan-research-cvd-2.txt`, `plan-research-disclosure.txt` | The research as read |
| `plan-ytdlp-profile.txt` | yt-dlp's profile choice in the installed source |
| `build-task.py`, `plan-task-build.txt` | How `task.md` was written: the step chains come from one helper, so each redirect is followed by its capture |
| `plan-task-lint.txt` | `tools/lint_task_contract.py` on `task.md`: `OK: 26 row(s)`, 24 checked and 2 `view_file` rows exempt (H1-5, H2-1) |
| `decision-probe.py`, `plan-decision-probe.txt` | The closeout validator's `decision_sources` reader on this plan's Decision Log. With the grouping, and with the grouping and the register, it reads D-1501 to D-1509 as `planning`; the plan alone is refused by design (HDP-18: the grouping must be passed too), which is why the receipt's exit code is 1. D-1500 sits in `open_decisions` and is not read as a decision until row 0 records Mat's answer |

**GUI compliance (create-plan Step 4A).** `docs/gui-element-reference.md`, `docs/gui-button-index.md`, `docs/gui-input-field-index.md`, `docs/gui-output-index.md` and `.agent/docs/gui-standards-enforcement.md` are absent: `gui-refs-not-shipped`, as the step provides. The emerging standards that are shipped were checked: G1 (the trigger is a real button with a visible affordance, AC-172.1 and AC-172.7), G26 (not by hue alone, AC-171.3), G31 (one accent; §Palette), G32 (tokens, no raw colour, AC-171.1 and AC-171.4) and E2 (the Electron tests are written in row 3, run Red there and Green in row 7).

**Proposed commit message** (LF, no AI attribution trailer; Mat commits or directs it):

```text
feat(ui): mark the URL sections and How it works with an emphasis surface and make Advanced read as a button (MEU-171, MEU-172)

The row where a URL is pasted on the Download and Transcript pages and the
How it works card on all six pages now sit on an emphasis surface with an
edge. The surface and the edge are two new theme tokens, set for the dark and
the light theme and used through one class. A unit test reads styles.css and
holds 4.5:1 for text on the surface, 3:1 for the edge against the page and a
lightness step, so the emphasis does not rest on hue. The Downloader's
Advanced control is a tinted button with a chevron that turns when it opens,
and its open panel uses the same surface. The browser profile field has a
Profile label and a hint that an empty field lets yt-dlp choose, and Browser
mode shows a note to close the browser first. The help
images are taken again by script. No test id is removed or renamed; the
Disclosure default, the queue scroll container and the 16 px gap under
Advanced hold. No API, IPC, setting or MCP change.
```

## Validation stage contract

| Stage | Checks | Where |
|---|---|---|
| Plan review | This plan, `task.md` and the proposal, against Mat's request, the two homes in 11, 06 §Downloader Page and the code reads above | `eea-plan-2026-11-26-entry-emphasis-and-advanced` (dispatched by the orchestrator) |
| Row checks | Each row's validation command | `task.md` |
| Session gate | §Session gate | H1-2 |
| Execution review | The delta from `baseline.sha` in the §Files Modified paths, against AC-171.1 to AC-171.11 and AC-172.1 to AC-172.11 | `eea-execution-2026-11-26-entry-emphasis-and-advanced` |
