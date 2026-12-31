# Phase 4 · Live discovery and publications

31 December 2026 · **PASS** [Status](../phase-status.md) · [capacity and usage](../n8n-runbook.md) · [restore](../../workflows/n8n/README.md)

## 1. Implemented

The approved Phase 3 baseline was [21d4c12](https://github.com/Muntazir-43/RasaiScholar/commit/21d4c128092e5441f08c812d7153717f2d80461f), verified against origin/main with a clean starting tree. Only W01 and W02 were created and published. A synthetic signed-in applicant confirmed a revision and selected OpenAlex in Discover. Each accepted run went through the Next proxy, FastAPI, a leased LangGraph worker, authenticated n8n Cloud webhooks, OpenAlex works and PostgreSQL. The browser reloaded, polled persisted events and reviewed real author leads and papers. The default remains local fixtures.

## 2. Files and decisions

- [Live graph](../../apps/api/rasaischolar/live.py), [transport](../../apps/api/rasaischolar/openalex.py), [institution registry](../../apps/api/rasaischolar/institutions.json) and [worker](../../apps/api/rasaischolar/worker.py). Five education institutions per country. Query the first chosen topic and expand on weak coverage. At most 20 unique authors screened, ten projected, three papers each in a rolling three-year window. Demand the institution on the same authorship, stable IDs and a consistent name. Keep outreach blocked. A published affiliation does not prove a current job.
- [Migration](../../supabase/migrations/20261231104027_live_research.sql) and [data model](../data-model.md). The worker reserves the batch and commits before remote I/O. Fence late responses by owner and lease. Reuse valid same-owner receipts for up to 12 hours within a UTC day. A durable local allowance ledger survives disposable database resets. Single installation and single worker only.
- [Discover](../../apps/web/components/discovery.tsx), [activity](../../apps/web/components/research-activity.tsx) and [shortlist](../../apps/web/components/shortlist.tsx) label live and fictional records, show provenance, unknown signals and public links. [Setup](../../README.md#opt-in-public-discovery) uses an explicit flag, independent keys and ignored local configuration. No applicant facts, credentials or private inference go to an external model.

## 3. Tests and verification

### Live sample

[Browser journey](../../apps/web/tests/e2e/openalex.spec.ts) passed in 2.9 minutes with one synthetic account and one ML query per country. All three completed with 202 admission, 12 events each, one W01, three W02, zero retries, zero model calls and a successful reload. Times use persisted admission and completion timestamps.

| Country | Raw hits | Screened | Displayed | Paper entries | OpenAlex calls | Credits | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Japan | 14 | 14 | 10 | 30 | 15 | 150 | 33.006 |
| China | 15 | 15 | 10 | 30 | 16 | 160 | 29.569 |
| South Korea | 14 | 13 | 10 | 28 | 14 | 140 | 26.716 |

The live run preceded the additional local balance checks and navigation changes. Those changes were exercised locally to conserve quota. The 88 entries count author-paper associations. The sample cannot establish unique global paper counts, search recall or faculty status. These are observed results with no minimum quota of leads.

| Published workflow | ID | Active version |
|---|---|---|
| [RasaiScholar RS-W01 — Professor Discovery](../../workflows/n8n/RS-W01.json) | HjQMQvk0XsvDeQZk | c8fbfb37-c5cc-4715-a615-2ce18f5b6140 |
| [RasaiScholar RS-W02 — Recent Publications](../../workflows/n8n/RS-W02.json) | nVPQV7i8FVLoXkM0 | f594449f-292b-454f-83dc-8b59161e4297 |

All 14 node configurations and both corrected SDK workflows validated. Pinned manual test IDs 1–2 used valid input and 3–4 exercised expiry. No pins remained. The published readbacks matched both inactive JSON copies after removing account bindings and paths. Six offline [export tests](../../workflows/n8n/exports.test.cjs) checked graph connections, auth slots, fixed destination, redaction, filters, wrong affiliation, duplicates, stale dates and provider failures. An isolated Cloud reimport would require another authorized target. No extra workflows were created.

Both production endpoints returned 403 to wrong keys and 400 to expired bodies. Two initial W01 requests failed freshness checks with local clock skew. A bounded same-origin HTTPS Date check corrected that without changing the host clock or widening the request window. A JP smoke test then returned five leads and four paper entries for two requested authors. Cloud retained no production execution payloads or retrievable execution IDs. The owner-reported dashboard delta, correlated responses, local counters and persisted UI results are the available evidence.

### Regression checks

| Command or check | Evidence |
|---|---|
| Disposable Supabase CLI migration up twice, list, advisors | All four versions applied, second application current, local and remote lists matched, no advisor findings on the loopback cluster |
| python -m pip check and scripts/profile_types.py --check | No broken requirements or contract drift |
| python -m pytest -q via scripts/phase2_stack.py pytest --advisors | 70 passed in 160.55 s after adding observed balance, price cap and HTTP boundary tests |
| node --test workflows/n8n/exports.test.cjs | 6 passed |
| npm run lint, npm run typecheck, npm test, npm run build | Lint and types clean, 2 unit tests and production build passed after navigation changes |
| Playwright offline via scripts/phase2_stack.py browser --advisors | Two initial research navigations fell back to sign-in at 1280 dark and 1440 light. Disabled speculative fetching of protected results and added one bounded read retry for network failure or 503. No retry on rejected credentials or rate limits. Six isolated read checks passed for recovery, persistent outage, unauthorized, forbidden and throttled responses. Full rerun with two workers passed 38/40 including all eight research cases. Two desktop CV journeys reached the original five-second degree assertion during the profile loading state. The test now waits for current revision 1 using the existing 15 s profile deadline before asserting the same saved text. Both reruns passed via browser --last-failed in 1.4 min on a new stack. All 40 offline cases passed across runs |
| Git, client and export checks | Exact private values, secret patterns, exclusions, ignored instance mapping and static assets checked. Zero exposures in 201 working files or 41 static assets |

[Isolated contracts](../../apps/api/tests/test_live_contract.py) cover malformed, stale, duplicate, oversized and mismatched responses, quota exhaustion, 403, 429, 503, short-lived correlations and header separation. Controlled transports with real local Auth and PostgreSQL tested two-owner denial, exact replay, same-owner cache, deletion, idle database during dispatch, lease recovery from a committed receipt, timeout retries, partial results and cancellation during I/O. [Fixture worker tests](../../apps/api/tests/test_research.py) also cover process restart and stale leases. Destructive failures and rate exhaustion were simulated locally.

### Visual evidence

Live checks used keyboard selection and Enter navigation, light and dark modes, no unexpected browser hosts, page exceptions, horizontal overflow or axe WCAG 2/2.1 A/AA findings in the sampled states. Automated checks do not replace manual assistive technology testing.

| View | 375 | 768 | 1280 | 1440 |
|---|---|---|---|---|
| Japan shortlist | [Light](screenshots/phase-4/JP-results-375.webp) | [Dark](screenshots/phase-4/JP-results-768.webp) | [Light](screenshots/phase-4/JP-results-1280.webp) | [Dark](screenshots/phase-4/JP-results-1440.webp) |
| Japan detail | [Light](screenshots/phase-4/JP-detail-375.webp) | [Dark](screenshots/phase-4/JP-detail-768.webp) | [Light](screenshots/phase-4/JP-detail-1280.webp) | [Dark](screenshots/phase-4/JP-detail-1440.webp) |

[Preferences](screenshots/phase-4/preferences.webp) · [timeline](screenshots/phase-4/timeline.webp) · [China detail](screenshots/phase-4/CN-detail-1280.webp) · [South Korea shortlist](screenshots/phase-4/KR-results-1280.webp)

## 4. Skills and MCP servers used

[Tool inventory](../tool-inventory.md) records PDF review, LangGraph, Python, FastAPI, Supabase, database, security, frontend, UI/UX and testing skills. Used Context7 for durable execution, n8n MCP for SDK, node and workflow management, official documentation, Supabase CLI for disposable databases and Playwright with Chrome and axe for browser verification. Billing was visible to the owner only.

## 5. Exit gate and cost

**PASS** for the Phase 4 retrieval gate. Additional spending **$0**. The owner observed 1,000 → 982 n8n executions, 12 days remaining and previously confirmed 11 January 2027 16:00 PKT expiry. The conservative ledger counts 24 attempts including four pinned tests and six rejected requests. Keep 300 in reserve. The later 520-execution plan fits. Stop and export by 10 January 11:00 UTC. OpenAlex reported 9,520 of 10,000 credits left after 48 keyed searches including smoke tests. Reset 07:36 UTC. See [accounting](../n8n-runbook.md). Recheck the dashboard and provider allowance before further use.

No W03, W04, Google authorization, email generation or drafts. No claim of verified contact, recruiting status or scholarship eligibility. Phase 5 requires separate approval.

## 6. Suggested commit message

`feat: connect bounded OpenAlex discovery and publications through n8n`

## 7. Dedicated Phase 5 prompt

~~~text
I approve RasaiScholar Phase 4. Proceed with Phase 5 only — Verification, ranking, scholarship routes and shortlist.

Read the full PRD v3.0, master prompt, applicable AGENTS.md, README, docs/phase-status.md, docs/phases/phase-4.md, n8n runbook, security, architecture, integration contracts, design, evaluation, traceability and development plan. Verify the Phase 4 gate, GitHub main SHA, local changes, installed skills and MCP capabilities. Apply LangGraph, Python backend, FastAPI, Supabase, database, production security, frontend, UI/UX and testing skills. Use official sources, Context7, n8n MCP and Playwright.

Before external activity recheck actual Cloud expiry, usage, OpenAlex balance, endpoint costs, source permissions and safe fetch controls. Preserve at least 30% and the existing 300-execution reserve, Phase 5 allocation and $0 spend. Last owner reading was 982 executions and 12 days with exact expiry previously reported as 11 January 2027 16:00 PKT. Export by 10 January 11:00 UTC. Use synthetic applicants and permitted public professional sources only.

I authorize creation, validation, bounded testing and publication of RasaiScholar RS-W03 for official source verification only, plus bounded use of the existing W01 and W02. Do not modify W01 or W02 without approval. Follow the complete MCP discovery, SDK, node validation, pin, live test and sanitized export protocol. Use only approved fixed sources. If safe fetch constraints cannot be enforced, keep that source unavailable and request approval before changing architecture.

Implement official identity and contact verification, alias and conflict handling, evidence-based research fit, separate funding, recruitment and eligibility signals, freshness, sourced scholarship seed routes for China, South Korea and Japan, shortlist filters, linked details and multi-selection. Block unverified or ineligible outreach. Preserve owner isolation, revision binding, job budgets, checkpoint recovery and earlier behavior. Keep remote calls outside database transactions. No W04, Gmail authorization, email generation, drafts, private cloud inference or Phase 6.

Verify actual end-to-end W03 evidence and audit claims against official pages. Test blocked sources, unknowns, stale pages, duplicate identities, grant versus vacancy, not accepting, missing contacts, selection bypass, cross-account access, cancellation, retries, replay, recovery and quota exhaustion. Run clean and repeated disposable migrations, pip check, pytest, contract drift, workflow tests, npm lint, typecheck, tests, production build, Playwright at 375/768/1280/1440, keyboard, accessibility, overflow, safe screenshots, secret, export and client bundle checks. Fix and retest. Record actual coverage, IDs, execution deltas, usage, cost and remaining time. Update architecture, traceability, inventory, runbook, phase status and docs/phases/phase-5.md. On PASS commit and push to GitHub, verify the remote SHA and provide the seven-part report with a dedicated Phase 6 prompt. Otherwise leave work local and provide remediation. Stop for my explicit approval.
~~~
