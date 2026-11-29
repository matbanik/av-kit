# Session 108 fresh-full gate (task H1-2; implementation-plan.md §Verification Plan, Session gate).
# The shape of docs/execution/plans/2026-11-26-entry-emphasis-and-advanced/session-gate.ps1
# (Session 105's, itself of Session 106's and 2026-11-22-tray-show-and-baseline-fixes), with this
# plan's steps: identity; the static checks (ui-types, ui-lint, task-contract, scope-paths,
# line-endings, home-path, pins-unchanged, red-unchanged, appended-only, strip, error-token,
# gap-diff, ac52-diff, fixture, transcript-unchanged, ids-kept, help-images, canon, register, the
# script selftests, py-format and py-lint on this plan folder's Python); the targeted Vitest (the
# two new unit files, downloader-page.behavior.test.ts, queue-card-slots.test.tsx and the §Test
# pins unit files); the fresh full checks (ui-tests, ui-build, state-render, issues-render,
# e2e-remote: host-parity.py on row 11's receipts, which runs remote-check.py green unchanged and
# applies D-1685's DELL-7020 rule against row 4's run (D-1688), and snapshot-bound:
# snapshot-commit.py --verify on row 11's snapshot); then the identity again.
# Row 0 adapted the paths only; H1-2 finishes it.
# Skipped, with reason: pytest, the mcp-server tests and the OpenAPI check (no file they read
# changes; H1-4 api-skip lists the written paths); the dev PC's test:e2e (grouping D-1612: E2E
# runs on the second host, rows 4, 7 and 11; DELL-7020 for this session, D-1684).
# Runs from the repository root (P:/av-kit, main only per AGENTS.md §Commits). One receipt per
# step under C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes, named qtt-D6-<step>.txt,
# with the exit code beside it in <receipt>.exit.
# Fail-fast: the first non-zero step stops the gate and every later step is printed as not_run.
# The gate also fails when tested_state differs between its start and its end.
# Read-only apart from the receipts, the temp folder and ui/out (ui-build). No step starts
# Electron on this PC, reaches YouTube, reaches the remote host or dispatches a model. Nothing is
# excused: no step excuses a test by name.
$ErrorActionPreference = 'Continue'
$root = (git rev-parse --show-toplevel).Trim()
Set-Location $root
$plan = 'docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes'
$receipts = 'C:/Temp/av-kit/2026-11-28-queue-toolbar-and-theme-fixes'
$env:RECEIPTS_DIR = 'C:/Temp/av-kit'
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:ELECTRON_RUN_AS_NODE = $null
# Undated on purpose: a dated TEMP folder is the ancestor that TOOLING-PLAN-SLUG-ANCESTOR-MATCH reads.
$tmp = 'C:\Temp\av-kit\s108-tmp'
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$env:TMP = $tmp
$env:TEMP = $tmp

Write-Output 'skipped: py-tests mcp-tests openapi reason=no file they read changes (H1-4 api-skip)'
Write-Output 'skipped: electron-devpc reason=D-1612 (E2E runs on the second host, DELL-7020 per D-1684; row 11, bound by e2e-remote and snapshot-bound)'
Write-Output 'baseline ui failures excused: [] (ui-tests excuses nothing)'

$py = @('uv', 'run', '--no-sync', 'python')
$identity = $py + @("$plan/identity.py")
$rowCheck = $py + @("$plan/row-check.py")
$planPy = @(Get-ChildItem -Path $plan -Filter '*.py' | Sort-Object Name | ForEach-Object { "$plan/$($_.Name)" })
$targeted = @('tests/unit/theme-text-and-boot.test.tsx', 'tests/unit/queue-toolbar-strip.test.ts',
    'tests/unit/downloader-page.behavior.test.ts', 'tests/unit/queue-card-slots.test.tsx',
    'tests/unit/layout-primitives.test.ts', 'tests/unit/capture-action-row.test.ts',
    'tests/unit/downloader-page.test.ts', 'tests/unit/light-accent-contrast.test.ts',
    'tests/unit/entry-emphasis.test.ts', 'tests/unit/help-card.test.ts',
    'tests/unit/help-quick-start.test.tsx', 'tests/unit/help-shots-privacy.test.ts',
    'tests/unit/queue-header-row.test.tsx', 'tests/unit/queue-toolbar.test.ts',
    'tests/unit/queue-pause-feedback.test.tsx', 'tests/unit/theme.test.ts',
    'tests/unit/theme-selects.test.tsx', 'tests/unit/transcript-page.test.ts',
    'tests/unit/transcript-page.behavior.test.ts', 'tests/unit/convert-page.test.ts',
    'tests/unit/convert-page.behavior.test.ts', 'tests/unit/layout-canon.test.ts',
    'tests/unit/queue-canon.test.ts', 'tests/unit/gui-actions-audit.test.ts')
$snapSelftest = Join-Path $tmp ("qtt-snapshot-selftest-{0}" -f [DateTime]::UtcNow.Ticks)
$snapshot = "$receipts/qtt-row11-snapshot.json"
$steps = @(
    @{ Id = 'identity-before'; Stage = 'identity'; Argv = $identity },
    @{ Id = 'ui-types'; Stage = 'static'; Cwd = 'ui'; Argv = @('npm', 'run', 'typecheck') },
    @{ Id = 'ui-lint'; Stage = 'static'; Cwd = 'ui'; Argv = @('npm', 'run', 'lint') },
    @{ Id = 'task-contract'; Stage = 'static'; Argv = $py + @('tools/lint_task_contract.py', '--allowed-builder-classes', 'avkit_builder,avkit_coordinator,avkit_verifier', '--task', "$plan/task.md") },
    @{ Id = 'scope-paths'; Stage = 'static'; Argv = $rowCheck + @('scope') },
    @{ Id = 'line-endings'; Stage = 'static'; Argv = $py + @("$plan/eol-check.py") },
    @{ Id = 'home-path'; Stage = 'static'; Argv = $py + @('tools/check_home_path.py') },
    @{ Id = 'pins-unchanged'; Stage = 'static'; Argv = $rowCheck + @('pins-unchanged') },
    @{ Id = 'red-unchanged'; Stage = 'static'; Argv = $rowCheck + @('red-unchanged') },
    @{ Id = 'appended-only'; Stage = 'static'; Argv = $rowCheck + @('appended-only') },
    @{ Id = 'strip'; Stage = 'static'; Argv = $rowCheck + @('strip') },
    @{ Id = 'error-token'; Stage = 'static'; Argv = $rowCheck + @('error-token') },
    @{ Id = 'gap-diff'; Stage = 'static'; Argv = $rowCheck + @('gap-diff') },
    @{ Id = 'ac52-diff'; Stage = 'static'; Argv = $rowCheck + @('ac52-diff') },
    @{ Id = 'fixture'; Stage = 'static'; Argv = $rowCheck + @('fixture') },
    @{ Id = 'transcript-unchanged'; Stage = 'static'; Argv = $rowCheck + @('transcript-unchanged') },
    @{ Id = 'ids-kept'; Stage = 'static'; Argv = $rowCheck + @('ids-kept') },
    @{ Id = 'help-images'; Stage = 'static'; Argv = $rowCheck + @('help-images') },
    @{ Id = 'canon'; Stage = 'static'; Argv = $rowCheck + @('canon') },
    @{ Id = 'register'; Stage = 'static'; Argv = $rowCheck + @('register') },
    @{ Id = 'row-check-selftest'; Stage = 'static'; Argv = $rowCheck + @('--selftest') },
    @{ Id = 'remote-check-selftest'; Stage = 'static'; Argv = $py + @("$plan/remote-check.py", '--selftest') },
    @{ Id = 'host-parity-selftest'; Stage = 'static'; Argv = $py + @("$plan/host-parity.py", '--selftest') },
    @{ Id = 'fixture-edit-selftest'; Stage = 'static'; Argv = $py + @("$plan/fixture-edit.py", '--selftest') },
    @{ Id = 'eol-check-selftest'; Stage = 'static'; Argv = $py + @("$plan/eol-check.py", '--selftest') },
    @{ Id = 'host-wait-selftest'; Stage = 'static'; Argv = $py + @("$plan/host-wait.py", '--selftest') },
    @{ Id = 'identity-selftest'; Stage = 'static'; Argv = $py + @("$plan/identity.py", '--selftest') },
    @{ Id = 'load-run-selftest'; Stage = 'static'; Argv = $py + @("$plan/load-run.py", '--selftest') },
    @{ Id = 'red-check-selftest'; Stage = 'static'; Argv = $py + @("$plan/red-check.py", '--selftest') },
    @{ Id = 'snapshot-selftest'; Stage = 'static'; Argv = $py + @("$plan/snapshot-commit.py", '--selftest', $snapSelftest) },
    @{ Id = 'py-format'; Stage = 'static'; Argv = @('uv', 'run', '--no-sync', 'ruff', 'format', '--check') + $planPy },
    @{ Id = 'py-lint'; Stage = 'static'; Argv = @('uv', 'run', '--no-sync', 'ruff', 'check') + $planPy },
    @{ Id = 'targeted'; Stage = 'targeted'; Cwd = 'ui'; Argv = @('npm', 'run', 'test', '--') + $targeted },
    @{ Id = 'ui-tests'; Stage = 'full'; Cwd = 'ui'; Argv = @('npm', 'run', 'test') },
    @{ Id = 'ui-build'; Stage = 'full'; Cwd = 'ui'; Argv = @('npm', 'run', 'build') },
    @{ Id = 'state-render'; Stage = 'full'; Argv = $py + @('tools/meu_status.py', 'render', '--check') },
    @{ Id = 'issues-render'; Stage = 'full'; Argv = $py + @('tools/issue_triage.py', 'render', '--check') },
    @{ Id = 'e2e-remote'; Stage = 'full'; Argv = $py + @("$plan/host-parity.py", '--run-receipt', "$receipts/qtt-row11-run.txt", '--snapshot', $snapshot, '--baseline-receipt', "$receipts/qtt-row4-run.txt") },
    @{ Id = 'snapshot-bound'; Stage = 'full'; Argv = $py + @("$plan/snapshot-commit.py", '--verify', $snapshot) },
    @{ Id = 'identity-after'; Stage = 'identity'; Argv = $identity }
)

function Get-TestedState([string]$Receipt) {
    $line = Select-String -Path $Receipt -Pattern '^tested_state ' | Select-Object -Last 1
    if ($null -eq $line) { return $null }
    return $line.Line.Substring('tested_state '.Length).Trim()
}

for ($i = 0; $i -lt $steps.Count; $i++) {
    $step = $steps[$i]
    $receipt = "$receipts/qtt-D6-$($step.Id).txt"
    $argv = $step.Argv
    if ($step.ContainsKey('Cwd')) { Set-Location (Join-Path $root $step.Cwd) }
    & rtk proxy @argv *> $receipt
    $code = $LASTEXITCODE
    Set-Location $root
    Set-Content -Path "$receipt.exit" -Value $code -Encoding ascii
    Write-Output ("{0} stage={1} exit={2} receipt={3}" -f $step.Id, $step.Stage, $code, $receipt)
    Get-Content $receipt | Select-Object -Last 6
    if ($code -eq 0 -and $step.Id -eq 'identity-after') {
        $before = Get-TestedState "$receipts/qtt-D6-identity-before.txt"
        $after = Get-TestedState $receipt
        Write-Output "tested_state before=$before after=$after"
        if ([string]::IsNullOrEmpty($before) -or $before -ne $after) {
            Write-Output 'identity-after: tested_state changed while the gate ran; the gate is not fresh'
            $code = 1
        }
    }
    if ($code -ne 0) {
        for ($j = $i + 1; $j -lt $steps.Count; $j++) {
            Write-Output ("{0} stage={1} not_run reason=fail-fast after {2}" -f $steps[$j].Id, $steps[$j].Stage, $step.Id)
        }
        exit $code
    }
}
Write-Output 'session-gate: all steps exit 0'
exit 0
