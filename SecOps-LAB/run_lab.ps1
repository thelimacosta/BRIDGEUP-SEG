param(
    [ValidateSet('summary', 'analyze', 'simulate', 'pipeline')]
    [string]$Action = 'summary',
    [string]$Source = 'sim',
    [string]$Category = 'anomaly',
    [string]$Severity = 'MEDIUM',
    [string]$Title = 'Evento simulado SecOps-LAB',
    [string]$Details = 'Execucao de laboratorio adaptada ao BRIDGEUP-SEG',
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
    'simulate' {
        $pipeArgs = @(
            '-Source', $Source,
            '-Category', $Category,
            '-Severity', $Severity,
            '-Title', $Title,
            '-Details', $Details
        )
        if ($IncludeCategory) { $pipeArgs += '-IncludeCategory' }
        & (Join-Path $repoRoot 'bridge-up\run_pipeline.ps1') @pipeArgs
    }
    'pipeline' {
        $pipeArgs = @('-Source', $Source)
        if ($InputJson) { $pipeArgs += @('-InputJson', $InputJson) }
        if ($IncludeCategory) { $pipeArgs += '-IncludeCategory' }
        & (Join-Path $repoRoot 'bridge-up\run_pipeline.ps1') @pipeArgs
    }
}
