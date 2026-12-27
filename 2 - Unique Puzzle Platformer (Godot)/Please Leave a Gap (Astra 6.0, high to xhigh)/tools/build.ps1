param([string]$Godot = 'godot.exe')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$enginePath = (Get-Command $Godot -ErrorAction Stop).Source
$outputDirectory = Join-Path $projectRoot 'build'
New-Item -ItemType Directory -Force -Path $outputDirectory | Out-Null
$previousAppData = $env:APPDATA
try {
    $env:APPDATA = Join-Path $projectRoot '.runtime/build'
    New-Item -ItemType Directory -Force -Path $env:APPDATA | Out-Null
    & $enginePath --headless --path $projectRoot --editor --import --quit | Out-Host
    if ($LASTEXITCODE -ne 0) { throw 'Godot import failed.' }
    & $enginePath --headless --path $projectRoot --export-pack 'Windows Desktop' (Join-Path $outputDirectory 'PleaseLeaveAGap.pck') | Out-Host
    if ($LASTEXITCODE -ne 0) { throw 'Godot package export failed.' }
    $runtimePath = Join-Path $outputDirectory 'PleaseLeaveAGap.exe'
    if (!(Test-Path -LiteralPath $runtimePath) -or (Get-FileHash -LiteralPath $runtimePath).Hash -ne (Get-FileHash -LiteralPath $enginePath).Hash) {
        Copy-Item -LiteralPath $enginePath -Destination $runtimePath -Force
    }
    Copy-Item -LiteralPath (Join-Path $projectRoot 'README.md') -Destination (Join-Path $outputDirectory 'README.md') -Force
    Copy-Item -LiteralPath (Join-Path $projectRoot 'docs/TEST_REPORT.md') -Destination (Join-Path $outputDirectory 'TEST_REPORT.md') -Force
    Copy-Item -LiteralPath (Join-Path $projectRoot 'docs/DESIGN.md') -Destination (Join-Path $outputDirectory 'DESIGN.md') -Force
    & $enginePath --headless --path $projectRoot --script res://tools/licenses.gd | Out-Host
    if ($LASTEXITCODE -ne 0) { throw 'License extraction failed.' }
    Write-Output ('Ready: ' + (Join-Path $outputDirectory 'PleaseLeaveAGap.exe'))
} finally {
    $env:APPDATA = $previousAppData
}
