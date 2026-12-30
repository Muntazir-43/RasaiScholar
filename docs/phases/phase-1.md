# Phase 1 — Foundation and Design System

> Historical report. Screenshot links in this report refer to the owner’s local capture archive. See [Phase 1.2](phase-1-2.md) for the published comparisons.

**Status — PASS** · Awaiting approval for Phase 2

## 1. Implemented

- Built the branded landing page, public workspace preview, mobile navigation sheet and account availability screens.
- Added shared Tailwind tokens, local Geist typography, serif display headings, optimized logo assets and reusable shadcn-style components backed by Radix.
- Created the typed FastAPI foundation with lifetime-scoped configuration, health and database readiness probes.
- Added the private account and immutable profile revision schema, owner policies, a migration harness and synthetic fixtures.
- Pinned dependencies and added local scripts, a setup guide and automated checks.

## 2. Files and decisions

[Setup](../../README.md) · [web manifest](../../apps/web/package.json) · [API entry point](../../apps/api/rasaischolar/main.py) · [migration](../../supabase/migrations/20261229172223_foundation.sql) · [database harness](../../scripts/test-postgres.ps1) · [browser suite](../../apps/web/tests/e2e/foundation.spec.ts) · [traceability](../requirements-traceability.md).

Kept Next.js 16.5.3 on webpack for this host after Turbopack's local PostCSS worker connection failed on Windows. The readiness probe uses a synchronous, time-bounded PostgreSQL query in FastAPI's thread pool. The real database test exposed the incompatibility between Psycopg's async connection and the default Windows event loop. The migration uses a non-owner API role, with private schemas denied to the browser-facing roles. Live Supabase Auth and API identity binding are Phase 2 work. [Next.js CLI](https://nextjs.org/docs/app/api-reference/cli/next) · [Psycopg async limitations](https://www.psycopg.org/psycopg3/docs/advanced/async.html).

## 3. Tests and verification

| Command or check | Observed result | Scope and limitation |
|---|---|---|
| `npm ci` | Clean installation from lockfile. npm reported 0 known vulnerabilities | Windows, Node 24 and npm |
| `python -m pip install --require-hashes -r apps/api/requirements-dev.lock` and `python -m pip check` | Clean virtual environment installed successfully. No broken requirements | Python 3.12.7, FastAPI 0.170.3, Psycopg 3.3.11 |
| `npm run lint`, `npm run typecheck`, `npm test`, `npm run build` | Lint and types passed, 2 unit tests passed and production build succeeded | A typegen/build overlap initially regenerated shared route types. Rechecked sequentially |
| `./scripts/dev-api.ps1` and live HTTP probes | Uvicorn started, /health returned 200 and /ready returned the expected 503 with DATABASE_UNCONFIGURED | Real local service without a configured database. Positive database readiness tested below |
| `./scripts/test-postgres.ps1` | CLI 3.8.0 applied migration 20261229172223, the repeat applied zero migrations and local/DB versions matched | Fresh disposable PostgreSQL 18.7 with minimal Supabase Auth schema and roles fixture. No cloud project migration |
| `python -m pytest -q` through the database harness | 18 passed. Includes two owners, both browser-role denials, denied cross-owner writes and revision references, append-only revision, missing identity and real database readiness 200 | Starlette emits one deprecation warning for its current httpx TestClient adapter. The database-free run passes ten tests and skips only those that depend on PostgreSQL |
| `npm run test:e2e`, screenshot review and Playwright MCP snapshot | 8 passed at 375, 768, 1280 and 1440 px. Confirmed CTA navigation, keyboard skip link, Escape, focus restoration, no document overflow and no axe violations in checked states | Locally served production build in Chrome. No general accessibility conformance claim |
| `git status`, `git check-ignore`, source hashes and bundle canary scan | Local repository on main. Credential names and ignored paths excluded. Source hashes unchanged. No server-only canary in emitted static assets or prerendered routes | No commit or remote configured |

Visual review found extra space below the footer on short account-preview pages. The public layout now keeps the footer at the viewport bottom. Dialog evidence now captures the actual viewport. Rebuilt and reran the full browser suite.

| Width | Landing | Workspace | Additional states |
|---|---|---|---|
| 375 px | [Landing](screenshots/phase-1/landing-375.png) | [Workspace](screenshots/phase-1/workspace-375.png) | [Menu](screenshots/phase-1/navigation-375.png) · [Get started](screenshots/phase-1/get-started-375.png) · [Sign in](screenshots/phase-1/sign-in-375.png) |
| 768 px | [Landing](screenshots/phase-1/landing-768.png) | [Workspace](screenshots/phase-1/workspace-768.png) | [Menu](screenshots/phase-1/navigation-768.png) |
| 1280 px | [Landing](screenshots/phase-1/landing-1280.png) | [Workspace](screenshots/phase-1/workspace-1280.png) | Desktop sidebar tested |
| 1440 px | [Landing](screenshots/phase-1/landing-1440.png) | [Workspace](screenshots/phase-1/workspace-1440.png) | [Get started](screenshots/phase-1/get-started-1440.png) · [Sign in](screenshots/phase-1/sign-in-1440.png) |

## 4. Skills and MCP servers

Used the PDF, frontend, UI/UX, Python backend, FastAPI, database, Supabase, Supabase Postgres best practices, production security, deployment and testing skills. Context7 supplied Next.js guidance. The shadcn MCP confirmed Button and Sheet registry dependencies. Playwright MCP inspected the live local landing page and the pinned local runner verified the viewports. n8n MCP returned one personal project and zero workflows. No dedicated Supabase MCP or n8n billing operation was exposed. [Tool inventory](../tool-inventory.md).

## 5. Exit gate and cost

Foundation coverage for F01, F07 and F12 has passed. Full Auth, live workflow and research evidence belongs to later gates. Additional spend was $0 with zero n8n workflow executions. The trial was previously confirmed active and its current expiry and remaining balance were unavailable. Real Supabase Auth requires an authorized development stack and controlled users for Phase 2. The isolated database harness was stopped after testing.

## 6. Suggested commit

`feat: establish RasaiScholar foundation and design system`

## 7. Phase 2 prompt

[Copy-ready approval and Phase 2 prompt](../phase-status.md#copy-ready-phase-2-prompt).
