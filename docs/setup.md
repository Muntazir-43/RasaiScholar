# Run the controlled demo on Windows

**Supported route** · Windows x64, a short local path, PowerShell 7, Git, Chrome and a disposable Supabase Auth + PostgreSQL stack. Use a trusted machine and fictional accounts. Downloads require internet. Once prerequisites and dependencies are installed, the fixture journey needs no Cloud service, hosted database, Google account, model key or n8n instance. No Docker required.

## 1. Prerequisites

| Component | Verification baseline | Acquisition |
|---|---|---|
| Python | 3.12.7, x64 | [Python for Windows](https://www.python.org/downloads/windows/) with launcher and venv |
| Node and npm | 24.15.0 and 11.14.1 | [Node.js](https://nodejs.org/en/download), use major 24 |
| PostgreSQL | 18.7 x64 | [Windows distribution](https://www.postgresql.org/download/windows/). Keep the complete distribution, including bin, share and libraries. A running service is unnecessary |
| Supabase CLI | 3.8.0 | [Release assets](https://github.com/supabase/cli/releases/tag/v3.8.0). Use the Windows x64 executable with `migration up --remote` and `db advisors` support |
| Supabase Auth | v2.201.0, pinned upstream commit | Build below with [Go 1.27.5](https://go.dev/dl/) on PATH. The launcher can also accept an existing build of the same revision |
| Browser | Installed Google Chrome | Playwright uses the Chrome channel. The web dependencies include Playwright and axe |

Keep ports 3000 (interactive Next), 3180 (browser tests), 8000 (FastAPI), 9999 (Auth) and 54326 (Postgres) free. Use the loopback IP consistently. Use a path such as `D:\RS` to avoid Windows path length issues. Allow script execution according to your workstation policy. No hosted Supabase login, link, database password or production admin key is needed.

## 2. Clean install

Run in PowerShell. Use `python` pointing to Python 3.12 if the `py` launcher is unavailable. Keep the same shell at the repository root. Check each exit status before continuing.

```powershell
git clone https://github.com/Muntazir-43/RasaiScholar.git
Set-Location RasaiScholar
git status --short
git rev-parse HEAD
node --version
npm.cmd --version
go version
py -3.12 -m venv .venv
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python -m pip install --require-hashes -r apps/api/requirements-dev.lock
& $python -m pip check
$env:NEXT_TELEMETRY_DISABLED = '1'
npm.cmd --prefix apps/web ci --prefer-offline --no-audit --no-fund
```

The Python lock targets this environment. Keep `requirements-dev.lock` and `package-lock.json` intact. Do not install requirements into system Python or run automatic dependency fixes for the demo. ESLint 9 currently produces a support warning. See [release evidence](phases/phase-8.md) for the tested revision.

## 3. Prepare local services

Set the first two paths to your installation. For PostgreSQL point to **bin**, for Supabase point to **the executable**. Do not start an existing cluster or run these commands against an existing project.

```powershell
$pg = 'C:\Program Files\PostgreSQL\18\bin'
$cli = 'C:\Tools\supabase.exe'
& "$pg\postgres.exe" --version
& $cli --version
& ./scripts/build-auth.ps1
$auth = (Resolve-Path .cache/supabase-auth.exe).Path
$localArgs = @('--cli', $cli, '--postgres', $pg, '--auth', $auth)
```

[Auth build](../scripts/build-auth.ps1) checks out [7912aac](https://github.com/supabase/auth/commit/7912aac23d4258996092ea038c7c7a273df413e9) under ignored `.cache/auth`. A Go build overlay replaces Unix socket setup for Windows TCP. First-time module downloads and compilation can take several minutes. A revision mismatch is a stop condition. If a trusted copy of this exact executable already exists, skip the build and set `$auth` to its full path.

## 4. Start and demonstrate

```powershell
& $python scripts/phase2_stack.py dev @localArgs
```

Wait for Auth, the migration list, API and Next readiness. In another terminal check the probes.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/ready
```

Open [Get started](http://127.0.0.1:3000/get-started). Create a fictional adult applicant with a disposable password of at least ten characters, complete consent and follow the [walkthrough](demo/README.md). Use [the sample PDF](demo/sample-cv.pdf) or enter a degree and Python skill manually. Research remains blocked until confirmation. Select fixture mode and expect seven fictional matches for the scripted objective. Draft selection is disabled for fixtures.

Stop with Ctrl+C and let the launcher finish. Each run creates a new loopback cluster, random database credentials and temporary signing material. Normal shutdown discards accounts, profile revisions, jobs and reviews. A restart inside a running cluster is different from starting a new disposable stack. Never copy actual applicant data into this demo.

## 5. Reproduce verification

Stop the interactive stack first. Run the following in the same shell with the variables above. A production frontend build must precede browser tests.

```powershell
& $python -m pip check
& $python scripts/profile_types.py --check
node --test workflows/n8n/exports.test.cjs workflows/n8n/verification.test.cjs workflows/n8n/coordination.test.cjs
npm.cmd --prefix apps/web run lint
npm.cmd --prefix apps/web run typecheck
npm.cmd --prefix apps/web test
npm.cmd --prefix apps/web run build
& $python scripts/phase2_stack.py test @localArgs --advisors
```

The [harness](../scripts/phase2_stack.py) creates Auth first, runs all six migrations on its scratch database, repeats application and lists the ledger. Read the advisor output explicitly because its exit is advisory. Then it invokes `python -m pytest -q` under `apps/api` with the isolated database, runs a real worker and starts Playwright with a production Next server on port 3180. Standalone pytest without the harness skips integration cases. Modes `pytest` and `browser` isolate each suite. Native browser captures live in ignored `.cache/phase3-qa`. Never publish raw authentication screenshots, storage state or traces.

## Configuration and failure recovery

| Symptom | Action |
|---|---|
| Port occupied or startup interrupted | Inspect the owning process using `Get-NetTCPConnection`. Stop only the disposable session you started. A forced stop can leave a cluster under `.cache/phase2-*`. Verify the exact data directory before using its PostgreSQL tools. Never reset a shared database |
| Auth build or migration fails | Check the pinned source, Go module connectivity and CLI version. Rehearse in a fresh local clone if the previous scratch directory is suspect. Avoid running the minimal SQL test fixture on a real project |
| Readiness returns 503 | Liveness alone does not prove schema availability. Check Auth startup, database port, role grants and all six migrations. Run the harness instead of launching only the UI |
| Browser suite cannot start | Check Chrome installation, build success and port 3180. Do not leave a separate Next process on the test port |
| Job remains queued | Check the worker process and its access to the same disposable database. The UI polls stored state. Refreshing a page does not start a second job |
| Scanned, malformed or incomplete résumé | Use manual entry, review the proposal and confirm the correct revision. No OCR or remote fallback is assumed |
| Missing cloud configuration | Stay in fixture mode. See [optional integrations](integrations.md) and [recovery](recovery.md). A missing credential is never a reason to weaken the client host checks |

Keep [.env.example](../.env.example) as a template. The supported demo needs no `.env`. The launcher injects temporary server values and never requires provider credentials. A fresh clone must not inherit an operator's private directory, OAuth grants or live allocation. Never delete an existing private ledger or draft guard to make a test pass.
