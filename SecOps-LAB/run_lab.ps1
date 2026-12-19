param(
    [ValidateSet('summary', 'analyze', 'pipeline')]
    [string]$Action = 'summary',
    [string]$Source = 'semgrep',
    [string]$InputJson = '',
    [switch]$IncludeCategory
)

$repoRoot = Split-Path -Parent $PSScriptRoot
$py = Join-Path $repoRoot 'THREAT-LEDGER\.venv\Scripts\python.exe'

switch ($Action) {
    'summary' {
        & $py (Join-Path $repoRoot 'THREAT-LEDGER\query_events.py') --summary
    }
    'analyze' {
        $argsList = @((Join-Path $repoRoot 'THREAT-LEDGER\analyze_events.py'))
        if ($IncludeCategory) { $argsList += '--by-category' }
        & $py @argsList
    }
    'pipeline' {
        $pipeArgs = @('-Source', $Source)
        if ($InputJson) { $pipeArgs += @('-InputJson', $InputJson) }
        if ($IncludeCategory) { $pipeArgs += '-IncludeCategory' }
        & (Join-Path $repoRoot 'bridge-up\run_pipeline.ps1') @pipeArgs
    }
}
