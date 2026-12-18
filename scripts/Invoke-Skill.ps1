<#
.SYNOPSIS
PowerShell runner for standalone skill repository tst-flaky-test-quarantine-repair.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/tst-flaky-test-quarantine-repair'
)

$ErrorActionPreference = 'Stop'
$SkillId = '116'
$SkillSlug = 'tst-flaky-test-quarantine-repair'
$RepoUrl = 'https://github.com/vbc-official/tst-flaky-test-quarantine-repair.git'

$RequiredInputs = @(
    @{ Field = 'Failing Test ID'; Detail = 'Exact file, test name, and CI job logs or trace artifacts.' },
    @{ Field = 'Failure Frequency'; Detail = 'Pass/fail rate and whether it correlates with parallel workers or specific runners.' },
    @{ Field = 'CI Artifacts'; Detail = 'Playwright traces, screenshots, stdout/stderr, and seed values from failed runs.' },
    @{ Field = 'Issue Tracker'; Detail = 'Ticket link or owner assigned if temporary quarantine is needed.' }
)
$Checklist = @(
    'Root-cause classification of the flake (timing, state leak, clock, port, or external).',
    'Tracked ticket if temporarily quarantined.',
    'Permanent fix removing arbitrary sleeps and shared state.',
    'Verified 20+ consecutive passing runs under parallel execution.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Triaging, Quarantining, and Permanently Fixing Flaky CI Tests'
            Category = 'Testing, Debugging & Quality'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
