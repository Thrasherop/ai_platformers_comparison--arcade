param([string]$Godot = 'godot.exe')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$enginePath = (Get-Command $Godot -ErrorAction Stop).Source
$previousAppData = $env:APPDATA
try {
    $env:APPDATA = Join-Path $projectRoot '.runtime/qa'
    New-Item -ItemType Directory -Force -Path $env:APPDATA | Out-Null
    & $enginePath --headless --path $projectRoot --editor --import --quit | Out-Host
    if ($LASTEXITCODE -ne 0) { throw 'Godot import failed.' }
    & $enginePath --headless --path $projectRoot --fixed-fps 120 --log-file (Join-Path $projectRoot 'qa.log') -- --qa | Out-Host
    $resultPath = Join-Path $projectRoot 'tests/qa_results.json'
    if ($LASTEXITCODE -ne 0) { throw ('Physics QA failed. Read ' + $resultPath) }
    $result = Get-Content -LiteralPath $resultPath -Raw | ConvertFrom-Json
    if ($result.failures.Count -gt 0) { throw 'QA reported failed assertions.' }
    & $enginePath --headless --path $projectRoot --script res://tests/input_qa.gd | Out-Host
    if ($LASTEXITCODE -ne 0) { throw 'Keyboard input regression checks failed.' }
    Write-Output ('Passed: ' + $result.passed_assertions + ' assertions and ' + $result.traversals + ' physical traversals.')
} finally {
    $env:APPDATA = $previousAppData
}
