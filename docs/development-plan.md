# Gated development plan

## Schedule under an already active trial

The [Phase 2 check](phases/phase-2.md) consumed zero workflow executions. The read-only n8n tools exposed no expiry or remaining execution count. [Phase status](phase-status.md) records the active approval gate.

The PRD estimates 4–6 weeks for one developer. Its first two weeks assumed an unused trial. The owner confirmed the trial is active during Phase 0. The original schedule cannot be presumed to fit. No date, remaining execution count or fresh 14-day allowance is assumed.

**First scheduling action after approval** — record the Cloud console expiry including timezone, remaining executions E, actual concurrency, timeout and any other usage. At every phase record remaining hours and execution delta. Use [budget rules](n8n-runbook.md). Spend zero workflow executions on Phases 0–3. Keep local work independent of access expiry.

- Let T be verified expiry. Target sanitized exports after every workflow change and final backup by T minus 24 hours. Recalculate available integration hours after Phase 3 and each approval. Include human approval latency. If T is unknown, do not claim a feasible live schedule.
- If a shortened window is workable, allocate the remaining usable integration time approximately 30% / 20% / 20% / 30% to Phases 4–7. For example, ten usable days would give 3 / 2 / 2 / 3 days. This is an allocation, not a promise of completion. Keep critical security, two-account, live and audit gates unchanged. Run regression checks as each workflow lands.
- If capacity cannot cover the gates, preserve existing exports, finish only authorized independent work, report PARTIAL/BLOCKED where required and request a decision on local Community migration under applicable terms. No second trial, paid upgrade, unapproved parallel phases or replacement of live evidence by fixtures. Replan demo timing if needed.

## Phase checklist

Each row depends on explicit approval and observed exit evidence of the previous row. Baseline days below describe the master's sequence. Use the active-trial adjustment above. PRD p. 11 groups verification and Gmail on days 5–9 and QA from day 10. Target first controlled draft by day 9 where feasible, begin combined regression by day 10, then the dedicated QA gate. The master's finer boundaries control authorization.

| Phase and baseline | Authorized work after approval | Evidence required to stop successfully |
|---|---|---|
| 0 · Planning | Read all sources, inspect environment, read-only n8n, architecture, safety, contracts, design, schedule and traceability | [Phase 0 evidence](phases/phase-0.md), decision points visible, no application implementation. Await approval |
| 1 · Foundation, week 1 | Next.js, FastAPI, shared primitives, landing and shell, config validation, environment examples, exclusions, versioned foundation migration and RLS, synthetic fixtures, scripts and developer setup. Create seed templates, flag unverified rows | Both processes start, health and readiness observed, authorized migration and RLS test, lint/typecheck/build and tests pass, four-width visual review with corrections, no secrets |
| 1.1 · UI/UX redesign | Refine all Foundation pages, design tokens, themes and the interactive workspace preview. Keep preview data local and synthetic | Reference review, before-and-after captures, both themes at four widths, keyboard and overlay checks, backend regression, and explicit visual approval before Phase 2 |
| 1.2 · Landing page and motion | Public hero, synthetic tour, feature comparison, destinations, theme tokens and authorized GitHub publication | Browser, axe, motion and performance review, backend regression, verified push, explicit visual approval |
| 2 · Accounts and CV, weeks 1–2 | Real Supabase registration, consent, authentication, owner policies, extraction, manual recovery, revisions, settings and erasure. Add profile tables and endpoints | AUTH-01, CV-02, SAFE-17 on two accounts. Browser upload, correct, replace, confirm, reload, delete, unconfirmed-run rejection and privacy checks |
| 3 · Agent and jobs, week 2 | Typed models and tools, graph branches, persistent worker, checkpoints, research API, outreach contract, discovery, polling, fixture results. Isolate mock n8n transport to contract tests. Fixture UI uses labeled local data and no writes to Gmail | RUN-03, ACT-11, GRAPH-18, LIMIT-15, recovery and schema tests. Verify DB, OpenAlex access, free model eligibility, source policy, two OAuth testers, local redirect and W04 feasibility. Reforecast trial and seek explicit live authorization |
| 4 · Discovery, trial days 1–4 | Build W01 and W02 via n8n MCP. Configure credentials safely, validate, test, intentionally publish when approved. Wire real OpenAlex through graph, DB and UI | ID-04 and PAPER-05 retrieval subset, LIVE-19 actual path. Report country/query coverage, quotas, sanitized exports and observed IDs |
| 5 · Verification, days 5–7 | Build W03 via MCP, verify official sources, import reviewed routes, score, rank, filter, show details and allow explicit selection | ID-04, FIT-06, ROUTE-07, SELECT-08 and LIVE-19. Negative tests for unavailable pages, grants, conflicts, stale and unverified. Browser views, source audit, export and counters |
| 6 · Gmail, days 8–10 | Per-user OAuth, encrypted grants, grounded generation, checker, quota and idempotency, W04 via MCP, draft UI | Explicit test approval before real draft. CLAIM-09, MAIL-10, LIVE-19 with real saved ID, correct account, revocation, replay and duplicate failures. No send. Export and reconcile |
| 7 · QA, days 11–14 | All-P0 regression, security, privacy, UX correction and audits. Revalidate live integrations, save sanitized demo evidence and all workflow versions before expiry | All applicable checks in [evaluation](evaluation.md), actual denominators and cost, no unresolved high-severity issue, complete approved live journey. Mark partial if any required proof missing |
| 8 · Release, weeks 5–6 | README, sample profiles, environment/setup, diagrams, workflow and credential guide, limitations, results, safe screenshots and demo video, factual CV summary. Optional approved migration only | Clean checkout startup, migrations, builds, import and supported demo reproduced. Confirm restrictions, exclusions, no secrets and final traceability. No push or public deployment. Stop |

### Source preparation

Create a versioned developer-maintained register. These are **research leads only**. No domain, supervisor role, award, deadline or eligibility is verified by inclusion.

| Destination | First five institutions to investigate | Route leads to verify against current official calls |
|---|---|---|
| China | Tsinghua, Peking, Zhejiang, Shanghai Jiao Tong, USTC | CSC and institutional awards, then documented lab funding |
| South Korea | KAIST, POSTECH, Seoul National, Korea University, Yonsei | GKS and university awards, then documented assistantships |
| Japan | University of Tokyo, Kyoto, Osaka, Tohoku, Kyushu | MEXT embassy and university routes with distinct letter rules, then university awards |

Start within 5–10 institutions and 2–3 routes per country. Check names and aliases against official directories and OpenAlex. Record canonical domains, exact reviewed paths, public access and reuse policy, date, reviewer, version and evidence. Verify degree, intake, nationality, international terms, funding type, application method, letter requirement and deadline with source timezone. Use null for unverified deadline. Independently review before publishing to students. Refresh on change, expiry or after 30 days. Suppress unverifiable records, preserve unknowns and report coverage. Additional APIs require feasibility and approval.

### Safe setup responsibilities

1. Phase 1 needs a disposable local Supabase runtime or explicitly authorized isolated development project. Verify tools and install only when authorized. No production migration or automatic reset. No Git remote assumed.
2. Before live work verify account balances, a free OpenAlex key with no paid fallback, allowed sources, model developer eligibility and local inference feasibility. Establish controlled synthetic accounts. Separate Google test project, Gmail API enabled, consent screen in testing, two registered accounts, exact browser redirect, restricted backend secrets and encryption key. Delay real grants until needed.
3. Use platform credential stores or ignored local settings. Never paste secrets into prompts. Reserve separate webhook credentials. Confirm publishing scope, expiry and intentional live tests. No public ingress by default. A real mailbox write needs explicit test approval.
4. Every phase rereads both originals, applicable AGENTS.md, status, architecture, plan and previous report, inspects changes and tools, verifies prior gate and quotas, states scope, then implements only authorized work. Fix and rerun failures. Update traceability, decisions, status, inventory and phase evidence with commands, counts, screenshots, findings, costs and blockers. End with the seven-part report, suggested commit and standalone next prompt only on PASS. Otherwise supply remediation and stop.
