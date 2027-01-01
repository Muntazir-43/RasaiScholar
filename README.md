# RasaiScholar

RasaiScholar is a local portfolio project for Pakistani MS and PhD applicants exploring research supervisors in China, South Korea and Japan. Phase 2 adds real local Supabase accounts, consent, CV review, confirmed profile history and deletion. Phase 3 adds persisted research using fictional faculty, a real local worker and saved activity. Phase 4 adds optional public discovery and recent papers via W01 and W02. [Phase 5](docs/phases/phase-5.md) adds W03 official evidence, transparent research fit, six scholarship routes and saved selections. [Live evidence](docs/phases/phase-4.md). [Phase 6](docs/phases/phase-6.md) adds checked local outreach review, opt-in Gmail OAuth and W04 coordination. Ordinary startup disables Gmail. [Phase 3 evidence](docs/phases/phase-3.md) · [Manual readiness steps](docs/phase-3-readiness.md). [Phase 2 evidence](docs/phases/phase-2.md) · [Landing design](docs/phases/phase-1-2.md).

![RasaiScholar landing page](docs/phases/screenshots/phase-1-2/hero.webp)

## Controlled Gmail test

First install dependencies and use the disposable stack instructions below. The default remains offline. Read the [phase evidence](docs/phases/phase-6.md), [operating limits](docs/n8n-runbook.md) and [credential recovery guide](workflows/n8n/README.md). Reconfirm authorization, trial capacity and the expiry before any new calls.

1. Configure the Google Web client, tester accounts, environment and separate W04 credential from the readiness and recovery guides. Build Next and run its production server bound to 127.0.0.1 on port 3000. Never use development access logs for the callback.
2. Use the existing disposable launcher in serve mode with --live --gmail for controlled consent only. Only after separate explicit authorization, the additional --self-test switch permits one approved draft to the verified connected mailbox. Never remove private/controlled-draft.claim to replay an uncertain write. No command here enables professor-addressed writes.
3. Create two synthetic RasaiScholar accounts with separate browser profiles. On each, connect its own controlled tester at Settings. Use only fictional profile facts. Save the exact verified contact, prepare and inspect its supported inquiry. Confirm the self-only banner, destination and review checkbox before the authorized write. Observe provider status and account choice, never send. Disconnect both before closing the stack.
4. The disposable database and encryption key do not persist after shutdown. Grant revocation may need the user's [Google connections page](https://myaccount.google.com/connections) if the session is interrupted. Saved Gmail drafts remain under user control.

## Local setup

Use Node.js 24 with npm and Python 3.12. Run these commands in PowerShell from the workspace root.

~~~powershell
python -m venv .venv
& ./.venv/Scripts/python.exe -m pip install --require-hashes -r apps/api/requirements-dev.lock
& ./.venv/Scripts/python.exe -m pip check
npm.cmd --prefix apps/web ci
~~~

## Accounts, CV review and fixture research on Windows

Use Git, Go 1.27.5 on PATH, PostgreSQL 18 Windows binaries, Supabase CLI 3.8.0 and installed Chrome. Run the following in the same shell. Substitute the paths to the CLI and PostgreSQL bin folder. The build script checks out [Supabase Auth v2.201.0](https://github.com/supabase/auth/tree/v2.201.0), verifies its commit and uses Go's build overlay for Windows TCP compatibility. Run this on a trusted workstation with test data only.

~~~powershell
./scripts/build-auth.ps1
$cli = 'C:/path/to/supabase.exe'
$pg = 'C:/path/to/postgres/bin'
& ./.venv/Scripts/python.exe scripts/phase2_stack.py dev --cli $cli --postgres $pg
~~~

Keep ports 54326, 9999, 8000 and 3000 free. Open [Get started](http://127.0.0.1:3000/get-started) and use a synthetic email and unique test password. Email auto-confirm is local only. Confirm age and consent, then upload a text PDF or enter details manually. Try lines such as `Degree: BS`, `University: Example Institute`, `CGPA: 3.40/4.00` and `Projects: Example project`. Review before saving. Replace or edit to create a second revision. Sign out or erase the account in Settings.

For a research check, confirm a synthetic degree and Python skill, then open Discover. Choose Japan, PhD, Autumn 2028, preferred funding and NLP. Save and start a fixture run. The worker searches two topics, checks fictional affiliations and papers and ranks seven records. Reload Runs to view persisted steps. Filter the shortlist to active grants and open a record. Real outreach is disabled.

The harness starts a separate local worker with a temporary rs_worker login. Keep RS_WORKER_URL private to that process and isolated tests. No model key, Gmail connection or n8n workflow is needed. The worker and FastAPI must share the same disposable database. Stopping only the worker leaves jobs queued until a worker restarts or their deadline is reached.

Each run creates an isolated loopback cluster and temporary credentials. Ctrl+C in dev stops the stack and discards that run's database on normal teardown. A forced process kill can leave a scratch cluster under ignored `.cache/phase2-*`. Do not publish this directory. Keep the development ports private. Do not supply hosted credentials or real student CVs.

For public UI or probe-only work, run `./scripts/dev-web.ps1` and `./scripts/dev-api.ps1` separately. See [sample](http://127.0.0.1:3000/preview), [health](http://127.0.0.1:8000/health) and [readiness](http://127.0.0.1:8000/ready). Readiness returns 503 until the database and schema are configured.

## Opt-in public discovery

The default development stack and ordinary tests use labeled fixtures. For a currently authorized free Cloud testing window only, review the [quota record](docs/n8n-runbook.md), [credential and path setup](workflows/n8n/README.md) and [local settings](.env.example). Avoid live mode after the recorded cutoff or without a reconciled ledger. Never put a student CV, contact details or a free-text query into this test.

~~~powershell
node --test workflows/n8n/exports.test.cjs workflows/n8n/verification.test.cjs
& ./.venv/Scripts/python.exe scripts/phase2_stack.py dev --live --cli $cli --postgres $pg
~~~

Use a synthetic confirmed profile. Choose OpenAlex · Live in Discover, one country and ML. Start one search and follow Runs to Shortlist. A run may spend up to 16 webhook attempts and 32 provider requests. Changing tabs or refreshing does not start another search. Only exact [reviewed mappings](apps/api/rasaischolar/official.json) can advance from publication lead to verified professor. Missing or obfuscated email blocks selection. Use the filters and evidence links to review each match. Choose up to five eligible records. Selections persist on the same revision and run. Outreach stays disabled. See [W03 setup](workflows/n8n/README.md#phase-5-official-verification) before opting in. Stop with Ctrl+C. Keep the ignored quota ledger even after the disposable cluster is removed.

The opt-in sample uses ML for Japan and South Korea and NLP for China. For an explicitly approved three-country test use `serve --live` instead of `dev --live`, build the web app, then run the following in a separate PowerShell session from the repository root with port 3180 free. Close the test shell afterwards to discard its flags.

~~~powershell
$env:RS_LOCAL_AUTH_TESTS="1"
$env:RS_OPENALEX_TESTS="approved"
npm.cmd --prefix apps/web run test:e2e -- openalex.spec.ts --workers=1
~~~

## Optional offline provider check

Run the following from the repository root only if you have prepared the ignored root `.env` for the [Phase 3 readiness checklist](docs/phase-3-readiness.md). The fixture application and test suite work without provider secrets. The command checks the file locally and prints fixed labels. It never verifies provider authentication, registers a grant, starts a workflow or enables a runtime adapter.

~~~powershell
Push-Location apps/api
& ../../.venv/Scripts/python.exe -B -m rasaischolar.provider_check
Pop-Location
~~~

The commented names in [.env.example](.env.example) are used only by this check. The application still runs with OAuth disabled, no external requests and a deterministic local planner. OpenAlex credentials belong in n8n credential storage. Keep the root file out of Git, the client and any diagnostic output.

## Database

Use an authorized isolated Supabase development project or the Supabase CLI's local stack. For local Supabase, start the approved Docker-compatible runtime and run `supabase start` from this workspace, followed by `supabase migration up`. Run it a second time to check that the migration ledger leaves the schema unchanged. Review `supabase migration list`. Read [database model](docs/data-model.md) for the planned schema beyond this foundation.

The migrations create `rs_private` with account, revision, preferences, job, event and command data plus the separate `rs_graph` checkpoint schema. It does not expose these through the Data API. Keep `rs_api` as a non-owner without BYPASSRLS. To enable readiness on a dev stack, provision login and a unique password for `rs_api` through the approved database administration path. Put its URL in an ignored root `.env` based on [the template](.env.example). Use TLS and the provider’s recommended connection mode for remote development. Keep elevated credentials out of app configuration.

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

Standalone pytest skips integration cases without an isolated stack. The full test command runs migration up twice across all three versions, lists the ledger, runs the advisor, then runs pytest and Playwright against real local services. Use mode `pytest` or `browser` to isolate either suite. Browser checks use the production build on port 3180 and save synthetic screenshots under `.cache/phase3-qa`. Running the browser suite alone outside this harness deliberately blocks account creation. After API schema edits, regenerate types with `scripts/profile_types.py` using the project Python.

The [phase status](docs/phase-status.md) records the approval gate. See [architecture](docs/architecture.md), [traceability](docs/requirements-traceability.md) and the [n8n runbook](docs/n8n-runbook.md) for planned integrations.
