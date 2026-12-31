# Phase 3 — Agent core and asynchronous contracts

**Status · PASS** · 30–31 December 2026 local time

The owner approved [Phase 2](phase-2.md). The initial working tree was clean at [d136fd9](https://github.com/Muntazir-43/RasaiScholar/commit/d136fd997289dfb1bb12b6fcf4cbd34566d2592d) on main. Reviewed all 12 PRD pages, the master prompt, README, phase records and linked design, architecture, planning, contract, security and evaluation documents. No applicable AGENTS.md was found. The owner subsequently confirmed provider registration and approved both the FastAPI authorization design and the outbound W04 return contract. See [configuration evidence](../phase-3-readiness.md) for limits.

## 1. Implemented

- Saved discovery preferences and owner-bound job admission against the exact current confirmed profile revision.
- Typed LangChain planner and four local tools. Conditional LangGraph routing, limited retries, deterministic research fit, bounded fictional results and explicit evidence gaps.
- Separate worker with a single renewable lease, fenced recovery, PostgreSQL checkpoints, ordered events, cancellation and linked retries. Pending account deletion releases the slot before upstream cleanup.
- Authenticated research and fixture outreach job APIs. OAuth and provider writes remain disabled.
- Signed-in preferences, activity after reload, run history, sortable and filterable shortlist and fictional professor details. Public preview stays separate.

## 2. Files and decisions

[Architecture](../architecture.md) · [data model](../data-model.md) · [migration](../../supabase/migrations/20261230162421_research_jobs.sql) · [contracts](../integration-contracts.md) · [security](../security-and-privacy.md) · [traceability](../requirements-traceability.md)

[Graph](../../apps/api/rasaischolar/research.py), [worker](../../apps/api/rasaischolar/worker.py), [job transactions](../../apps/api/rasaischolar/jobs.py) and [routes](../../apps/api/rasaischolar/job_routes.py) use local deterministic decisions. Only whitelisted topic, coverage and evidence data drive the planner. The graph receives confirmed facts for local scoring through a closure. It never serializes the CV or full profile. Each pure step writes its checkpoint, usage and event in a single transaction. A remote adapter would require separately committed reservations and receipts.

[Discovery](../../apps/web/components/discovery.tsx), [timeline and history](../../apps/web/components/research-activity.tsx) and [shortlist](../../apps/web/components/shortlist.tsx) use the existing authenticated same-origin boundary. [Setup](../../README.md) uses the existing [disposable harness](../../scripts/phase2_stack.py) with a separate restricted worker login.

## 3. Tests and verification

| Check | Observed outcome | Scope and limits |
|---|---|---|
| CLI migration up twice, list, db advisors | Three versions applied to a new loopback cluster, second run up to date, local and remote ledger matched, no issues reported | Real disposable PostgreSQL and Supabase Auth. CLI warned about future advisor deprecation. No hosted changes |
| Hash-locked Python install, python -m pip check, scripts/profile_types.py --check | Passed, no broken dependencies or generated type drift | Windows project environment |
| python -m pytest -q via harness | 50 passed in 142.18 seconds, zero skipped, including seven new configuration checks | Real API, Auth, database and checkpoints, synthetic accounts and controlled tools |
| [Offline provider check](../../apps/api/rasaischolar/provider_check.py) and [negative cases](../../apps/api/tests/test_provider_check.py) | Six local checks passed. The tests cover missing settings, placeholders, unresolved references, incorrect callback, mismatched model, public exposure and output redaction | No OAuth exchange, model request or credential validation by a provider |
| npm run lint, npm run typecheck, npm test, npm run build | Zero lint warnings, type generation and checking passed, 2/2 unit tests passed, production build generated 14 pages | Local Next.js production build |
| Playwright via full harness | 40/40 passed in 7.5 minutes across four files including eight research journeys | Installed Chrome on the production build, 375/768/1280/1440 px. Local services and synthetic data only |
| Git and bundle | git diff --check passed. Environment files, cache, virtual environment, browser outputs and build excluded. No matches in source or 39 JS/CSS/map files. An exact local comparison of configured confidential values also found no matches across all 41 static assets | Pattern checks cannot prove absence of all secrets. Git may normalize lockfile line endings |

[Backend scenarios](../../apps/api/tests/test_research.py) demonstrated the following outcomes.

- Two accounts could not read or control one another's runs, items, matches or events. Direct rs_api queries under the other subject saw no job, step or preferences. Unconfirmed, foreign and superseded revisions were rejected. Erasure removed job and checkpoint data. A pending deletion released the slot to a second owner.
- A separate process exited after deduplication. The test advanced lease expiry in the disposable database, claimed a higher epoch and rejected the old epoch. The saved thread completed with one plan, two searches, ordered sequence numbers and seven matches. Lease expiry was simulated. The process exit and checkpoint reads were real.
- ML finished with five records and no refinement. NLP expanded from two direct results to seven. Security used targeted affiliation evidence. Invalid actions, unexpected records, duplicate hits, upper bounds and rolling publication dates were checked. A forced failure yielded a linked retry. Paper timeouts then produced two partial records with the original deadline and exhausted retry budget.
- Cancellation stopped the lease. Duplicate keys returned the same ID and changed payloads conflicted. A fourth fresh request in an hour and reservations exceeding five daily outreach items were rejected. An accepted fixture outreach job ended with OAUTH_DISABLED and blocked items. Only the isolated W04 correlation test simulated an n8n response.

[Browser checks](../../apps/web/tests/e2e/research.spec.ts) used all three destinations. The runs preserved preferences, reloaded the timeline, displayed seven matches, reduced the list to one grant with the filter, opened details via Enter, kept outreach disabled and reopened history. The research journeys asserted zero unexpected hosts, page errors, horizontal overflow or axe WCAG 2 A/AA and 2.1 A/AA findings at the sampled states. Automated checks do not replace assistive technology testing.

The initial exact-label country selector stalled on nested options. The test now uses accessible combobox names. A desktop detail check timed out while the loading indicator was visible. The rerun allowed 15 seconds for asynchronous assertions. The successful full run wrote 40 research captures. Reviewed the 20 examples below. At 375 px, labels, activity and evidence wrap within cards. At 768 px the history follows the main content. Desktop places history alongside the result. The mobile shortlist is long and vertically scrollable.

| Screen | 375 light | 768 dark | 1280 light | 1440 dark |
|---|---|---|---|---|
| Preferences | [375](screenshots/phase-3/discover-375.webp) | [768](screenshots/phase-3/discover-768.webp) | [1280](screenshots/phase-3/discover-1280.webp) | [1440](screenshots/phase-3/discover-1440.webp) |
| Run activity | [375](screenshots/phase-3/timeline-375.webp) | [768](screenshots/phase-3/timeline-768.webp) | [1280](screenshots/phase-3/timeline-1280.webp) | [1440](screenshots/phase-3/timeline-1440.webp) |
| Shortlist | [375](screenshots/phase-3/matches-375.webp) | [768](screenshots/phase-3/matches-768.webp) | [1280](screenshots/phase-3/matches-1280.webp) | [1440](screenshots/phase-3/matches-1440.webp) |
| Professor detail | [375](screenshots/phase-3/detail-375.webp) | [768](screenshots/phase-3/detail-768.webp) | [1280](screenshots/phase-3/detail-1280.webp) | [1440](screenshots/phase-3/detail-1440.webp) |
| Overview | [375](screenshots/phase-3/overview-375.webp) | [768](screenshots/phase-3/overview-768.webp) | [1280](screenshots/phase-3/overview-1280.webp) | [1440](screenshots/phase-3/overview-1440.webp) |

## 4. Skills and MCP servers used

The [tool inventory](../tool-inventory.md) distinguishes installed tools from use. Applied LangGraph, Python backend, FastAPI, Supabase, PostgreSQL, database, security, frontend, UI/UX, testing, PDF and evaluation skills. Context7 and official documentation informed persistence and provider checks. Supabase MCP supplied documentation. Playwright ran locally. The n8n MCP instance context was read-only and empty. Read-only credential metadata returned one matching OpenAlex Bearer Auth entry. No billing capability, workflow ID, execution or validation result was available.

## 5. Exit gate and cost

**PASS for Phase 3.** Fixture graph behavior, asynchronous contracts, recovery, ownership, browser progress and the pre-activation readiness review passed. The [provider checklist](../phase-3-readiness.md) separates console confirmations from independent file and metadata checks. No live integration is claimed. The optional file check cannot verify a key, a grant or production delivery.

| Readiness evidence | Verification boundary |
|---|---|
| n8n Cloud · 1,000 executions, 12 days displayed, no paid plan. Owner confirmed 11 January 16:00 PKT expiry | [Nine-day plan](../development-plan.md#capacity-review-at-the-phase-3-gate) with 700 normal executions, 300 reserved and exports due 10 January 11:00 UTC. Reforecast before activation or on delay |
| Google · External Testing, Gmail API enabled, two registered testers and only openid, userinfo.email and gmail.compose confirmed by owner | Client settings present and exact development redirect matched locally. Owner approved FastAPI OAuth and W04 outbound response. Grants and Gmail writes disabled |
| OpenAlex · Free, 100% remaining, reset 07:36 UTC, no paid subscription or automatic top-ups per owner | One n8n Bearer Auth credential matched. No retrieval or provider validation |
| Gemini · Free, no paid billing. Owner confirmed gemini-3.5-flash-lite, 15 RPM, 250,000 TPM, 500 RPD | Key present and model ID matched. Eligible synthetic evaluation only, no private data or inference |

Mandatory spend was **$0**. No workflow was created, changed, published or executed. No model call, discovery, Gmail grant or draft was attempted. Live credentials and quota checks must be refreshed in their authorized phases. No W03 registry source has been approved by these fixture tests. Phase 4 has not started.

## 6. Suggested commit message

`feat: persist owner-scoped fixture research and resumable LangGraph jobs`

## 7. Dedicated Phase 4 prompt

Copy only when ready to authorize the specified live work.

~~~text
I approve RasaiScholar Phase 3. Proceed with Phase 4 only — n8n MCP and live discovery/publications.

Read PRD v3.0, the master prompt, applicable AGENTS.md, README, docs/phase-status.md, docs/phases/phase-3.md, docs/phase-3-readiness.md, docs/n8n-runbook.md and the linked architecture, contracts, security, evaluation, design and planning documents. Verify the Phase 3 GitHub commit and the working tree. Use the relevant LangGraph, FastAPI, Python, Supabase, database, security, frontend, UI and testing skills, Context7, official docs and Playwright.

Refresh actual n8n expiry, remaining executions, concurrency and timeout, OpenAlex free allowance and reset, endpoint costs and source rules. Recalculate the schedule and reserve before any dispatch. The previous report had 1,000 executions and an 11 January 16:00 PKT expiry. Recheck both. Preserve the 30% execution reserve, export at least 24 hours before expiry and spend $0. Stop before a live step if access, cost, scope or time cannot be bounded.

Use the n8n MCP discovery, preferences, SDK, node, validation and export process in the runbook. I authorize creation, validation, bounded testing and publication of only RS-W01 and RS-W02 for this controlled development project. Use the existing OpenAlex Bearer Auth credential only for approved API requests. Connect the two authenticated workflows to the owner-bound FastAPI/LangGraph worker, database and UI. Keep remote I/O outside local transactions. Enforce strict schemas, deadlines, request reservations, idempotency, redaction, caching, deduplication and explicit partial results. Keep fixture and live modes distinct. Use synthetic applicants and permitted public academic queries only.

Verify real end-to-end calls, author and institution identity, recent publications, error and recovery cases, usage deltas and sanitized exports. Run clean and repeated disposable migrations, pip check, pytest, contract drift, frontend lint, typecheck, unit tests, production build, Playwright at 375/768/1280/1440, accessibility, secret and bundle scans. Update evidence, traceability, inventory and phase status. Report actual coverage and remaining quota. On PASS commit and push, verify the remote SHA and provide the seven-part report and Phase 5 prompt. Otherwise keep work local and provide remediation. No W03, W04, Gmail authorization, private inference or paid activity. Stop before Phase 5 for explicit approval.
~~~
