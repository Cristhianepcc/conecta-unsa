param(
    [Parameter(Position = 0)]
    [string]$Command = 'dev',
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Arguments
)

$ErrorActionPreference = 'Stop'
$git = Get-Command git.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $git) { throw 'Instala Git for Windows para usar el Bash que incluye Git.' }

$gitDir = Split-Path -Parent $git.Source
$bash = Join-Path (Split-Path -Parent $gitDir) 'bin/bash.exe'
if (-not (Test-Path -LiteralPath $bash)) {
    $bash = Join-Path $gitDir 'bash.exe'
}
if (-not (Test-Path -LiteralPath $bash)) { throw 'No se encontro el Bash de Git for Windows.' }

Push-Location -LiteralPath $PSScriptRoot
try {
    & $bash scripts/dev.sh $Command @Arguments
    $result = $LASTEXITCODE
}
finally {
    Pop-Location
}
exit $result
