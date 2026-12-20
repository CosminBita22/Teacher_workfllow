# One-time setup for the Teacher Workflow on Windows.
#
# Run from the repository root:
#   powershell -ExecutionPolicy Bypass -File setup.ps1
#
# Installs the Python dependency, creates Materiale/, and writes config.local.json.

$ErrorActionPreference = "Stop"
try { chcp 65001 > $null } catch {}
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

Write-Host "=== Teacher Workflow - setup Windows ===" -ForegroundColor Cyan
Write-Host "Dosar proiect: $root"

function Find-Python {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd) { return @{ Exe = $cmd.Source; Args = @() } }
    $cmd = Get-Command py -ErrorAction SilentlyContinue
    if ($cmd) { return @{ Exe = $cmd.Source; Args = @("-3") } }
    return $null
}

$py = Find-Python
if (-not $py) {
    Write-Host "Python 3.11+ nu este instalat." -ForegroundColor Red
    Write-Host "Instalati Python de la https://www.python.org/downloads/windows/ si bifati 'Add python.exe to PATH'."
    exit 1
}

$exe = $py.Exe
$pyArgs = $py.Args

Write-Host "`n[1/5] Verific Python..."
& $exe @pyArgs --version

Write-Host "`n[2/5] Instalez pachetul Markdown..."
& $exe @pyArgs -m pip install --user -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "Instalarea pachetului Markdown a esuat." -ForegroundColor Red
    Write-Host "Incercati manual: $exe -m pip install --user Markdown"
    exit 1
}

Write-Host "`n[3/5] Creez structura dosarului Materiale..."
& $exe @pyArgs scripts/init_structure.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Crearea structurii a esuat." -ForegroundColor Red
    exit 1
}

Write-Host "`n[4/5] Configurare profesor..."
$configPath = Join-Path $root "config.local.json"
if (-not (Test-Path $configPath)) {
    $profesor = Read-Host "Numele si prenumele profesorului"
    $scoala = Read-Host "Numele scolii"
    $localitate = Read-Host "Localitatea"
    $config = [ordered]@{
        profesor   = $profesor
        scoala     = $scoala
        localitate = $localitate
        an_scolar  = ""
        limba      = "ro"
    }
    $json = $config | ConvertTo-Json
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($configPath, $json, $utf8NoBom)
    Write-Host "Am salvat config.local.json."
} else {
    Write-Host "config.local.json exista deja; nu il modific."
}

$edgePaths = @()
if ($env:ProgramFiles) {
    $edgePaths += Join-Path $env:ProgramFiles "Microsoft\Edge\Application\msedge.exe"
}
if (${env:ProgramFiles(x86)}) {
    $edgePaths += Join-Path ${env:ProgramFiles(x86)} "Microsoft\Edge\Application\msedge.exe"
}
$edge = $edgePaths | Where-Object { Test-Path $_ } | Select-Object -First 1

if ($edge) {
    Write-Host "Microsoft Edge gasit: $edge"
} else {
    Write-Host "Atentie: Microsoft Edge nu a fost gasit. Generarea PDF va folosi Chrome sau va necesita Edge." -ForegroundColor Yellow
}

Write-Host "`n[5/5] Verific instalarea..."
& $exe @pyArgs scripts/doctor.py

Write-Host "`nSetup complet." -ForegroundColor Green
Write-Host "Deschideti acest dosar in OpenCode Desktop si folositi agentul 'profesor'."
