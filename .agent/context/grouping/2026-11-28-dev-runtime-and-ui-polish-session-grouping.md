# 2026-11-28 dev runtime and UI polish · Session grouping

> **Source:** Mat's messages of 2026-11-28 from the dev app.
> - "register this issues": the add status should sit above Advanced; adding a video with Firefox cookies fails; the queue controls should be left-aligned with a slight background; "What happened to the udpdate feature? … it should be next to the Window dropdown menu in About dropdown". Then "the controls alignement to the left applies to Conver and Download pages" and "transcript is already correct".
> - A screenshot of Settings > Dependencies reading "missing JavaScript runtime", with "there should be link to download like for eSpeak NG".
> - "run triage", then "run session grouping".
> **Generated:** 2026-11-28
> **Method:**
> - Triage (`.agent/workflows/issue-triage.md`), 2026-11-28: five issues registered from Mat's reports, each after the code was read for its cause, and eight issues classified (D-1601 to D-1608): Mat's five, Session 105's two findings and one candidate promoted to open. `verify --deep` reported no findings; `triage --output` and `render` were rerun, and the RULE-3 line-ending step left the three register files CRLF. Receipts: `C:/Temp/av-kit/2026-11-28-triage/`.
> - Stage A: six MEUs, MEU-175 to MEU-180, registered through `tools/meu_status/model.py`, with homes in 02, 11, 10, 07 and 06 and six matrix rows (`stage_a.py`, receipt `stage-a.txt`; three source cells corrected by `source_fix.py`). `meu_status.py render --check` passes, and the three rendered files were put back to CRLF (`crlf_stage_a.py`).
> - Stage B: two sessions (D-1610). The triage tool's two buckets are by component; this grouping is by shared files and by the human gate.
> **Origin:** the 2026-11-26 grouping is fully executed and committed (Sessions 104, 103, 106, 105: `e5028a3`, `5e4ec2f`, `0bbb6cf`, `b4d11f3`). Before this pass `meu_status.py next` read `No pending+unblocked MEUs found.`
> **Status:** Active. This is a reversible draft, not a gate.
> **Parallel work:** only the `main` worktree exists, at `b4d11f3`. The tree holds this pass's files and nothing else. This grouping claims D-1609 to D-1619, Sessions 107 and 108 and MEU-175 to MEU-180. Each plan has its own decision ids: Session 107 D-1620 to D-1659, Session 108 D-1660 to D-1699.

---

## 1. MEU / scope summary

| MEU | Slug | Covers (issue) | Layer | Depends on |
|-----|------|----------------|-------|------------|
| MEU-175 | `infra-dev-js-runtime` | `DEV-APP-NO-JS-RUNTIME` | API wiring (`bundled_deno`), Health source, README build steps | MEU-141 |
| MEU-176 | `gui-js-runtime-download-link` | `SETTINGS-JS-RUNTIME-NO-DOWNLOAD-LINK` | renderer: Settings dependency row | MEU-141, MEU-175 |
| MEU-177 | `gui-downloader-add-status-position` | `DOWNLOADER-ADD-STATUS-BELOW-ADVANCED` | renderer: Downloader add form | MEU-159, MEU-172 |
| MEU-178 | `gui-queue-toolbar-start` | `QUEUE-TOOLBAR-RIGHT-ALIGNED` | renderer: shared queue toolbar and header, theme tokens | MEU-155, MEU-171 |
| MEU-179 | `app-menu-update-entry` | `APP-MENU-NO-UPDATE-ENTRY` | main process: application menu; renderer: Updates card | MEU-174 |
| MEU-180 | `gui-theme-text-and-boot` | `HELPCARD-TEXT-MUTED-NO-TOKEN`, `LIGHT-ERROR-TEXT-BELOW-AA`, `BOOT-THEME-LATE-ANSWER-OVERRIDES` | renderer: help card, theme tokens, boot theme hook | MEU-94, MEU-126, MEU-171 |

Build-plan homes:

- [02](../../../docs/build-plan/02-infrastructure.md#dev-js-runtime-residual), a `## Residuals registered 2026-11-28` section: MEU-175 and MEU-176, matrix 2.13 and 2.14.
- [11](../../../docs/build-plan/11-page-layout.md#downloader-add-status-position-residual), a `## Residuals registered 2026-11-28` section: MEU-177, matrix 11.17.
- [10](../../../docs/build-plan/10-queue-card-ui.md#queue-toolbar-start-residual), a residual section at the end, as the file's other residuals: MEU-178, matrix 10.13.
- [07](../../../docs/build-plan/07-distribution.md#app-menu-update-entry-residual), a `## Residuals registered 2026-11-28` section: MEU-179, matrix 7.12.
- [06](../../../docs/build-plan/06-gui.md#theme-text-and-boot-residual), a residual section after §Help quick start: MEU-180, matrix 6.24.

`MEU-180` closes three issues. All three are small theme fixes found by Session 105 (two in its plan read, one in its E2E run), and they share the contrast test and the theme E2E.

Issue → disposition traceability (every issue open, mitigated or dismissed at the start of this pass):

| Issue | Status · category | Disposition |
|-------|-------------------|-------------|
| `DEV-APP-NO-JS-RUNTIME` | open · MEU-NEW P2 (new) | Session 107, MEU-175 (D-1601, D-1610) |
| `SETTINGS-JS-RUNTIME-NO-DOWNLOAD-LINK` | open · MEU-NEW P3 (new) | Session 107, MEU-176 (D-1602, D-1610) |
| `APP-MENU-NO-UPDATE-ENTRY` | open · MEU-NEW P3 (new) | Session 107, MEU-179 (D-1605, D-1610) |
| `DOWNLOADER-ADD-STATUS-BELOW-ADVANCED` | open · MEU-NEW P3 (new) | Session 108, MEU-177 (D-1603, D-1610) |
| `QUEUE-TOOLBAR-RIGHT-ALIGNED` | open · MEU-NEW P3 (new) | Session 108, MEU-178 (D-1604, D-1610) |
| `BOOT-THEME-LATE-ANSWER-OVERRIDES` | open · MEU-NEW P3 (promoted from candidate) | Session 108, MEU-180 (D-1608, D-1610) |
| `HELPCARD-TEXT-MUTED-NO-TOKEN` | open · MEU-NEW P4 | Session 108, MEU-180 (D-1606, D-1610) |
| `LIGHT-ERROR-TEXT-BELOW-AA` | open · MEU-NEW P4 | Session 108, MEU-180 (D-1607, D-1610) |
| `TOOLING-RUFF-TOOLS-UNCLEAN` | open · TECH-DEBT P4 | Not grouped (D-1300, D-1371): no session here changes `tools/issue_triage*` or `tools/meu_status*` |
| `CAPTURE-TEXT-PLATE-METRICS-RESIDUAL` | open · TECH-DEBT P4 | Not grouped (D-1260) |
| `CAPTURE-E2E-LAUNCH-TEARDOWN-HANG` | open · MONITORING P4 | Not grouped: no session here runs the capture E2E. D-1197's reopen rule governs a recurrence |
| `E2E-TRANSCRIPT-SEAM-RELOAD-FLAKE` | open · MONITORING P4 | Watch item of Session 108, whose theme E2E reloads pages |
| `E2E-CLIPBOARD-PRIMER-EMPTY` | open · MONITORING P4 | Watch item of Session 107, whose Copy link E2E reads the clipboard; D-1301's close bar governs |
| `TRANSCRIPT-ADD-CHANNEL-422` | open · MONITORING P4 | Not grouped: not seen again |
| `CAPTURE-JOURNAL-VOLATILE` | open · DEFER P4 | Not grouped: deferred by its own ruling |
| `TTS-JA-ZH-G2P-EXTRAS` | open · DEFER P4 | Not grouped (D-229) |
| `TTS-ESPEAK-LIVE-PATH-UNVERIFIED` | open · BLOCKED P3 | Not grouped: eSpeak NG still absent (D-230; Mat's install) |
| `FFMPEG-LIBDVDCSS-BUNDLED` | open · CLOSE P2 | Not grouped: an accepted risk (D-266) |
| `MCP-ELICITATION-VSCODE-AUTO-DECLINE` | mitigated · UPSTREAM P3 | Not grouped (D-232) |
| `TOOLING-SHARED-REGISTRY-COUPLING` | mitigated · TECH-DEBT P2 | Not grouped (D-912) |
| `TTS-VOICE-SELECT-LAYOUT-JUMP` | dismissed | Not grouped: the dismissal stands. Mat's recheck of 2026-10-09 did not reproduce it (USER_EXPLICIT 2026-10-09 '1. no') |
| `TTS-PYTORCH-RUNTIME-SETTINGS-DOWNLOAD` | dismissed | Not grouped: the dismissal stands. Mat's ruling of 2026-11-04 keeps PyTorch out of installed builds (D-217, D-236, D-237) |

Seven active issues link to MEUs that are complete (`verify` lists them). Each has its own non-MEU disposition above, and none is reopened by this grouping.

Mat's cookie report is answered inside `DEV-APP-NO-JS-RUNTIME`: the browser is not the cause, and the installed app is not affected, because it ships Deno. Until Session 107 lands, the dev app works in cookie mode if the Deno path in Settings is set to `packaging/deno-win64/deno.exe`.

Items that stay Mat's: D-1200 (the FFmpeg upstream report, M-12), D-1543 and D-1544 (Session 106's trust and outbound statements), and the first release that carries the feed files. No session here tags, uploads or publishes.

---

## 2. Dependency graph + critical path

```
MEU-141 (yt-dlp JS runtime) ─► MEU-175 (dev JS runtime)
MEU-141, MEU-175 ─► MEU-176 (JS runtime download link)                     Session 107
MEU-174 (in-app update) ─► MEU-179 (app menu update entry)

MEU-159, MEU-172 (Advanced gap, affordance) ─► MEU-177 (add status position)
MEU-155, MEU-171 (pause feedback, emphasis tokens) ─► MEU-178 (toolbar start)   Session 108
MEU-94, MEU-126, MEU-171 (theme sync, light contrast, emphasis) ─► MEU-180 (theme text and boot)
```

**Critical path:** every prerequisite outside this grouping is approved. The one chain inside it, MEU-175 before MEU-176, is within Session 107. The two sessions depend on no MEU of each other.

**Why MEU-176 depends on MEU-175:** both change the missing runtime row in Settings. MEU-175's dev guidance and MEU-176's link are one text block, so the row is planned once, guidance first.

**Parallel tiers:** see `## Session Ownership`. The two sessions share no product file. Both may change `docs/build-plan/06-gui.md`, so Session 108 is tier 2 and executes after 107.

**Shared files (every session's closeout):** `known-issues.yaml`, `meu-status.yaml` and its two rendered files, `docs/execution/metrics.md`, `current-focus.md` and this grouping's §6 rows. These are why execution is one session at a time on `main` (D-1412).

---

## 3. Recommended grouping — 2 sessions (107 and 108)

Plans can be written in parallel. Execution is one session at a time: 107 first, because it holds the P2 issue and has no human gate; then 108, which needs Mat's choice of the toolbar strip colour from a mockup.

**E2E route for both sessions (D-1612):** execution-time Electron E2E runs on the mini-air host through `tools/e2e_remote.py` (run book `.agent/docs/e2e-remote-host.md`), not on the dev PC, as D-1411 set for the 2026-11-26 grouping. Uncommitted work goes as a snapshot commit that moves no ref.

### Session 107 — `runtime-and-app-menu` (MEU-175, MEU-176, MEU-179) · P2

- **Layer / files:**
  - `packages/api/src/avkit_api/wiring.py` (`bundled_deno`); `packages/infrastructure/src/avkit_infra/youtube/js_runtime.py` and `packages/core/src/avkit_core/services/health.py` only if the runtime source gets a value of its own, with `packages/api/src/avkit_api/schemas/health.py`, `openapi.committed.json` and the UI schema then.
  - `README.md` §Build from source: it names no Deno step today, for the dev app or for the installer.
  - `ui/src/renderer/src/features/settings/SettingsPage.tsx` (`JsRuntimeRow`, and `EspeakRow` if one shared piece serves both) and `UpdatesCard.tsx`.
  - `ui/src/main/`: a new application menu module, `index.ts`, `ipc.ts` and `preload.ts` for the open-the-Updates-card message.
  - Tests: the wiring and runtime lookup suites, the Settings Vitest files, `ui/tests/e2e/settings.test.ts` or a new menu spec, and a script receipt of the dev backend's `GET /health/dependencies` and one no-cookie extraction.
  - Docs: 02 (the two homes), 07 (the home), 06 §Settings if the row's text is quoted there.
- **Covers:** `DEV-APP-NO-JS-RUNTIME` (D-1601), `SETTINGS-JS-RUNTIME-NO-DOWNLOAD-LINK` (D-1602), `APP-MENU-NO-UPDATE-ENTRY` (D-1605).
- **Why (value):** the dev app cannot add a video in cookie mode, which is the path Mat checks by hand. The same Settings row then tells the user where to get Deno. The app menu puts Check for updates where Mat looked for it.
- **Acceptance direction:** the homes' Tests rows. Unit: the unfrozen fallback with the file present and absent, frozen unchanged; the link only when missing; the menu template and its check state. A script receipt that the dev backend finds the repo's Deno. Electron E2E on mini-air: the Settings row through the API seam, and the menu's Check for updates opening the Updates card in its dev-run disabled state. Browser cookie mode with a real profile is Mat's to try; no agent reads a cookie or a profile.
- **Plan-time choices:** whether the repo copy reports as `bundled` or as its own source (MEU-175); whether a failed extraction with no runtime names it, with doing nothing as an option (MEU-175); one shared link piece for both rows (MEU-176); how About shows its text (MEU-179).
- **Gate:** the lookup order, the frozen path and the installed app are unchanged. `packaging/deno-win64/` stays git-ignored, and no Deno binary is committed. The app opens no URL (D-96). The menu keeps Electron's File, Edit, View and Window roles, and no accelerator takes an app shortcut. The capture tray menu is unchanged.
- **Cloud/local:** local build, unit tests and the backend script; E2E on mini-air.
- **Token estimate:** calibrate against `2026-11-12-youtube-client-runtime` (Session 66) for MEU-175 and MEU-176, and the main-process and Settings card part of `2026-11-26-app-auto-update` (Session 106) for MEU-179.
- **Split flag:** no. If the plan sizes MEU-179 over half a context, it becomes its own session after 107.
- **Run parameters:** decisions=hdp · commit_plan=false · exec_after_plan=false · commit_exec=false · push=never · authorization=pending Mat's word for plans (grouping ordered in b1d467ba/764163c3-33a1-4ac9-9813-0ceda40500ef)

### Session 108 — `queue-toolbar-and-theme-fixes` (MEU-177, MEU-178, MEU-180) · P3

- **Layer / files:**
  - `docs/proposals/2026-11-28-queue-toolbar-strip-mockup.html`: the strip colour proposal, written at plan time, a local file.
  - `ui/src/renderer/src/styles.css`: the strip tokens (MEU-178) and the light `--color-error` (MEU-180).
  - `ui/src/renderer/src/components/queue/QueueToolbar.tsx` and `QueueHeaderRow.tsx`; `ui/tests/unit/fixtures/queue-slot-baseline.json`.
  - `ui/src/renderer/src/features/downloader/DownloaderPage.tsx` (the status block's place).
  - `ui/src/renderer/src/components/help/HelpCard.tsx` and `ui/src/renderer/src/lib/theme.ts`.
  - `ui/src/renderer/src/assets/help/*.webp`: retaken by script if the toolbar or the muted text shows in them.
  - Tests: the contrast test that reads `styles.css`, a class-token check, the theme hook tests, the Downloader and queue Vitest files, `ui/tests/e2e/downloader-advanced-gap.test.ts`, `downloader-advanced-affordance.test.ts`, `queue-pause-feedback.test.ts`, `entry-emphasis.test.ts`.
  - Docs: 11, 10 and 06 (the three homes); 10 §Queue pause feedback's delivered note keeps its history.
- **Covers:** `DOWNLOADER-ADD-STATUS-BELOW-ADVANCED` (D-1603), `QUEUE-TOOLBAR-RIGHT-ALIGNED` (D-1604), `BOOT-THEME-LATE-ANSWER-OVERRIDES` (D-1608), `HELPCARD-TEXT-MUTED-NO-TOKEN` (D-1606), `LIGHT-ERROR-TEXT-BELOW-AA` (D-1607).
- **Why (value):** Mat asked for the add progress to sit by the Add button and for the queue controls to start on the left and read as one line. The three theme fixes touch the same token file, the same help card and the same theme E2E, and the boot race has already failed a real E2E run.
- **Acceptance direction:** the homes' Tests rows. The mockup shows each strip candidate in dark and light with measured ratios, the recommendation first. Unit: the status block's place, the toolbar's root class and token, the contrast floors, the class-token check, the theme hook with a late answer. Electron E2E on mini-air at both widths and in both themes: the status above Advanced, Clear finished keeping its x with the longest status, the strip's background from the token, and a theme toggle that holds after a delayed boot answer.
- **Plan-time choices:** the strip colour is Mat's, from the mockup (D-1604); the plan recommends one candidate and keeps "no strip" as an option. The toolbar first in the header or on its own line (MEU-178). The new light error red (MEU-180).
- **Gate:** no test id is removed or renamed. The Transcript toolbar is unchanged. The Advanced panel's eight ids and their order, the emphasis frame and the status slot's hide-when-empty rule hold. No raw colour in a component. The dark theme's error colour is unchanged.
- **Cloud/local:** local; E2E and the help image retake on mini-air if the run book allows the retake there, else on the dev PC by script.
- **Token estimate:** calibrate against `2026-11-26-entry-emphasis-and-advanced` (Session 105) for the mockup, tokens and Downloader layout, and `2026-11-17-queue-pause-feedback` (Session 88) for the toolbar's fixed-x proof.
- **Split flag:** no. MEU-177 and MEU-180 do not wait for the colour choice, so the plan may order their rows first.
- **Run parameters:** decisions=hdp · commit_plan=false · exec_after_plan=false · commit_exec=false · push=never · authorization=pending Mat's word for plans (grouping ordered in b1d467ba/764163c3-33a1-4ac9-9813-0ceda40500ef)

---

## Session Ownership

Tiers are from the framework's B2a rule: sessions in one tier share no owned path. This repository has no `tools/lanes.py`, so the check was done by reading the lists. The closeout files of §2 are owned by no session and are written by one session at a time.

```yaml
sessions:
  runtime-and-app-menu:
    tier: 1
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

`docs/build-plan/06-gui.md` may be changed by both sessions (§Settings for 107, the theme home for 108), so both declare it and the sessions sit in different tiers: 107 in tier 1, 108 in tier 2, which executes after 107 lands. Writing the two plans in parallel stays allowed, because a planner writes only inside its plan folder and, for 108, the mockup (§4). Each plan copies its `owns` list into a `## Lane Ownership` section.

---

## 4. Plan-creation pathway

Two `/create-plan` runs, on Mat's word, after the scoping review of this grouping approves it (D-103):

1. `/create-plan runtime-and-app-menu` → MEU-175, MEU-176 and MEU-179, `docs/execution/plans/2026-11-28-runtime-and-app-menu/`, D-1620 to D-1659.
2. `/create-plan queue-toolbar-and-theme-fixes` → MEU-177, MEU-178 and MEU-180, `docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/`, D-1660 to D-1699, plus the mockup in `docs/proposals/`.

They may be written at the same time by fresh workers, each in its own plan folder and decision-id block. A planner writes only inside its plan folder (and, for Session 108, the mockup). It does not change a register, a build-plan doc or another plan. Each plan then goes to its own independent plan review (Codex, round cap 3). Execution starts only on Mat's word, one session at a time.

---

## 5. Prerequisite gate

- **Can begin now:** the D-103 scoping review of this grouping (D-1609).
- **Can begin after that review approves, on Mat's word (planning):** both sessions.
- **Can begin on Mat's go-ahead (execution):** Session 107, then 108. Session 108's toolbar rows also need Mat's colour choice from the mockup.
- **Blocked on:** nothing inside the repository. The mini-air host must be reachable and unlocked for E2E; the run book's refusals say when it is not.
- Work stays on `main` only, with no branch or worktree. Commits only on Mat's direction; Mat pushes.

---

## 6. Session summary

| Session | Slug | MEUs | Band | Status | Plan folder |
|---------|------|------|------|--------|-------------|
| 107 | `runtime-and-app-menu` | MEU-175, MEU-176, MEU-179 | P2 | proposed | `docs/execution/plans/2026-11-28-runtime-and-app-menu/` |
| 108 | `queue-toolbar-and-theme-fixes` | MEU-177, MEU-178, MEU-180 | P3 | executed (Session 108) | `docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/` |

---

## 7. Token calibration sources

`metrics.md` has no token column, so these are named sessions, not numbers.

- **Session 107:** `2026-11-12-youtube-client-runtime` (Session 66) and `2026-11-26-app-auto-update` (Session 106).
- **Session 108:** `2026-11-26-entry-emphasis-and-advanced` (Session 105) and `2026-11-17-queue-pause-feedback` (Session 88).

---

## 8. Open Decisions

| ID | Question | Resolution | Chosen | Source tag | Reasoning (why this; why the alternatives lost) | Human ref |
|----|----------|------------|--------|------------|--------------------------------------------------|-----------|
| D-1609 | Issue-triage Step 5.5 asks for an external scoping review of any batch with three or more MEUs. Where does it run? | autonomous | As the D-103 scoping review of this grouping (Codex), before the first `/create-plan`, not as a separate review inside triage. | Local Canon | Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations', continuing USER_EXPLICIT 2026-11-28 'run session grouping'. Options: (A) fold it into the D-103 review, as the 2026-11-26 pass did; (B) run two reviews of the same MEUs; (C) skip it. A reviews the MEUs once, against the sessions they land in. B pays twice for one question. C drops a required review. M items: none. Two-way. | — |
| D-1610 | How are the six MEUs of 2026-11-28 scheduled? | autonomous | Two sessions. Session 107 `runtime-and-app-menu`: MEU-175, MEU-176, MEU-179. Session 108 `queue-toolbar-and-theme-fixes`: MEU-177, MEU-178, MEU-180. Plans may be written in parallel; execution runs 107 then 108. | Local Canon | Handed to the agent: USER_EXPLICIT 2026-11-18 'make the decisions always the recommenations', continuing USER_EXPLICIT 2026-11-28 'run session grouping'. Options: (A) two sessions by shared files and the human gate; (B) the triage tool's buckets: one session of the seven UI issues and one of the Deno fallback alone; (C) three sessions, the app menu alone; (D) register the MEUs and schedule nothing. A puts the two MEUs that change the same Settings row together, runs the P2 work first with no human gate, and keeps all mockup-gated and token work in one session. B splits MEU-175 from MEU-176, which share a row, and makes the P2 fix a one-MEU session while the menu waits behind a colour choice. C adds a session's closeout for one small MEU. D leaves the dev app's cookie mode broken. M items: none. Two-way. | — |
| D-1611 | The toolbar's position was a human ruling (D-1098 amendment A1, Session 88). Does MEU-178 need a new ruling to move it? | autonomous | No. Mat's words of 2026-11-28 are the ruling, quoted in the home's Start row and in `QUEUE-TOOLBAR-RIGHT-ALIGNED`. D-1098's purpose (a fixed x for Clear finished, AC-155.15) stays as the Fixed x row. | Human-approved | Handed to the agent: USER_EXPLICIT 2026-11-18. Mat asked for the left position in so many words, on both pages, and named the Transcript toolbar as the model. Options: (A) treat his words as the amendment; (B) ask him to rule on D-1098 again; (C) keep the right end. B asks again what he already said. C ignores a direct request. M items: none. Two-way. | USER_EXPLICIT 2026-11-28 'Controls need to be aligned to the left see image also they need sligh background change so they stand out as line and catch the eye.' and 'the controls alignement to the left applies to Conver and Download pages' |
| D-1612 | Where does execution-time Electron E2E run? | autonomous | On the mini-air host, through `tools/e2e_remote.py`, for both sessions, as D-1411. | Local Canon | Handed to the agent: USER_EXPLICIT 2026-11-18. Mat's instruction of 2026-11-26 (D-1411) set the route, and Electron is not started on the dev PC. Options: (A) keep mini-air; (B) the dev PC. B starts Electron where other sessions' apps run. M items: none. Two-way. | USER_EXPLICIT 2026-11-26 'use fleet member mini air for E2E testing during execution' (D-1411) |
| D-1200 | Send FFmpeg a report on the open `-read_intervals START%` form (Session 93)? | open | | Local Canon | Carried from `2026-11-26-ui-findings-and-auto-update-session-grouping.md`, unchanged: Mat's to make (M-12). | — |
| D-1543 | Trust for an unsigned installer: updates are checked by the release's SHA-512 and by no publisher signature (Session 106). | open | | Local Canon | Carried from `docs/execution/plans/2026-11-26-app-auto-update/`, unchanged: Mat's to make. MEU-179 does not depend on it. | — |
| D-1544 | The outbound statement for the update check (Session 106). | open | | Local Canon | Carried from `docs/execution/plans/2026-11-26-app-auto-update/`, unchanged: Mat's to make. MEU-179 does not depend on it. | — |

Carry-forward: the closeout validator reads every §8 row of this file through `--decision-source`, so a session's reflection does not restate them. Its `### Decisions Log` lists only that session's own reversible autonomous choices (HDP §6).

- Sessions 107 and 108 each carry D-1609 to D-1612.
- The issues' D-1601 to D-1608 are read from `known-issues.yaml`.

---

## 9. Scoping review criteria (D-103)

The independent MEU scoping review checks this proposal against these criteria; a blocking finding cites one of them.

**Status:** round 1 ran on 2026-11-28 (Codex, loop `s107-108-grouping-scoping-2026-11-28`): `changes_required`. F1 (AC-4): both tier-1 sessions may change `docs/build-plan/06-gui.md`, and neither declared it. Both `owns` lists now name it, and Session 108 is tier 2 (§Session Ownership, §2). Round 2 ran on 2026-11-28: `approved`, F1 `fixed`, no new finding (receipts `C:/Temp/av-kit/dispatch/s107-108-grouping-scoping-r1/` and `-r2/`). The approval is of this grouping; plans start on Mat's word.

- **AC-1** Every open, mitigated or dismissed known issue in `known-issues.yaml` maps to exactly one MEU or a named non-MEU disposition (§1 traceability), with no issue in two MEUs. `MEU-180` covering three issues is stated in §1.
- **AC-2** Each MEU is one coherent change with its own TDD cycle: not two unrelated changes, and not so large that one plan cannot carry it.
- **AC-3** Every MEU's dependencies are registered MEUs, no session schedules an MEU before its prerequisites, and the critical path in §2 matches `meu-status.yaml`.
- **AC-4** Sessions follow one-project-per-session and shared-file continuity; split candidates are flagged; nothing P2 waits behind P3/P4 work without a stated reason.
- **AC-5** Every build-plan row in the homes has a source label (`Spec` / `Local Canon` / `Research-backed` / `Human-approved`) that matches the recorded decision and does not widen it.
- **AC-6** No Human-approved rule is reversed or amended without a recorded human ruling. MEU-178 amends D-1098 amendment A1's position under Mat's words of 2026-11-28 (D-1611).
