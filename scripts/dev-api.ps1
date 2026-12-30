$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw 'Create the workspace Python virtual environment first. See README.md.'
}
Set-Location (Join-Path $root 'apps/api')
& $python -m uvicorn rasaischolar.main:app --host 127.0.0.1 --port 8000
exit $LASTEXITCODE
