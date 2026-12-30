# Build the pinned upstream release on Windows without Unix socket sharing.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$source = Join-Path $root '.cache/auth'
if (-not (Test-Path $source)) {
    git clone --depth 1 --branch v2.201.0 https://github.com/supabase/auth.git $source
}
if ((git -C $source rev-parse HEAD) -ne '7912aac23d4258996092ea038c7c7a273df413e9') {
    throw "Unexpected Auth revision"
}
$env:GOPATH = Join-Path $root '.cache/gopath'
$env:GOCACHE = Join-Path $root '.cache/go-cache'
$env:CGO_ENABLED = '0'
$env:Path = (Join-Path $root '.cache/go/bin') + ";" + $env:Path
Push-Location $source
try {
    # Use a build overlay to leave original source intact.
    $path = (Resolve-Path cmd/serve_cmd.go).Path
    $code = Get-Content -Raw $path
    $start = $code.IndexOf('lc := net.ListenConfig{')
    $end = $code.IndexOf('listener, err := lc.Listen')
    if ($start -lt 0 -or $end -le $start) { throw "Unknown socket setup" }
    $code = $code.Substring(0,$start) + "lc := net.ListenConfig{}`n`t" + $code.Substring($end)
    $code.Replace('"syscall"', '').Replace('"golang.org/x/sys/unix"', '') | Set-Content ../serve_windows.go -Encoding utf8
    @{Replace=@{$path=(Resolve-Path ../serve_windows.go).Path}} | ConvertTo-Json | Set-Content ../overlay.json -Encoding utf8
    go build -p 4 -overlay ../overlay.json -buildvcs=false -ldflags "-X github.com/supabase/auth/internal/utilities.Version=v2.201.0" -o ../supabase-auth.exe .
    if ($LASTEXITCODE -ne 0) { throw "Auth build failed" }
} finally { Pop-Location }
