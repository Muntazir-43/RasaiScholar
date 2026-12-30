# Phase 2 — Authentication, CV auto-fill and profile

**Status · PASS** · 30 December 2026 · Windows development stack

The owner approved Phase 1.2. Rechecked the [previous evidence](phase-1-2.md), local PRD v3.0 (12 pages), master prompt, architecture and related planning documents. No applicable AGENTS.md was found. Base branch main at `f8cb4779391c509c38802c2aacb27d11f755b3de`. The owner authorized GitHub publication after the Phase 2 gate passed. Phase 3 remains pending approval.

## 1. Implemented

- Signup with 18+ attestation and explicit policy consent, sign-in, session renewal, sign-out and protected workspace routes. Public sample work remains under /preview.
- Settings display recorded consent. Permanent deletion requires the current password and typed DELETE. The API blocks further profile activity, invalidates sessions and deletes the Auth user with cascading account and revision removal.
- Upload a text PDF, review editable groups, correct or replace fields, or recover through manual entry. No account revision exists until explicit confirmation. Education supports multiple entries and original grading scales.
- History retains immutable revisions. The same owner can edit the current version and inspect prior snapshots. A transaction guard rejects absent and stale current revisions. Future research callers must use that guard. No run endpoint exists yet.

## 2. Files and decisions

| Area | Implementation |
|---|---|
| Local stack | [Build Auth](../../scripts/build-auth.ps1), [disposable harness](../../scripts/phase2_stack.py), [setup](../../README.md). PostgreSQL 18.7, Supabase CLI 3.8.0 and Supabase Auth v2.201.0 at commit `7912aac23d4258996092ea038c7c7a273df413e9`. A Windows overlay replaces the Unix socket-sharing hook with standard TCP listening. Each run uses new passwords, signing key and database. |
| Server boundary | [Next.js handlers](../../apps/web/app/api/%5B...path%5D/route.ts), [workspace guard](../../apps/web/lib/server-session.ts), [identity checks](../../apps/api/rasaischolar/security.py), [API](../../apps/api/rasaischolar/routes.py). Same-origin and request header checks, HttpOnly session cookies and a login context protect tab changes. FastAPI checks signed claims and live session ownership. |
| Storage | [Migration](../../supabase/migrations/20261230065401_profile_confirmation.sql), [transactions](../../apps/api/rasaischolar/store.py). The non-owner rs_api role gets transaction-local owner scope. A locked account row serializes revision updates. UUID request keys deduplicate retries. Restrictive deletion policies block further access. |
| CV review | [Worker](../../apps/api/rasaischolar/pdf_worker.py), [parser](../../apps/api/rasaischolar/extraction.py), [models](../../apps/api/rasaischolar/models.py), [editor](../../apps/web/components/profile-editor.tsx). A bounded subprocess receives the PDF over stdin. No raw CV database column, external model or inference client. Deterministic rules propose stated facts, with missing fields left blank. |
| Bounds | One PDF up to 5,000,000 bytes, 20 pages, 100,000 characters, 10 seconds and 256 MiB per worker. Two parsing slots per API process. Three uploads per owner per minute. JSON limited to 64 KiB. Generated [profile types](../../apps/web/lib/profile-types.ts) follow the FastAPI schema. |

## 3. Tests and verification

From the repository root, use the [setup commands](../../README.md) for the pinned dependencies, Auth build and paths. The final integrated check runs `scripts/phase2_stack.py test --cli $cli --postgres $pg --advisors` with the project Python. Both the CLI and API target only the temporary loopback cluster.

| Command or check | Observed result | Basis and limits |
|---|---|---|
| CLI migration up twice, list and db advisors | Applied 20261229172223 and 20261230065401. Repeat up reported current. Local and remote ledger entries matched. Advisor reported no issues after hoisting owner settings into scalar subqueries. | Real local PostgreSQL and Auth schema. CLI warned about future advisor deprecation. |
| python -m pip check and scripts/profile_types.py --check | No broken requirements or type drift | Locked Windows Python 3.12 environment |
| python -m pytest -q | 32 passed, 0 skipped in 49.90 s | Real local Auth, database, RLS and FastAPI test client. One Starlette warning about the httpx test transport. |
| npm run lint, npm run typecheck, npm test, npm run build | Zero lint or type errors, 2/2 unit tests passed, Next.js 16.5.3 production build passed | Local Node 24. Protected sections and API routes render dynamically. |
| npm run test:e2e -- --workers=2 | 32 passed in 5.1 minutes | Installed Chrome, production build, local Uvicorn, Supabase Auth and PostgreSQL. Synthetic accounts and PDF bytes only. |
| Repository and client checks | No matches for credential patterns in reviewed source or 38 compiled client files. No private API origins or server credential names in the client. Git ignored secrets, scratch state and test artifacts. | Pattern checks, Git exclusions and diff checks. These do not constitute a penetration test. |

### Acceptance evidence

- [API scenarios](../../apps/api/tests/test_profile.py) include absent consent, invalid signatures, issuer, audience, expiry, role, revoked sessions, two distinct owners, foreign read 404, foreign base 409, no persisted proposal, idempotency, stale edits and stale admission. Incorrect password denied erasure. Correct deletion returned 202. Auth and private rows disappeared, the old login was rejected and the second account remained usable.
- [Database scenarios](../../apps/api/tests/test_rls.py) exercise missing identity, Data API roles, forged ownership, cross-owner pointers, append-only enforcement and deletion restrictions. The runtime readiness check reads no private values.
- Synthetic PDFs exercised all fact groups, original GPA scale, missing GPA, uncertain values, skipped identifiers and injected instructions, timeout, non-PDF, malformed, encrypted, blank (no text layer), multiple files, oversized input and excess pages. An additional in-memory PyMuPDF test rasterized a synthetic degree into a one-image PDF with no text layer. The worker returned 422 NO_TEXT. No external model calls. Filters are conservative and manual review remains required.
- [Browser scenarios](../../apps/web/tests/e2e/profile.spec.ts) verify private redirects, age validation, real signup, extraction, correction from BS to BS Software Engineering, reload, replacement with MS Computing, earlier revision unchanged, sign-out, sign-in and deletion. Separate contexts exercise manual recovery, foreign revision access, cross-origin deletion denial and stale tab context. Removing the access cookie triggered renewal. Reusing a revoked refresh grant after sign-out returned to the expired-session message.
- [Foundation](../../apps/web/tests/e2e/foundation.spec.ts) and [landing](../../apps/web/tests/e2e/landing.spec.ts) cover the approved theme, navigation, examples, motion, keyboard focus and reduced motion. Axe and horizontal overflow checks cover representative rendered states. Responsive browser viewports do not replace physical device or full assistive-technology testing.

### Safe visual review

The local tests capture blank credential forms, synthetic reviewed fields, history and an empty deletion confirmation. Browser tracing stays off. Light and dark entry and workspace screens were checked at each width. The detailed profile flow alternates themes across widths.

| Width | Entry | Profile | Settings |
|---|---|---|---|
| 375 px | [Register](screenshots/phase-2/get-started-375.webp) · [Sign in](screenshots/phase-2/sign-in-375.webp) | [Review](screenshots/phase-2/review-375.webp) · [History](screenshots/phase-2/history-375.webp) | [Deletion](screenshots/phase-2/erasure-375.webp) |
| 768 px | [Register](screenshots/phase-2/get-started-768.webp) · [Sign in](screenshots/phase-2/sign-in-768.webp) | [Review](screenshots/phase-2/review-768.webp) · [History](screenshots/phase-2/history-768.webp) | [Deletion](screenshots/phase-2/erasure-768.webp) |
| 1280 px | [Register](screenshots/phase-2/get-started-1280.webp) · [Sign in](screenshots/phase-2/sign-in-1280.webp) | [Review](screenshots/phase-2/review-1280.webp) · [History](screenshots/phase-2/history-1280.webp) | [Deletion](screenshots/phase-2/erasure-1280.webp) |
| 1440 px | [Register](screenshots/phase-2/get-started-1440.webp) · [Sign in](screenshots/phase-2/sign-in-1440.webp) | [Review](screenshots/phase-2/review-1440.webp) · [History](screenshots/phase-2/history-1440.webp) | [Deletion](screenshots/phase-2/erasure-1440.webp) |

The initial signup request exposed Next.js normalizing the loopback origin. The handler now compares the exact incoming Host with an allowlisted loopback Origin. The fallback assertion now scopes alerts to main and waits for individual uploads. A mobile full-page capture showed the unfocused skip link over content. The link is clipped until focus. Missing labels now respond to typing. Rechecked the four layouts after rebuilding. The mobile heading and history are unobstructed, keyboard skip navigation works, and the manual degree field loses its missing marker. An initial 1280 px Settings capture preceded the consent timestamp. Added a wait for that text and reran lint, type checking and the six profile browser cases. All six passed in 1.8 minutes and the new captures show consent at every width.

## 4. Skills and MCP servers used

The [inventory](../tool-inventory.md) records Supabase, Postgres, database, Python backend, FastAPI, security, PDF, frontend, UX and testing skills. Supabase MCP and Context7 informed session and parsing decisions. The browser suite uses local Playwright with Chrome and axe. n8n MCP was read-only. No workflow IDs or run results apply.

## 5. Exit gate and cost

The Phase 2 development gate passed for AUTH-01, CV-02 and the relevant SAFE-17 and UX-16 checks. Stop for owner approval. Mandatory spend was **$0**. No hosted provisioning, paid API calls, model requests, n8n workflow mutations or executions. The user previously confirmed an active trial. Read-only instance context supplied neither expiry nor remaining executions. Verify both before live work.

The local email provider auto-confirms controlled addresses. Hosted email verification, TLS, production key rotation and public deployment remain untested. Use the synthetic stack on a trusted workstation. Parsing supports labelled text and common section patterns. There is no OCR or universal layout guarantee. Process limits do not provide OS-level network isolation. The disposable database is removed on normal exit. A stopped scratch database from the interrupted run was verified and removed.

## 6. Suggested commit message

`feat: add local Supabase authentication and confirmed CV profile revisions`

## 7. Dedicated continuation prompt

~~~text
I approve RasaiScholar Phase 2. Proceed with Phase 3 — Agent core and asynchronous contracts only.

Read PRD v3.0, the master prompt, applicable AGENTS.md, README, docs/phase-status.md, docs/phases/phase-2.md, architecture, decisions, development plan, contracts, data model, security, evaluation, UI, traceability and n8n runbook. Verify the previous gate and Git state. Include RUN-03, ACT-11, GRAPH-18 and LIMIT-15. Use LangGraph, Python backend, FastAPI, Supabase, database, security, frontend, UI/UX and testing skills, official docs, Context7 and Playwright. Check n8n read-only for remaining trial time and quota.

Implement a LangChain model interface, typed tools, conditional LangGraph paths, ranking, strict budgets, checkpoints and a durable single-worker job lifecycle. Bind jobs to the owner and exact current confirmed revision in one transaction. Implement the planned research, outreach job and OAuth contracts, discovery form, persisted progress/events and explicitly labelled fixture shortlist and details. Keep mock n8n transport confined to isolated contract tests. No live discovery, workflow changes, Gmail writes, sending, paid calls or private data in unpaid inference.

Test clean and repeated migrations on a disposable stack, two-owner isolation, unconfirmed and stale revision denial, divergent paths, partial results, failures, restart, cancellation, retry, duplicate requests and stop limits. Run pip check, pytest, contract drift checks, npm run lint, npm run typecheck, npm test, npm run build and Playwright at 375/768/1280/1440 px. Preserve Phase 2 behavior. Verify progress survives reload and restart. Document OpenAlex access, source policies, free model eligibility, two registered OAuth testers, local redirect and W04 callback strategy and actual trial feasibility without exposing credentials.

Update traceability, inventory, phase status and docs/phases/phase-3.md. On PASS, commit and push Phase 3 to GitHub, verify the remote commit and include its link with the seven-part report and Phase 4 prompt. Otherwise keep changes local and provide remediation. Stop for explicit approval before Phase 4.
~~~
