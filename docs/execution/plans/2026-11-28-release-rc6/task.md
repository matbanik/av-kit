---
project: "2026-11-28-release-rc6"
source: "docs/execution/plans/2026-11-22-release-rc5/task.md (the rc.5 release steps)"
status: "in_progress"
---

# Task — release 0.1.0-rc.6

> **Authorization:** Mat, 2026-11-28, "commit the triage, all recommendations accepted, also
> include version bump and executable creation and upload to github", then "skip the vm check".
> This accepts every recommendation of the HDP briefs of 2026-11-28 and covers the version bump
> commit, pushing `main`, the signed tag and its push, and the GitHub release with the update feed
> files. The release is published as the latest full release, not a prerelease, with a short TLDR
> body that links to the full notes in this repository. No VM install check (rc.5's row 4); a
> probe of the public feed after publishing takes its place (row 7).
> **Rulings recorded:**
> - D-1543 A: ship the updater; an update is trusted by its SHA-512 over HTTPS, with no publisher
>   signature, and the notes say so (`2026-11-26-app-auto-update/implementation-plan.md` `open_decisions`).
> - D-1544 A: the notes, the README and 07 §Goal name the GitHub request; weekly by default, Never
>   turns it off (same block).
> - D-1709 A: release `v0.1.0-rc.6`, the first release with the update feed; the README and 07
>   text that called the updater unreleased or its rulings open now names rc.6.
> - D-1708 A (not part of this release): the remote E2E host returns to the mini-air with a portable
>   Node 26.13.0 under `C:\avkit-e2e\tools`, named by `node_exe` in the local host config, after a
>   host check exits 0.
> - D-1200 A (not part of this release): the agent drafts the FFmpeg `-read_intervals` report for Mat
>   to send, after checking for an existing upstream report; the agent sends nothing.
> **Receipts:** `C:/Temp/av-kit/rc6/`.
> **Build script:** `build-rc6.ps1` in this folder, a copy of `build-rc5.ps1` with the rc.6
> installer name, record path and header. It sits outside build_inputs, so its SHA-256 is recorded
> here: `40bc2c010ede331eb0ad3154f3d896c28043dbec94d594a395652efe65afc739` (`build-script-sha.txt`).

| # | Task | Validation | Status |
|---|---|---|---|
| 1 | Bump every version surface to 0.1.0-rc.6 on `main` (npm `0.1.0-rc.6`, Python `0.1.0rc6`); record D-1543 and D-1544; the README and 07 name rc.6 as the first release with updates; commit and push | `bump.txt`: 15 files, 21 replacements; `bump-checks.txt`: `uv lock --check` ok, OpenAPI `--check` exit 0; `bump-tests.txt` version tests pass | `[ ]` |
| 2 | Clone detached at the bump commit in `C:/Temp/av-kit/rc6-src`; offline setup | `setup.txt`: lock, sync, both `npm ci` exit 0; OpenAPI `--check` exit 0 | `[ ]` |
| 3 | Build with `build-rc6.ps1` in the clone; smoke, version info, asar, Deno; build identity against the bump commit | `build.txt` exit 0 and the resources check line; `build-record.json`; `smoke-unpacked.txt` PASS at `0.1.0rc6`; `identity-<bump>.txt` matches; `versioninfo.txt`; `asar-check.txt`; `clone-version-tests.txt`; `deno-version.txt` | `[ ]` |
| 4 | Update feed: `tools/check_update_feed.py` on the clone's `ui/dist` | `feed.txt` ends `check-update-feed: feed-ok exit=0` | `[ ]` |
| 5 | Suites on the bump commit (`PYTHONUTF8=1` for pytest) | `rel-py.txt`, `rel-ui.txt`, `rel-mcp.txt` | `[ ]` |
| 6 | Release notes `docs/releases/v0.1.0-rc.6.md` (with the publish checklist §6 statements) and build record `v0.1.0-rc.6-build-record.json`; docs commit; build identity on the docs commit; signed tag `v0.1.0-rc.6`; push; `gh release create --latest` (not a prerelease) with the TLDR body, the installer, `latest.yml`, the `.blockmap`, `THIRD_PARTY_LICENSES.txt` and the rc.1 FFmpeg source archive | the docs commit holds this log with this row open; `identity-head.txt`, `tag-verify.txt`, `gh-release-view.txt` in `C:/Temp/av-kit/rc6/` | `[ ]` |
| 7 | Public feed probe in place of the VM check: GitHub's latest release is `v0.1.0-rc.6`, and the published `latest.yml` (by tag and by `/releases/latest/download/`) carries the built version, SHA-512 and size | `feed-probe.txt` in `C:/Temp/av-kit/rc6/` | `[ ]` |
