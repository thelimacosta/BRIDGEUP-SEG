[CmdletBinding()]
param(
    [string]$InputJson = "",
    [string]$Source = "semgrep",
    [string]$Category = "",
    [string]$Severity = "MEDIUM",
    [string]$Title = "",
    [string]$Details = "",
    [switch]$IncludeCategory
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$BridgeDir = $PSScriptRoot
$BaseDir = Split-Path -Parent $BridgeDir
$PythonExe = Join-Path $BaseDir "THREAT-LEDGER\.venv\Scripts\python.exe"
$AnalyzeScript = Join-Path $BaseDir "THREAT-LEDGER\analyze_events.py"
$DbPath = Join-Path $BaseDir "THREAT-LEDGER\data\cyber.db"
$ReportsDir = Join-Path $BaseDir "reports"

if (-not (Test-Path -LiteralPath $PythonExe)) {
    throw "Interpretador Python nao encontrado em: $PythonExe"
}

Push-Location $BaseDir
try {
    if (-not [string]::IsNullOrWhiteSpace($InputJson)) {
        $ingestArgs = @(
            "bridge-up\ingest_event.py",
            "--source", $Source,
            "--input-json", $InputJson
        )
        if (-not [string]::IsNullOrWhiteSpace($Category)) {
            $ingestArgs += @("--category", $Category)
        }
        & $PythonExe @ingestArgs
        if ($LASTEXITCODE -ne 0) { throw "Falha na etapa de ingestao JSON." }
    }
    elseif (-not [string]::IsNullOrWhiteSpace($Title)) {
        $ingestArgs = @(
            "bridge-up\ingest_event.py",
            "--source", $Source,
            "--severity", $Severity,
            "--title", $Title
        )
        if (-not [string]::IsNullOrWhiteSpace($Category)) {
            $ingestArgs += @("--category", $Category)
        }
        if (-not [string]::IsNullOrWhiteSpace($Details)) {
            $ingestArgs += @("--details", $Details)
        }
        & $PythonExe @ingestArgs
        if ($LASTEXITCODE -ne 0) { throw "Falha na etapa de ingestao manual." }
    }
    else {
        Write-Host "Nenhum evento ou JSON informado; prosseguindo direto para sincronizacao e analise."
    }

    & $PythonExe "bridge-up\sync_to_db.py"
    if ($LASTEXITCODE -ne 0) { throw "Falha na etapa sync_to_db.py." }

    $analyzeArgs = @(
        $AnalyzeScript,
        "--db", $DbPath,
        "--reports-dir", $ReportsDir
    )
    if ($IncludeCategory) {
        $analyzeArgs += "--by-category"
    }

    & $PythonExe @analyzeArgs
    if ($LASTEXITCODE -ne 0) { throw "Falha na etapa analyze_events.py." }

    Write-Host "Pipeline BRIDGEUP-SEG concluido com sucesso."
}
finally {
    Pop-Location
}