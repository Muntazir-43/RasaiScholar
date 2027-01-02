# Requirements traceability

## Final release map

This is the Phase 8 interpretation of PRD v3.0. The phase-specific tables below preserve historical decisions. [Release verification](phases/phase-8.md) covers the local stack. Real provider observations are dated and separate from controlled regression.

| ID | Delivered and checked | Evidence and limits |
|---|---|---|
| F01 | Landing, age, consent, Supabase sign-in/out, ownership and erasure | [Account browser tests](../apps/web/tests/e2e/profile.spec.ts), [security](security-and-privacy.md) |
| F02 | Bounded PDF proposal, correction, confirmation and immutable history | [Sample](demo/sample-cv.pdf), [gold PDFs](../apps/api/tests/test_quality.py), [manual recovery](demo/README.md) |
| F03 | One country, degree, topics, intake and funding, HTTP 202 and persistent status | [Job routes](../apps/api/rasaischolar/job_routes.py), [local workflow](../apps/web/tests/e2e/research.spec.ts) |
| F04 | W01 discovery and W03 verification. Fixed sites and conflict quarantine | [Live proof](phases/phase-7.md#live-synthetic-research). Limited official reach |
| F05 | W02 author and work checks, DOI, recency and abstract indicators | [Title audit](results.md#verification-reach-versus-precision). Disputed attribution blocks action |
| F06 | Deterministic scoring and distinct source, contact and opportunity labels | [40 cases](phases/phase-7-audit.md), [scoring](../apps/api/rasaischolar/ranking.py) |
| F07 | Six curated routes with checked dates, evidence and uncertainty | [Routes](../supabase/seed/routes-v1.json). No live positive funding denominator |
| F08 | One to five verified selections. Block stale, conflicting or unavailable contacts | [Selection tests](../apps/api/tests/test_verification.py), [browser cases](../apps/web/tests/e2e/evidence.spec.ts) |
| F09 | Grounded deterministic local composition and approval, checked edits | [Twelve synthetic messages](../tests/fixtures/outreach-quality.json). No remote generation claim |
| F10 | Separate OAuth and encrypted grants, W04 coordination, draft ID and duplicate guard | [Two testers and one self-draft](phases/phase-6.md#controlled-test-on-1-january-2027). Authorization consumed |
| F11 | Timeline, budgets, terminal states, activity, polling and history | [Research](../apps/web/tests/e2e/research.spec.ts) and [simulated drafts](../apps/web/tests/e2e/drafts.spec.ts) |
| F12 | Bounded retries, persisted checkpoints, clean setup, local tests and four recovery exports | [Runtime](runtime.md), [setup](setup.md), [recovery](recovery.md), [results](results.md) and [video](demo/rasaischolar.mp4) |
| F13, F14 | Deferred P1 | No tracking, reminders, additional providers, scheduled monitoring, Urdu help or admin console |

The local release explicitly excludes automatic sending, public deployment, live migration and any new authorization. See the [portfolio limitations](results.md) for coverage, small samples and unmeasured outcomes.

## Phase 6 verification map

| Scope | Implementation | Evidence |
|---|---|---|
| F08 selection, F09 personalization | [Review and immutable approval](../apps/api/rasaischolar/outbox.py), [local composition](../apps/api/rasaischolar/writing.py) | [Claim and selection tests](../apps/api/tests/test_drafts.py) |
| F10 Gmail, F11 status and duplicate prevention | [Identity, encryption and draft-only operation](../apps/api/rasaischolar/gmail.py), [guards](../supabase/migrations/20270101060700_draft_review.sql) | Owner, refresh, authorization, cancellation and uncertainty tests. [Two live accounts and one approved self-draft](phases/phase-6.md#controlled-test-on-1-january-2027) with provider ID storage and correct mailbox confirmed |
| W04 · coordination | [Client](../apps/api/rasaischolar/coordination.py) and [export](../workflows/n8n/RS-W04.json) | [Workflow tests](../workflows/n8n/coordination.test.cjs) and [runbook](n8n-runbook.md) |
| Review UX and privacy | [Workspace](../apps/web/components/draft-workspace.tsx) | [Four-width browser tests](../apps/web/tests/e2e/drafts.spec.ts) with intercepted synthetic responses. See [Phase 6 evidence](phases/phase-6.md) |

## Phase 5 verification

[Report and screenshots](phases/phase-5.md) · [ranking and selection tests](../apps/api/tests/test_verification.py) · [fetch and receipt tests](../apps/api/tests/test_official.py) · [W03 tests](../workflows/n8n/verification.test.cjs)

| Requirement | Implemented check | Scope |
|---|---|---|
| F04 ID-04, F05 PAPER-05 | Same author, institution and work, reviewed source, exact role and optional literal email, conflict quarantine | Four reviewed mappings. Other publication authors stay leads |
| F06 FIT-06 | Best recent title, objective and confirmed revision, deterministic 65/35 explanation, separate notice states | No admission prediction or automatic vacancy claims |
| F07 ROUTE-07 | [Six official routes](../supabase/seed/routes-v1.json), checked dates, method, eligibility, letters, deadline and expiry | Two per country. Individual eligibility unconfirmed |
| F08 SELECT-08 | [API](../apps/api/rasaischolar/job_routes.py) revalidates current revision, owner, stable match IDs, evidence and exclusions. Selection persists on the job | Up to five. No draft job created |
| GRAPH-18, LIMIT-15, REL-12, LIVE-19 | Conditional W03, independent quota, fenced receipts, owner cache and clean export | W04 deferred |
| UX-16, SAFE-17, AUDIT-20 | [Browser contracts](../apps/web/tests/e2e/evidence.spec.ts), [live journey](../apps/web/tests/e2e/openalex.spec.ts), source checks and secret scans | Small controlled sample. Release evaluation remains separate |

## Phase 4 public retrieval evidence

[Observed results and quota](phases/phase-4.md) · [contract and worker tests](../apps/api/tests/test_live_contract.py) · [export tests](../workflows/n8n/exports.test.cjs) · [live browser journey](../apps/web/tests/e2e/openalex.spec.ts)

| Requirement | Verified scope | Remaining work |
|---|---|---|
| F03 RUN-03, F11 ACT-11 | Explicit mode, current revision, persisted events, reload, country and owner checks | Broader evaluation |
| F04 ID-04, F05 PAPER-05 | Five institutions per country, same-authorship pairs, author and work deduplication, recent titles, dates, DOI or work link, access label, up to three per lead | Official identity, alias resolution and contacts |
| F06 FIT-06, GRAPH-18 | Live topic selection, bounded refinement and paper batches, provisional results with separate unknowns | Verified scoring and opportunity evidence |
| F12 REL-12, LIMIT-15, LIVE-19 | Two published workflows, validated exports, quota ledger, real Cloud path, cache, checkpoint recovery, cancellation and partial results | Isolated restore drill, later authorized integrations |
| SAFE-17, UX-16, AUDIT-20 | Synthetic profiles, public-only requests, no private inference, responsive views and real sample denominators | Formal quality and release audits |

## Phase 3 local evidence

[Report and screenshots](phases/phase-3.md) · [graph and owner tests](../apps/api/tests/test_research.py) · [browser journeys](../apps/web/tests/e2e/research.spec.ts) · [manual checks](phase-3-readiness.md)

| Requirement | Implemented and exercised locally | Open boundary |
|---|---|---|
| F03 · RUN-03 | CN, KR, JP preferences, exact current revision guard, 202 with status and immutable objective | Live discovery |
| F04, F05, F06 · GRAPH-18, FIT-06 | Direct, related and targeted paths, deduplication, recent papers, ranked ten-result limit, separate opportunity signals, fixture details | Real source quality, identity, publications, contact and route evidence |
| F11 · ACT-11 | Stored sequence, reload, stage, elapsed time, usage, error codes and history | Provider events |
| F12 · REL-12, LIMIT-15 | Single lease, checkpoint recovery, timeouts, partial results, inherited retry limits, cancellation, throttling and daily item reservations | Live provider bounds, actual trial balance and exports |
| F01–F03, F11 · SAFE-17 | Owner RLS, stale or unconfirmed revision rejection, pending deletion and cascading erasure | Hosted roles and deployment review |
| F08–F10 | Fixture outreach contract, blocked items, disconnected OAuth and isolated W04 correlation test | Real consent, drafting, approval, coordination and mailbox verification |
| UX-16 | Light and dark responsive checks, axe, keyboard selection and navigation | Real provider states |
| BASE-00, SAFE-17 · Provider configuration | [Offline check](../apps/api/rasaischolar/provider_check.py), [redaction and negative tests](../apps/api/tests/test_provider_check.py), owner-reported Google registration and approved callback, n8n credential metadata | No client secret or token in public fields. Configuration alone cannot prove access |
| LIVE-19, AUDIT-20 | [Readiness evidence](phase-3-readiness.md) and budget review. Live activity deliberately excluded from Phase 3 | Provider authentication, execution evidence, exports and evaluation denominators in later authorized phases |

The owner’s local PRD v3.0 and master prompt govern implementation. P0 and P1 denote priority. Phase numbers denote delivery sequence. Phase 7 rechecks every P0 row. Phase 8 verifies reproducibility. See phase reports for evidence and limits of delivered subsets.

[Phase 1.2 evidence](phases/phase-1-2.md) covers the approved landing and illustrative walkthrough. [Phase 2 evidence](phases/phase-2.md) covers real local Auth and profile operations. Phase 3 supersedes the research previews with persisted local fixtures. Gmail remains disabled.

| Phase 2 check | Evidence and scope |
|---|---|
| AUTH-01 · F01 | [Browser accounts and renewal](../apps/web/tests/e2e/profile.spec.ts), [session and deletion tests](../apps/api/tests/test_profile.py). Age and privacy attestations, private routes, local Supabase signup, sign-in and sign-out, active-session verification and hard deletion. Linked Gmail revocation belongs to Phase 6. |
| CV-02 · F02 | [Extraction and validation](../apps/api/rasaischolar/extraction.py) and the same two suites. Synthetic text PDF, all supported field groups, missing GPA, original scale, uncertainty, correction, replacement, manual fallback, explicit confirmation, persistence and immutable history. No inferred preferences. |
| SAFE-17 · F01–F02 | [RLS tests](../apps/api/tests/test_rls.py), two controlled Auth subjects, deletion fence, rejected foreign revision reads and writes, upload limits, synthetic injection and no raw document storage. [Admission guard](../apps/api/rasaischolar/store.py) rejects absent or stale revisions. The Phase 3 admission transaction now calls this guard. |
| UX-16 · F01–F02 | [Browser matrix](../apps/web/tests/e2e/foundation.spec.ts), keyboard, axe, 375/768/1280/1440 px, safe screenshots linked from the report. |

| ID / priority | Delivery phase | Screen / journey | Contract or tool | Module and records | Named acceptance check and required outcome |
|---|---|---|---|---|---|
| F01 / P0 | 1–2, 6 | Landing, Auth, Settings · 01–02 | Supabase Auth, /account, /account/consent | web auth, API identity, account | AUTH-01 · Navigate, register with 18+ and consent, sign in/out, protect routes and delete. Two owners isolated. Revoke linked grant |
| F02 / P0 | 2 | Onboarding, Profile · 03–04 | /profile/extract, /profile/confirm, /profile/revisions/{id} | parser, facts, profile_revision | CV-02 · Text PDF auto-fills all supported groups, correct and confirm. Reject invalid inputs recoverably, no invention or retention. Old snapshot unchanged |
| F03 / P0 | 3–4 | Discover, Overview, Run · 05–06 | /preferences, POST /runs, GET /runs/{id} | objectives, preferences, job, search_run | RUN-03 · Each country selectable, explicit degree/intake/topics/funding, reject unconfirmed owner, 202 plus ID and persisted terminal state |
| F04 / P0 | 3–5 | Activity, Shortlist, Detail · 06–07 | W01, W03, /runs/{id}/matches | graph, resolver, candidate, professor, affiliation, evidence | ID-04 · Screen ≤20, merge aliases safely, quarantine namesakes and conflicting affiliations, verify official contact or leave unavailable |
| F05 / P0 | 4–5 | Professor detail · 07 | W02, match detail | publications, paper, authorship | PAPER-05 · ≤3 recent works within three years. Exact author, real title, DOI or link, label abstract-only, reject mismatches |
| F06 / P0 | 3, 5 | Shortlist, Detail · 06–07 | match list and detail, W03 | scorer, match, match_evidence | FIT-06 · ≤10 deterministic ranked results with reasons, source links/dates and separate funding, hiring, eligibility and contact states. Fewer justified |
| F07 / P0 | 1, 5 | Route checklist in detail · 07 | W03, match detail routes | curator, route, match_route | ROUTE-07 · Audit 2–3 routes per country, eligibility, letter and intake terms, explicit unknown deadline, stale/unavailable labels |
| F08 / P0 | 5–6 | Shortlist, selection review · 07–08 | POST /outreach | policy, match, outreach, draft_item | SELECT-08 · Single/multiple explicit selections only. Unverified, incompatible, stale contact, wrong run or non-accepting cannot be drafted |
| F09 / P0 | 6 | Draft progress, correction · 08 | /outreach/{id}, generation/check tools | outreach graph, profile_revision, paper, evidence, draft_item | CLAIM-09 · Unique subject/body, verified work and experience, accurate recipient. Reject unsupported claims, regenerate once then block |
| F10 / P0 | 6 | Settings, Drafts, Open Gmail · 08–09 | /oauth/gmail/*, W04, users.drafts.create | connection vault, oauth_connection, operation, draft_item | MAIL-10 · Live controlled mailbox gets one draft and stored ID, repeat/uncertain request safe, second account isolated, no send or inbox access |
| F11 / P0 | 3–6 | Overview, History, activity, Drafts · 06–09 | /runs, /events under run, /outreach/{id} | status projection, job, step | ACT-11 · Reload and resume polling real stages, tool outcomes, duration, errors and budgets without sensitive traces |
| F12 / P0 | 1–8 | All flows and release materials | health/readiness, cancel/retry, W01–W04 exports | worker, operation, checkpoint, allowance, QA | REL-12 · Recover durable stages, cap retries, audit actual results, export downloadable sanitized JSON and reproduce demo from README |
| F13 / P1 | Deferred after P0 | Possible tracker | None in MVP | Future manual activity record | TRACK-13 · Future user-entered sent/replied state and follow-up reminder only. No automatic inference |
| F14 / P1 | Deferred after P0 | Help, admin, providers, discovery | None in MVP | Future localization, route admin, Outlook, scheduler | EXPAND-14 · Require separate approval and tests for Urdu help, full admin, Outlook and scheduled discovery |

Other P1 possibilities include richer scholarship filters, larger university coverage, more countries and disciplines. The 20–30 student pilot and response-rate tracking are deferred. Non-goals include mass or automated sending, scholarship submission automation, visa advice, admission predictions, native apps, payments, commercial rollout, unrestricted crawling and decorative RAG/vector infrastructure. A reviewed seed register replaces the prior full admin concept. No US-first or coaching-only v2 behavior.

## Phase 1 evidence

| Requirement | Foundation coverage | Evidence |
|---|---|---|
| F01 | Public landing, entry routes that explain account availability, responsive workspace preview, account and revision storage foundation | BASE-00 and UX-16 foundation checks in the [Phase 1 report](phases/phase-1.md). See AUTH-01 above for Phase 2 |
| F07 | Blank review template for country and route curation | [Seed review template](../supabase/seed/review-template.json). ROUTE-07 is scheduled for Phase 5 |
| F12 | Typed probe contracts, reproducible local dependencies and startup, migration and browser test harness | [Phase 1 report](phases/phase-1.md). REL-12 also requires later worker, integration and release evidence |

## Page-by-page coverage and cross-cutting gates

Phase 1.1 adds the themed, accessible UI previews for F01–F11. They demonstrate the future journey with synthetic data. The underlying acceptance checks and implementation phases remain as mapped above. [Phase 1.1 report and visual evidence](phases/phase-1-1.md).

| PRD page | Requirements and linked design | Gate |
|---|---|---|
| 1 | Two applicant personas, evidence-led discovery, manual send and portfolio mission in [architecture](architecture.md) | FIT-06, MAIL-10, REL-12 |
| 2 | Geography, route examples, priorities and exclusions above. Initial corpus and workload in [plan](development-plan.md) | ID-04, ROUTE-07, LIMIT-15 |
| 3 | Nine journey steps and ten screen groups in [UI strategy](ui-design-system.md) | UX-16 and full journey |
| 4 | Field treatment, replacement, consent, immutable history and manual path in [contracts](integration-contracts.md) | CV-02, SAFE-17 |
| 5 | Exact F01–F14 priority split above. No optional-source fabrication | All P0 before demo |
| 6 | Graph decisions, score, evidence classes and staleness in [architecture](architecture.md) | GRAPH-18, FIT-06 |
| 7 | Select, ground, generate, validate, save, review in [contracts](integration-contracts.md) | SELECT-08, CLAIM-09, MAIL-10 |
| 8 | Stack, asynchronous contracts and draft fallback in [decisions](decisions.md) | RUN-03, LIVE-19 |
| 9 | [ER model](data-model.md), RLS, [security and privacy](security-and-privacy.md), recovery, deletion | SAFE-17, REL-12 |
| 10 | Conditional $0, caps, account evidence and migration in [runbook](n8n-runbook.md) | LIMIT-15, LIVE-19 |
| 11 | Schedule in [plan](development-plan.md), sample sizes and metric definitions in [evaluation](evaluation.md) | AUDIT-20 |
| 12 | Six risks, release requirements, vendor references and open decisions in [decisions](decisions.md) | REL-12, AUDIT-20 |

Master sections 1–5 govern objective, architecture, tools and product behavior. Sections 6–7 add visual inspection and safety gates. Sections 8–11 govern phase isolation, verification, reports and explicit continuation. Record actual results against these rows in each phase report and link back here. Do not promote fixture results to live status.

## Phase 7 P0 verification

[Detailed test run and cohort evidence](phases/phase-7.md) · [case judgments](phases/phase-7-audit.md) · [security review](security-and-privacy.md#phase-7-review)

| Trace | Observation and evidence |
|---|---|
| F01 AUTH-01, F02 CV-02 | Local Supabase signup, sign-in, expiry and revocation, real bounded PyMuPDF, correction, missing fields, manual recovery, consent, immutable revisions and deletion. [Browser](../apps/web/tests/e2e/profile.spec.ts) and [ten PDFs](../apps/api/tests/test_quality.py) |
| F03 RUN-03, F11 ACT-11 | Live admissions used the confirmed revision. [Browser journey](../apps/web/tests/e2e/openalex.spec.ts) verified queued activity, persisted jobs, partial results, shortlist and reload. Recovery and deliberate faults tested separately on the disposable stack |
| F04 ID-04, F05 PAPER-05, F06 FIT-06 | Fixed source checks and independent DOI audit. Eleven registered sources. Evidence terms, duplicate prevention and conflict blocking. [Forty records](phases/phase-7-audit.md). Low unseen coverage remains a limitation |
| F07 ROUTE-07, F08 SELECT-08 | Six curated route checks, no positive opportunity claim, selection restricted to current evidence. Live KR selection persisted. [Negative cases](../apps/api/tests/test_verification.py) |
| F09 CLAIM-09, F10 MAIL-10 | Twelve checked local examples. [Draft controls and cleanup](../apps/api/tests/test_drafts.py). Two real disconnections confirmed. [Single authorized Gmail draft](phases/phase-6.md#controlled-test-on-1-january-2027) retained as live evidence. No second authorization |
| F12 REL-12, LIMIT-15, GRAPH-18 | Disposable migrations twice, worker failure and checkpoint tests, admission, budget and cancellation checks, ledger and trial stop. [Export recovery](../workflows/n8n/README.md) |
| UX-16, SAFE-17, LIVE-19, AUDIT-20 | Two-account denial, access and outbound policy tests, full responsive regression, live W01–W03 and retained W04 evidence. [Evaluation limits](evaluation.md#phase-7-measured-results--1-january-2027). Clean-checkout release rehearsal remains Phase 8 |
