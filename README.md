# RasaiScholar

RasaiScholar is a local portfolio project for Pakistani MS and PhD applicants exploring research supervisors in China, South Korea and Japan. The foundation includes a public landing page, themed account previews, a synthetic research workspace, an API with health and readiness probes, and the first Supabase migration. The preview uses temporary sample interactions and collects no credentials. [Phase 1.2 review and screenshots](docs/phases/phase-1-2.md).

![RasaiScholar landing page](docs/phases/screenshots/phase-1-2/hero.webp)

## Local setup

Use Node.js 24 with npm and Python 3.12. Run these commands in PowerShell from the workspace root.

~~~powershell
python -m venv .venv
& ./.venv/Scripts/python.exe -m pip install --require-hashes -r apps/api/requirements-dev.lock
& ./.venv/Scripts/python.exe -m pip check
npm.cmd --prefix apps/web ci
~~~

In separate terminals run `./scripts/dev-web.ps1` and `./scripts/dev-api.ps1`. Open [landing](http://127.0.0.1:3000), [workspace](http://127.0.0.1:3000/overview) and [health](http://127.0.0.1:8000/health). Use [readiness](http://127.0.0.1:8000/ready) to verify the database connection. The API reports `DATABASE_UNCONFIGURED` with HTTP 503 until a connection URL is supplied.

## Database

Use an authorized isolated Supabase development project or the Supabase CLI's local stack. For local Supabase, start the approved Docker-compatible runtime and run `supabase start` from this workspace, followed by `supabase migration up`. Run it a second time to check that the migration ledger leaves the schema unchanged. Review `supabase migration list`. Read [database model](docs/data-model.md) for the planned schema beyond this foundation.

The migration creates `rs_private` with owner-scoped `account` and `profile_revision` tables. It does not expose these through the Data API. Keep `rs_api` as a non-owner without BYPASSRLS. To enable readiness on a dev stack, provision login and a unique password for `rs_api` through the approved database administration path. Put its URL in an ignored root `.env` based on [the template](.env.example). Use TLS and the provider’s recommended connection mode for remote development. Keep elevated credentials out of app configuration.

For Windows verification without Docker, use local PostgreSQL 18 binaries and the Supabase CLI 3.8.0 or a compatible version whose `migration up --help` accepts `--remote=<url>`. The script initializes a new loopback-only cluster under the ignored `.cache` directory, supplies the minimal Auth database fixture, applies and rechecks the migration, runs tests against the database, then stops the cluster. It uses temporary random passwords. Never run the Auth fixture on a Supabase project.

~~~powershell
./scripts/test-postgres.ps1 -PostgresBin 'C:/path/to/postgres/bin' -SupabaseCli 'C:/path/to/supabase.exe'
~~~

## Checks

~~~powershell
Push-Location apps/api
& ../../.venv/Scripts/python.exe -m pytest -q
Pop-Location

Push-Location apps/web
npm.cmd run lint
npm.cmd run typecheck
npm.cmd test
npm.cmd run build
npm.cmd run test:e2e
Pop-Location
~~~

API unit tests work without database configuration. Run the disposable database script for the ownership and live-schema readiness tests. Browser tests start the built application using installed Chrome. Set `PLAYWRIGHT_CHANNEL` to another installed Chromium channel if needed. With `RASAISCHOLAR_SCREENSHOTS` set to an approved local directory, the suite saves the four review widths and both mobile navigation views.

The [phase status](docs/phase-status.md) records the approval gate. See [architecture](docs/architecture.md), [traceability](docs/requirements-traceability.md) and the [n8n runbook](docs/n8n-runbook.md) for planned integrations.
