# Phase 7 — Full MVP QA, security and premium UX polish

## Predeclared evaluation · 1 January 2027

Baseline [76d70cc](https://github.com/Muntazir-43/RasaiScholar/commit/76d70ccd8762fb3e8e9598d4acc640a9d32d06a5). Phase 6 passed. Use the [original thresholds](../evaluation.md#measurement-protocol). No Gmail write permission. One active worker, 240 total n8n attempts at most including manual checks, preserve 300. Stop 9 January 11:00 UTC.

- Development set for source research and regression includes JP ML, CN NLP and KR ML. W01-only scouting is separate from end-to-end job counts. Compare against the original confirmed synthetic clinical NLP and materials ML profile.
- Freeze the rubric before the held-out searches. Run JP computer vision, CN software engineering and KR NLP with computing students interested in visual recognition, testing and multilingual language models respectively. Evaluate the full first ten returned in each held-out run, plus all ten in the KR ML development run. Report the two groups separately and pooled. Count unavailable or unsupported rows in each denominator. Inspect additional verified identities separately. A shared method must connect the paper and applicant. Incidental wording does not count. Check title and author attribution independently of ranking.
- Reliability cohort includes all six live admissions, even failures. Count deliberate fault injection, workflow probes and subsequent retries separately. No hidden removal or substitution. Preserve synthetic outputs for replay, excluding private fields and contacts.
- Ten synthetic PDFs with missing and invalid fields. Twelve synthetic outreach examples across topics and degree levels, scored for factual support, specificity, tone, repetition and length. Keep simulated recipient checks separate from the prior authorized self-test.

## Supplementary regression plan

After judging the original six, repeat the three previously unseen queries once on a fresh development stack. This verifies the final registry, scoring changes and UI through actual persistence. Keep the original labels, scores and denominators. These are now known cases. Report repeat failures, record churn and quota separately. Use one worker, three admissions maximum, no retries by Playwright and no Gmail capability.

## 1. Implemented

- Expanded W03 from four to eleven reviewed faculty profiles across Japan, China and Korea. Added degree restrictions. W02 returns bounded abstract terms. No new private data leaves the app.
- Kept a 65/35 fit formula, added local project and method evidence, corroboration across distinct papers, publication exclusions and author dispute blocking.
- Corrected impossible CV grade handling and preserved literal grade symbols. Improved the link from a student's project to a research question during deterministic composition.
- Made faculty coverage, selectable contacts, fit components, paper links and filter recovery clearer. Added one bounded retry for transient workspace reads.

## 2. Files and decisions

See [architecture](../architecture.md#phase-7-evidence-path), [source registry](../../apps/api/rasaischolar/official.json), [scoring](../../apps/api/rasaischolar/ranking.py), [composition](../../apps/api/rasaischolar/writing.py), [UI](../../apps/web/components/verified-shortlist.tsx), [contracts](../integration-contracts.md#phase-7-compatibility) and [P0 trace](../requirements-traceability.md#phase-7-p0-verification). No schema change. Cache namespaces changed to avoid reusing old evidence. Verification stays restricted to exact public tuples and policy-approved sources. Only W02 and W03 were republished. Preserved the previous one-use draft guard.

## 3. Tests and verification

### Live synthetic research

Windows, disposable Supabase Auth and PostgreSQL, production Next build, Chrome, FastAPI and one LangGraph worker through authenticated Cloud webhooks. The first three runs exercised persisted progress, reload and shortlist details. KR also exercised selection. The next three used separate confirmed profiles. See the [test](../../apps/web/tests/e2e/openalex.spec.ts). Each original run displayed ten authors. Time is persisted admission through terminal result.

| Set and topic | Screened | Terminal | Seconds | Dispatches | Credits | Papers with terms / total | Faculty / usable |
|---|---:|---|---:|---:|---:|---:|---:|
| Development JP ML | 14 | complete | 38.725 | 6 | 150 | 15/26 | 3 / 0 |
| Development CN NLP | 13 | partial, evidence gap | 35.685 | 5 | 140 | 15/18 | 1 / 0 |
| Development KR ML | 13 | complete | 36.095 | 6 | 140 | 18/26 | 3 / 2 |
| Unseen JP vision | 13 | complete | 23.973 | 4 | 140 | 20/26 | 0 / 0 |
| Unseen CN software engineering | 15 | complete | 27.860 | 4 | 160 | 22/25 | 0 / 0 |
| Unseen KR NLP | 14 | complete | 24.636 | 4 | 150 | 20/21 | 0 / 0 |

82 screened, 60 distinct leads, 110/142 paper occurrences with context. Five full (83.3%), one partial (16.7%), no failures, cancellations, timeouts, unresolved jobs, retries or cache hits. Six of six within five minutes. Median 31.773 s, nearest-rank p95 equals max 38.725 s on this small sample. Tool receipt stage median/max durations including overhead were W01 4.395/5.527 s (6), W02 6.786/7.442 s (18), W03 7.903/12.275 s (5 including local source reads). Excludes short reservation events. Queued events carry zero duration, so standalone queue latency cannot be inferred. Synthetic errors and intentional cancellation tests are separate.

**Original audit.** [Case decisions](phase-7-audit.md) and [score-free second-review worksheet](phase-7-review.md). One assistant review using independent DOI and official sources, no second human or model judge. Pooled 30/40 relevant including 8/10 development, 22/30 unseen. The unseen rate alone falls below 75%. Do not substitute the repaired results for the first observations. [Metric definitions, attribution checks and accuracy](../evaluation.md#phase-7-measured-results--1-january-2027). The China software engineering query was weakest. Of the original 60, 52 were authors only and one official source was unavailable. Restricted profiles, unavailable pages, obfuscated addresses and unsupported supervision do not authorize contact. The Fudan evidence supported MS supervision only. Current review windows are seven days.

**Supplementary verification.** Independent W03 probes after curation verified three previously unseen roles and two literal work addresses. Fresh end-to-end checks retained the same ten authors in each query. JP completed in 35.111 s with Tofael Ahamed verified and no email. CN was explicitly partial in 36.594 s with Tao Xie selectable and the disputed author blocked at zero. KR was partial in 39.219 s. Kyungmi Woo's source was unavailable despite earlier success. W03 returned a valid unavailable result. No inference or forced retry. Across the 30 repeat rows that gives **2 faculty and 1 selectable contact**, separate from the targeted probes. Across all nine admissions 6/9 complete, 3/9 partial, zero failures or cancellations. Median 35.685 s, maximum 39.219 s. No provider retries. No extra sample credit.

### Independent checks

- [Ten actual synthetic PDFs](../../apps/api/tests/test_quality.py). Initially 7/10 exact. An impossible grade, a zero scale and loss of a minus sign prompted fixes. Final normalized identity 15/15, education excluding grades 40/40, grade and scale 10/10, skills/projects/interests 30/30. Correct 95/95 populated, 0/95 corrections, all 15 missing or invalid slots empty. Manual correction, confirmation, hostile text, upload limits and fallback covered separately.
- [Independent DOI checks](../../scripts/audit_publications.py) against Crossref with DataCite or publisher follow-up. 142/142 supported titles, including a shared subtitle split confirmed by [PubMed](https://pubmed.ncbi.nlm.nih.gov/38913983/). Five associations contradicted publisher names for two authors. Held them out of scoring and outreach. Initials and reversed-name cases required source review. See the audit for exact paper links in the sampled set.
- [Six routes](../../supabase/seed/routes-v1.json) rechecked against their official links. HEC dual application and 5 January 2027 deadline, Zhejiang Type B closed 31 December 2026, GKS track choice, KAIST support conditions, Pakistan MEXT research call closed 26 May 2026 and university recommendation quotas. No personal eligibility forecast. All 60 funding states unknown. No positive live denominator. [Synthetic notice test](../../apps/api/tests/test_verification.py) requires source, intake, date and unique evidence.
- [Twelve synthetic outreach cases](../../tests/fixtures/outreach-quality.json) used one public paper per message, fictional recipients, six applications per degree goal and twelve different projects. All twelve grounded the project, skill, exact title, supervision and conditional funding request. All twelve used professional language and distinct questions, subjects and bodies. 145–166 words, no retries or validation failures on the final set. Method prompts included testing generalization across polymer families and preventing time leakage in forecasting. An earlier generic structure shared too much phrasing. Mean/max body trigram Jaccard fell from 0.315/0.595 to 0.258/0.488 across 66 pairs. Some structural repetition remains. These examples exercise local deterministic LangChain composition. Gemini evaluated **none** of these examples. Phase 6 used 159 tokens on separate synthetic topic planning only.
- [Security and deletion](../security-and-privacy.md#phase-7-review). Tested RLS, unauthorized and cross-account access, upload bounds, callback replay, CSRF, revocation failure then deletion of token and attempt rows, SSRF boundaries, source injection, privacy, retry fencing, no-send and duplicate guards. Both testers confirmed disconnect and removal from Google connections. The [Phase 6 controlled demonstration](phase-6.md#controlled-test-on-1-january-2027) remains the only live draft. 0/1 duplicate, 0/1 wrong mailbox. No Phase 7 Gmail write, no send, no guard reset.

### Regression evidence

| Command or check | Result |
|---|---|
| Disposable stack via `scripts/phase2_stack.py test` and `pytest` with local CLI and `--advisors` | Six migrations applied cleanly and repeated without drift. Advisors found no issues. CLI reported future deprecation |
| `python -m pip check`, `python scripts/profile_types.py --check` | No broken dependencies or type drift |
| `python -m pytest -q` | 122 initially, 129 passed in 331.07 s after final exclusions and conflict regression cases |
| Node export, verification and coordination tests | 12/12 passed |
| `npm run lint`, `npm run typecheck`, `npm test`, `npm run build` | All passed, 4/4 unit tests |
| Playwright Chrome | 48/48 uninterrupted in 8.7 min with two workers on the local stack. Synthetic UI data for external actions. Real research in a separate opt-in suite. Three final live regression cases passed in 3.5 min with zero Playwright retries |
| Git and bundles | Ignore rules verified for root environment, private paths, database, guard and caches. Known credential/path sentinels and token patterns checked against source and 42 static assets. No hits |

Phase 6 had two HTTP 503s at 1280 dark. The original responses lacked upstream attribution. Checked proxy forwarding and failure handling. [Read-only retry tests](../../apps/web/tests/unit/workspace-read.test.ts) cover a transient 503, a persistent 503, authorization and rate rejection, and non-replay of writes. One retry after 250 ms is limited to initial ordinary reads. The second failure remains visible. No 503, console error or retry diagnostic was observed in the clean full run. The original cause remains unproven.

### Visual inspection

Chrome keyboard controls, focus, contrast, responsive reflow, overflow and axe WCAG 2.0/2.1 A/AA checks. Automated checks do not establish full accessibility conformance. Live captures use synthetic accounts with professional contacts masked. The original images preserve pre-repair scores and explanations.

| Width | Original live | Local empty state |
|---|---|---|
| 375 | [Light results](screenshots/phase-7/live-JP-results-375.webp) | [Dark](screenshots/phase-7/shortlist-375-dark.webp) |
| 768 | [Dark detail](screenshots/phase-7/live-JP-detail-768.webp) | [Light](screenshots/phase-7/shortlist-768-light.webp) |
| 1280 | [Light results](screenshots/phase-7/live-JP-results-1280.webp) | [Dark](screenshots/phase-7/shortlist-1280-dark.webp) |
| 1440 | [Dark detail](screenshots/phase-7/live-JP-detail-1440.webp) | [Light](screenshots/phase-7/shortlist-1440-light.webp) |

[Original partial](screenshots/phase-7/live-CN-results-1280.webp) · [Selection](screenshots/phase-7/live-KR-results-1280.webp) · [Synthetic review](screenshots/phase-7/synthetic-review-1280.webp) · Repeat [Japan](screenshots/phase-7/held-out-JP.webp), [China](screenshots/phase-7/held-out-CN.webp), [Korea](screenshots/phase-7/held-out-KR.webp).

## 4. Skills and MCP servers

[Inventory](../tool-inventory.md#phase-7--1-january-2027) covers the engineering, security, evaluation, PDF and design skills. n8n MCP inspected, validated, tested, published and compared approved graphs. Context7 and official sources supported documentation review. Local Supabase CLI, Playwright and axe ran the regressions. Billing figures require dashboard confirmation.

## 5. Exit gate and cost

**PASS for the Phase 7 MVP gate on the declared 40-case audit.** All P0 flows have test or observed live evidence. No high-severity security or visual blocker identified. All four sanitized workflow copies captured before cutoff. The scoring audit used independent sources and a single reviewer, without an independent human replication. Pooled relevance is exactly at threshold. The previously unseen group is below it. No minimum coverage was inferred for verified contacts. Their very small denominator and intermittent source availability limit applicability. This is no guarantee of general discovery accuracy. Live positive funding precision remains unmeasured.

[Version IDs and metering](../n8n-runbook.md#phase-7-cloud-checkpoint). Owner confirmed 73/1,000 n8n executions used, 927 remaining and OpenAlex 85% after final checks. **52/240** internal attempts including three pinned cases. 136 provider reads, 1,360 credits, 8,500 remaining. No paid service activated. **$0** incremental spend. Preserve 300 executions. Stop live workflow calls 9 January 2027 16:00 PKT. No release work or migration started.

## 6. Suggested commit

`feat: improve research verification and ranking with Phase 7 QA evidence`

## 7. Continuation

Await explicit Phase 8 approval.

```text
I approve RasaiScholar Phase 7. Proceed with Phase 8 — Reproducible release and portfolio readiness ONLY.

Read the complete PRD, master prompt, applicable AGENTS.md, README, phase status, Phase 7 report, audit and review worksheet, architecture, contracts, security, evaluation, design, traceability and n8n runbook. Verify the Phase 7 exit gate, GitHub main SHA and working tree first. Use applicable installed skills, official documentation, Context7, Playwright and read-only n8n MCP where available.

Finalize setup, safe environment examples, architecture/sequence/ER diagrams, OAuth and test-user guidance, workflow recovery, evaluation evidence, demo script and safe screenshots, limitations and a factual CV-ready project description. Preserve the 30/40 pooled and 22/30 unseen results, sparse contact coverage, one-reviewer limitation and the difference between deterministic composition and Gemini. Verify a clean checkout, installs, migrations twice, advisors, startup, backend and browser tests, build, security checks, Git exclusions, exports and final PRD traceability.

Keep spending at $0 and preserve 300 executions. Stop Cloud workflow calls by 9 January 2027 at 16:00 PKT. Do not modify workflows, migrate, deploy, reconnect Google or write Gmail without separate explicit approval. Never reset the consumed guard or send email. Use prior approved integration evidence and label offline checks accurately.

Update the phase records. On full PASS commit, push and verify GitHub main. Otherwise keep changes local and provide remediation. Give the final seven-part report and stop.
```
