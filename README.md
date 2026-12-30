# RasaiScholar

RasaiScholar is a local portfolio project for Pakistani MS and PhD applicants exploring research supervisors in China, South Korea and Japan. Phase 2 adds real local Supabase accounts, consent, CV review, confirmed profile history and deletion. Research and Gmail remain synthetic previews. [Phase 2 evidence](docs/phases/phase-2.md) · [Landing design](docs/phases/phase-1-2.md).

![RasaiScholar landing page](docs/phases/screenshots/phase-1-2/hero.webp)

## Local setup

Use Node.js 24 with npm and Python 3.12. Run these commands in PowerShell from the workspace root.

~~~powershell
python -m venv .venv
& ./.venv/Scripts/python.exe -m pip install --require-hashes -r apps/api/requirements-dev.lock
& ./.venv/Scripts/python.exe -m pip check
npm.cmd --prefix apps/web ci
~~~

## Accounts and CV review on Windows

Use Git, Go 1.27.5 on PATH, PostgreSQL 18 Windows binaries, Supabase CLI 3.8.0 and installed Chrome. Run the following in the same shell. Substitute the paths to the CLI and PostgreSQL bin folder. The build script checks out [Supabase Auth v2.201.0](https://github.com/supabase/auth/tree/v2.201.0), verifies its commit and uses Go's build overlay for Windows TCP compatibility. Run this on a trusted workstation with test data only.

~~~powershell
./scripts/build-auth.ps1
$cli = 'C:/path/to/supabase.exe'
$pg = 'C:/path/to/postgres/bin'
& ./.venv/Scripts/python.exe scripts/phase2_stack.py dev --cli $cli --postgres $pg
~~~

Keep ports 54326, 9999, 8000 and 3000 free. Open [Get started](http://127.0.0.1:3000/get-started) and use a synthetic email and unique test password. Email auto-confirm is local only. Confirm age and consent, then upload a text PDF or enter details manually. Try lines such as `Degree: BS`, `University: Example Institute`, `CGPA: 3.40/4.00` and `Projects: Example project`. Review before saving. Replace or edit to create a second revision. Sign out or erase the account in Settings.

Each run creates an isolated loopback cluster and temporary credentials. Ctrl+C in dev stops the stack and discards that run's database on normal teardown. A forced process kill can leave a scratch cluster under ignored `.cache/phase2-*`. Do not publish this directory. Keep the development ports private. Do not supply hosted credentials or real student CVs.

For public UI or probe-only work, run `./scripts/dev-web.ps1` and `./scripts/dev-api.ps1` separately. See [sample](http://127.0.0.1:3000/preview), [health](http://127.0.0.1:8000/health) and [readiness](http://127.0.0.1:8000/ready). Readiness returns 503 until the database and schema are configured.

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
Pop-Location
& ./.venv/Scripts/python.exe scripts/profile_types.py --check
& ./.venv/Scripts/python.exe scripts/phase2_stack.py test --cli $cli --postgres $pg --advisors
~~~

Standalone pytest skips integration cases without an isolated stack. The Phase 2 test command applies both migrations twice, lists the ledger, runs the advisor, then runs pytest and Playwright against real local services. Use mode `pytest` or `browser` to isolate either suite. Browser checks use the production build on port 3180 and save synthetic screenshots under `.cache/phase2-qa`. Running the browser suite alone outside this harness deliberately blocks account creation. After profile schema edits, regenerate types with `scripts/profile_types.py` using the project Python.

The [phase status](docs/phase-status.md) records the approval gate. See [architecture](docs/architecture.md), [traceability](docs/requirements-traceability.md) and the [n8n runbook](docs/n8n-runbook.md) for planned integrations.
