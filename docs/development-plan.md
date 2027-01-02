# Gated development plan

Phase 8 closes the planned portfolio scope. [Release evidence](phases/phase-8.md) and [final status](phase-status.md) supersede the planning schedule below. There is no automatic next phase, public deployment or migration.

## Phase 5 capacity · 1 January 2027

The owner confirmed 1,000 remaining before the final three runs. The owner confirmed 15 used afterwards. Retain 300 of the 985 remaining. The 110 + 240 planned for Phases 6–7 fits with 335 spare if there is no competing activity. Reconfirm before use. Across both counter periods 24 of the Phase 5 allocation of 170 were attempted. Do not transfer unused capacity automatically. The OpenAlex response showed 9,060 credits. See [usage evidence](phases/phase-5.md#5-exit-gate-and-cost). The export and local stop deadline is now **9 January 2027 at 16:00 PKT**. This replaces all earlier cutoffs.

## Phase 4 capacity review · 31 December 2026

The owner dashboard moved from 1,000 to 982. The [ledger](n8n-runbook.md) counts 24 attempts under the 180 allocation. Keep the original reserve of 300. Even using 976 as a conservative attempt-based estimate leaves 676 usable. The existing later plan of 520 total fits, with at least 156 unallocated on that estimate. One observed single-topic job used four webhook calls. Larger cases can use up to sixteen with retries, so reforecast from actual batches before authorizing another phase.

The owner reports 12 days remaining and previously specified expiry at 16:00 PKT on 11 January 2027. Refresh the dashboard before new activity and complete exports by 11:00 UTC on 10 January. The current exports are already saved. No guarantee of a later trial or free hosted replacement. The final OpenAlex read reported 9,520 credits left before the 07:36 UTC daily reset. At 320 credits per worst-case job that covers 29 such jobs in isolation. Recheck account usage and account for other consumers. The stricter applicable budget always wins.

## Schedule under an already active trial

The [Phase 2 check](phases/phase-2.md) and [Phase 3 checks](phases/phase-3.md) consumed zero workflow executions. Follow the [manual checks](phase-3-readiness.md) before rescheduling. The read-only n8n tools exposed no expiry or remaining execution count. [Phase status](phase-status.md) records the active approval gate.

The PRD estimates 4–6 weeks for one developer. Its first two weeks assumed an unused trial. The owner confirmed the trial is active during Phase 0. The original schedule cannot be presumed to fit. No date, remaining execution count or fresh 14-day allowance is assumed.

**First scheduling action after approval** — record the Cloud console expiry including timezone, remaining executions E, actual concurrency, timeout and any other usage. At every phase record remaining hours and execution delta. Use [budget rules](n8n-runbook.md). Spend zero workflow executions on Phases 0–3. Keep local work independent of access expiry.

- Let T be verified expiry. Target sanitized exports after every workflow change and final backup by T minus 24 hours. Recalculate available integration hours after Phase 3 and each approval. Include human approval latency. If T is unknown, do not claim a feasible live schedule.
- If a shortened window is workable, allocate the remaining usable integration time approximately 30% / 20% / 20% / 30% to Phases 4–7. For example, ten usable days would give 3 / 2 / 2 / 3 days. This is an allocation, not a promise of completion. Keep critical security, two-account, live and audit gates unchanged. Run regression checks as each workflow lands.
- If capacity cannot cover the gates, preserve existing exports, finish only authorized independent work, report PARTIAL/BLOCKED where required and request a decision on local Community migration under applicable terms. No second trial, paid upgrade, unapproved parallel phases or replacement of live evidence by fixtures. Replan demo timing if needed.

### Capacity review at the Phase 3 gate

The owner reported **12 days remaining and 1,000 executions available** on 31 December 2026. No Phase 3 workflow runs were initiated. n8n MCP does not expose the plan meter. Refresh the figures before work starts and after each batch. The owner confirmed 11 January at 16:00 PKT (UTC+5). For the current December 2026 trial that is the upcoming 11 January 2027 at 11:00 UTC. The export deadline is **10 January 2027 at 11:00 UTC**. At 10:30 UTC on 31 December, that left 240 hours 30 minutes until the export cutoff. The precise timestamp controls over the rounded display. Nine days of work would leave 24 hours 30 minutes for approvals or delays. This is feasible only if the gates and owner approvals fit that window. No work in a later phase is authorized here.

- Protect 300 executions and plan for at most 700 normal executions. Use a nine-day work plan with the remaining usable time set aside for approval latency. Use the earlier of the planning cutoff and verified expiry minus 24 hours. A day spent awaiting approval consumes available time. Replan after any delay.
- Use the original job and retry limits. For budgeting, a complete research run may use up to 16 dispatches. A single outreach item may require up to three W04 attempts before any provider write. Scope fits the reported execution count under the following assumptions. Manual tests, failed executions, child calls and other usage must be reconciled against the actual meter.

| Future phase | Target workdays | Normal executions | Illustrative bounded workload |
|---|---:|---:|---|
| 4 | 2.5 | 180 | 18 runs × up to 7 discovery and paper batches, with 54 slots for retries and tests |
| 5 | 2 | 170 | 9 full runs × 16, with 26 for source and denial checks |
| 6 | 2 | 110 | 10 items × 3 coordination attempts over at least two dates, with 80 for failure cases and supporting tests |
| 7 | 2.5 | 240 | 10 full runs × 16 and 15 items × 3, with 35 for regression and demo |

These examples are ceilings for planning. The actual number of useful matches, eligible contacts and reviewed drafts remains unknown. Respect the per-owner five-item daily cap in Asia/Karachi across phase boundaries. Skip any batch whose worst case no longer fits. Never borrow from the reserve automatically.

**OpenAlex.** [Published request prices](https://help.openalex.org/access/example-costs/) are 1 credit for ordinary filters and 10 for keyword search. With reranking, extra paid features and additional pages disabled, budgeting all 32 allowed OpenAlex calls as keyword searches gives 320 credits per run. Eighteen such runs would use 5,760 credits. Compare that with the actual remaining daily budget, concurrent usage and any new-account pacing rule. The owner reported the full free allowance available and a daily reset at 07:36 UTC. A free key's published daily limit is 10,000 credits. The [account reset is individualized](https://help.openalex.org/api/authentication/). Check [usage](https://openalex.org/settings/usage) or the provider's free authenticated rate-limit endpoint with the approved credential before retrieval. Decline retrieval if current capacity cannot be bounded.

**Gemini.** Owner-reported `gemini-3.5-flash-lite` limits are 15 requests/minute, 250,000 tokens/minute and 500 requests/day. A single research run's planning cap of eight requests, 32,000 input and 6,000 output tokens fits these ceilings in isolation. Budget across all clients and honor both project and application limits. Verify current availability before any approved synthetic evaluation. No model, grounding or caching request was made. [Pricing](https://ai.google.dev/gemini-api/docs/pricing) · [Project limits](https://ai.google.dev/gemini-api/docs/rate-limits) · [Unpaid service terms](https://ai.google.dev/gemini-api/terms).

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
