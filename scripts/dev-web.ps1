$ErrorActionPreference = 'Stop'
Set-Location (Join-Path (Split-Path -Parent $PSScriptRoot) 'apps/web')
npm.cmd run dev
exit $LASTEXITCODE
