param(
    [Parameter(Mandatory = $true)][string] $PostgresBin,
    [Parameter(Mandatory = $true)][string] $SupabaseCli
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$postgres = (Resolve-Path -LiteralPath $PostgresBin).Path
$cli = (Resolve-Path -LiteralPath $SupabaseCli).Path
$python = Join-Path $root '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw 'Install the API environment first. See README.md.'
}

$listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, 0)
try {
    $listener.Start()
    $port = $listener.LocalEndpoint.Port
} finally {
    $listener.Stop()
}

$runDirectory = New-Item -ItemType Directory -Force (Join-Path $root ('.cache/pg-test-' + [Guid]::NewGuid()))
$data = Join-Path $runDirectory.FullName 'data'
$passwordFile = Join-Path $runDirectory.FullName 'bootstrap-password'
$adminPassword = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(24))
$apiPassword = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(24))
$adminTarget = "postgresql://postgres@127.0.0.1:$port/postgres?sslmode=disable"
$trackedEnv = @('PGPASSWORD', 'RASAISCHOLAR_TEST_AUTH_FIXTURE', 'RASAISCHOLAR_DISPOSABLE_TEST_DATABASE_URL', 'RASAISCHOLAR_DATABASE_URL', 'RS_TEST_RUNTIME_PASSWORD', 'SUPABASE_TELEMETRY_DISABLED')
$oldEnvironment = @{}
foreach ($name in $trackedEnv) {
    $oldEnvironment[$name] = [Environment]::GetEnvironmentVariable($name, 'Process')
}

Push-Location $root
try {
    Set-Content -LiteralPath $passwordFile -Value $adminPassword -Encoding ascii
    & (Join-Path $postgres 'initdb.exe') -D $data -U postgres --auth=scram-sha-256 --pwfile=$passwordFile --no-locale --encoding=UTF8
    if ($LASTEXITCODE -ne 0) { throw 'Could not initialize disposable PostgreSQL.' }
    Remove-Item -LiteralPath $passwordFile

    & (Join-Path $postgres 'pg_ctl.exe') -D $data -l (Join-Path $runDirectory.FullName 'postgres.log') -o "-h 127.0.0.1 -p $port" -w start
    if ($LASTEXITCODE -ne 0) { throw 'Could not start disposable PostgreSQL.' }

    $env:PGPASSWORD = $adminPassword
    $env:SUPABASE_TELEMETRY_DISABLED = '1'
    $env:RASAISCHOLAR_TEST_AUTH_FIXTURE = Join-Path $root 'tests/fixtures/postgres/auth_contract.sql'
    $env:RASAISCHOLAR_DISPOSABLE_TEST_DATABASE_URL = $adminTarget
    $env:RASAISCHOLAR_DATABASE_URL = "postgresql://rs_api:${apiPassword}@127.0.0.1:$port/postgres?sslmode=disable"
    $env:RS_TEST_RUNTIME_PASSWORD = $apiPassword

    @'
import os
from pathlib import Path
import psycopg

with psycopg.connect(os.environ["RASAISCHOLAR_DISPOSABLE_TEST_DATABASE_URL"]) as conn:
    print(conn.info.server_version)
    conn.execute(Path(os.environ["RASAISCHOLAR_TEST_AUTH_FIXTURE"]).read_text(encoding="utf-8"))
'@ | & $python -
    if ($LASTEXITCODE -ne 0) { throw 'Could not set up the Auth contract fixture.' }

    & $cli migration up "--remote=$adminTarget" --yes
    if ($LASTEXITCODE -ne 0) { throw 'Clean migration failed.' }
    & $cli migration up "--remote=$adminTarget" --yes
    if ($LASTEXITCODE -ne 0) { throw 'Repeated migration failed.' }
    & $cli migration list "--remote=$adminTarget"
    if ($LASTEXITCODE -ne 0) { throw 'Could not verify the migration ledger.' }

    @'
import os
import psycopg
from psycopg import sql

with psycopg.connect(os.environ["RASAISCHOLAR_DISPOSABLE_TEST_DATABASE_URL"]) as conn:
    conn.execute(sql.SQL("ALTER ROLE rs_api LOGIN PASSWORD {}").format(sql.Literal(os.environ["RS_TEST_RUNTIME_PASSWORD"])))
'@ | & $python -
    if ($LASTEXITCODE -ne 0) { throw 'Could not configure the disposable runtime role.' }

    Set-Location (Join-Path $root 'apps/api')
    & $python -m pytest -q
    if ($LASTEXITCODE -ne 0) { throw 'Database-backed API tests failed.' }
} finally {
    if (Test-Path -LiteralPath $passwordFile) { Remove-Item -LiteralPath $passwordFile }
    if (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')) {
        & (Join-Path $postgres 'pg_ctl.exe') -D $data -m fast -w stop
    }
    foreach ($name in $trackedEnv) {
        [Environment]::SetEnvironmentVariable($name, $oldEnvironment[$name], 'Process')
    }
    Pop-Location
}
