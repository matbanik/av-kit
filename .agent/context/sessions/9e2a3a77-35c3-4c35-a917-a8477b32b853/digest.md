# Session Digest — 9e2a3a77-35c3-4c35-a917-a8477b32b853

**Date:** 2026-11-29
**Project:** av-kit (README rewrite and new README screenshots, no MEU)

## Decisions Made

| # | Decision | Authority | Source |
|---|----------|-----------|--------|
| 1 | Order the README feature sections by how often the problem shows online: Downloader, Text to speech, Convert, Capture, Channel transcripts, AI assistant. | Human-directed, order agent-decided | User request 2026-11-29; keyword counts on Hacker News, Stack Exchange and GitHub issues. Only "Downloader first" is firm; positions 2 to 5 are close. |
| 2 | One or two problems for each feature, then numbered steps, the output folder and a note about limits. Text follows the ASD-STE100 skill. | Human-directed | User request 2026-11-29 |
| 3 | Screenshots show real queue rows (Blender open movies) made in the running app, replayed in an isolated rc.6 build, in light and dark. Folder fields show a neutral path. | Human-directed ("you can add activity into the app") | User message 2026-11-29 |
| 4 | The Transcript screenshot uses sample channel names. The Credits section says so. | Agent-decided | The live transcript queue held only a private job. |
| 5 | Remove the command palette image and its two files. A one-line Keyboard section replaces it. | Agent-decided | Simpler page |
| 6 | Transcripts section says "channel" only. | Agent-decided | The page hint lists channel link forms and no playlist form. |
| 7 | Correct the transcript rate to the default of one request each 120 seconds. | Agent-decided | `packages/core/src/avkit_core/services/settings.py` |

## Blockers & Open Questions

- The license version of *Spring* and *Sprite Fright* is not confirmed. The Credits give "Creative Commons Attribution (CC BY)" without a version.

## Test & Quality-Gate Outcomes

| Gate | Result | Notes |
|------|--------|-------|
| Codex review | Not run | Documentation and images only |
| STE lint | pass | `ste-lint.py README.md`: 0 violations, 1691 words |
| pytest | pass | `test_release_packaging.py`, `test_dev_deno_fallback.py`, `test_assemble_ffmpeg_source.py`: 103 passed |
| Git commit | Committed | By user direction 2026-11-29 ("commit and push") |

## Files Changed

### New Files
- `.agent/context/sessions/9e2a3a77-35c3-4c35-a917-a8477b32b853/digest.md` — this digest

### Modified Files
- `README.md` — rewritten: problem-first sections in the order of decision 1
- `docs/images/readme/{hero,tts,convert,capture,transcript}-{light,dark}.png` — new screenshots of the rc.6 build

### Removed Files
- `docs/images/readme/palette-light.png`, `docs/images/readme/palette-dark.png`

## Provenance

- Conversation ID: `9e2a3a77-35c3-4c35-a917-a8477b32b853`
- Transcript: `~/.claude/projects/p--av-kit/9e2a3a77-35c3-4c35-a917-a8477b32b853.jsonl`
