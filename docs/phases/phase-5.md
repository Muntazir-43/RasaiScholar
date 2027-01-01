# Phase 5 — Verification, ranking, scholarship routes and shortlist

**PASS · 1 January 2027** · [Phase 4 baseline](https://github.com/Muntazir-43/RasaiScholar/commit/f0c3a67712ef3bcd7492f67c4ff68ae0cdec747c) checked locally and on GitHub. Work started from a clean main branch.

## 1. Implemented

- The live graph verifies a bounded set of publication authors against official university pages. The shortlist distinguishes verified professors, publication authors, conflicts, stale and unavailable evidence.
- Each research score explains its strongest supporting title, topic and confirmed background. Grant, recruitment, funding and eligibility remain separate. No verified vacancy was found.
- Six [official scholarship routes](../../supabase/seed/routes-v1.json) show application methods, eligibility, letter guidance, source dates and known deadlines. Dates belong to the stated cycle. No assurance of a scholarship for the chosen intake.
- The responsive shortlist supports filtering, evidence inspection and durable selection of up to five eligible contacts. No live outreach, W04, Gmail authorization, generation or draft writes.

## 2. Files and decisions

- [Official fetcher](../../apps/api/rasaischolar/official.py) and [registry](../../apps/api/rasaischolar/official.json). The owner approved local fetching because Cloud HTTP configuration could not guarantee the connected peer and streaming size limit. Only reviewed HTTPS endpoints, public DNS and connected peer, validated TLS, robots checks, no redirects, bounded time, HTML and bytes. No arbitrary URLs. Pages with unreadable policies, failed TLS, ambiguous roles or missing evidence stay unavailable. Review the mappings again within seven days.
- [W03 adapter](../../apps/api/rasaischolar/verification.py), [live graph](../../apps/api/rasaischolar/live.py) and [worker](../../apps/api/rasaischolar/worker.py). No network inside database transactions. The worker reserves quota, sends only bounded public fields with opaque correlation IDs, checks results and uses fenced receipts on recovery. The raw page, session and applicant stay out of n8n. No model inference.
- [Ranking](../../apps/api/rasaischolar/ranking.py) uses the immutable confirmed profile. Score = round half up of 65% topic and 35% experience. A selected phrase in the title earns 50 for topic, rising to 75 for a direct interest phrase and a further shared term. Experience scores 0, 25, 50 or 75 for no overlap, academic field, skill or experience, or project or research respectively. Best recent title wins. Publication count gives no points. A zero is an unsupported lead. The current maximum of 75 reflects title-only evidence. This is a heuristic, with no inferred probability of admission.
- [Selection migration](../../supabase/migrations/20261231165724_verified_selection.sql), [owner API](../../apps/api/rasaischolar/job_routes.py) and [shortlist](../../apps/web/components/verified-shortlist.tsx). The server checks ownership, revision, eligible job state, topic support, current faculty status, distinct professional addresses and explicit exclusions on every replacement. Stale evidence loses contact and selection authority. Recheck at any future use.
- [Workflow recovery](../../workflows/n8n/README.md) and [operating record](../n8n-runbook.md) accompany the [inactive sanitized export](../../workflows/n8n/RS-W03.json). Rebind privately and revalidate before publishing a restored copy.

## 3. Tests and verification

Windows, Python virtual environment, disposable PostgreSQL, real local Supabase Auth, FastAPI and worker, production Next.js, Chrome. No shared database or private applicant.

| Check | Result | Scope |
|---|---|---|
| `python scripts/phase2_stack.py pytest --cli <local-cli> --advisors` | Five migrations applied in order, second apply up to date, no advisor issues. 95 passed in 208.82 s. | Local Auth, RLS, API and worker plus isolated fault injection |
| `python -m pip check`, `python scripts/profile_types.py --check` | Passed | Installed Python dependencies and generated contracts |
| `node --test workflows/n8n/exports.test.cjs workflows/n8n/verification.test.cjs` | 9 passed | Offline exported nodes, input limits, bindings and redaction |
| `npm run lint`, `npm run typecheck`, `npm test`, `npm run build` | Passed, 2 unit tests, 14 routes | Production web build, final test edits rechecked |
| `python scripts/phase2_stack.py browser --cli <local-cli> --advisors` | 44 passed in 8.9 minutes | Local stack, synthetic users. Four evidence cases intercept presentation responses for controlled data |
| `npm run test:e2e -- evidence.spec.ts --workers=1` | 4 passed | Safe screenshot rerun |
| `python scripts/phase2_stack.py serve --live --cli <local-cli> --advisors` and `npm run test:e2e -- openalex.spec.ts --workers=1` | 1 passed, 3 live jobs in 3.1 minutes | Explicit live opt-in with synthetic confirmed profile |
| Repository and bundle | No hits in tracked or staged files or 41 browser assets. No broken relative links or whitespace errors. | Local known-value and pattern scans, ignored secrets, relative links and whitespace |

The [verification suite](../../apps/api/tests/test_verification.py), [source tests](../../apps/api/tests/test_official.py) and [live contracts](../../apps/api/tests/test_live_contract.py) cover unknowns, alias collisions, grants versus vacancies, not accepting, stale evidence, blocked reads, unverified contacts, wrong owner or revision, repeated and forged selection, limits, cancellation, retries and recovery. Faults were injected locally. No unsafe destinations or forced outages were tested on live services.

### Workflow audit

| Workflow | ID | Published version | Evidence |
|---|---|---|---|
| RS-W01 Professor Discovery | HjQMQvk0XsvDeQZk | c8fbfb37-c5cc-4715-a615-2ce18f5b6140 | Read back unchanged |
| RS-W02 Recent Publications | nVPQV7i8FVLoXkM0 | f594449f-292b-454f-83dc-8b59161e4297 | Read back unchanged |
| RS-W03 Official Source Verification | QuivQ15XT080PyuA | 5fb34f3e-7789-43ba-919e-aa92dd1e22cd | Six node configurations passed. Corrected grouping and passed SDK validation before creation and publication |

Pinned valid, expired and conflicting cases 26–28 reported workflow success. Retention disabled, so this alone cannot verify response bodies. Production wrong-key probe returned 403. Missing and mismatched evidence returned unavailable and conflict. Readback showed no pinned data. Removing deployment bindings and private paths and setting inactive reproduced the checked-in export exactly.

### Live quality and coverage

The initial W01 pilots returned 13 China NLP, 13 Korea ML and 14 Japan ML candidates. These are discovery counts, separate from the final shortlist below. The final browser test clears the previous saved topic before switching, checks each job objective, recalculates each 65/35 score and requires a linked returned paper for every positive score.


| Query | Screened | Displayed | Paper entries | Supported | Verified | Selectable | Scores | Elapsed | OpenAlex credits |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| Japan ML | 14 | 10 | 23 | 10 | 1 | 0 | 10 × 50 | 39.863 s | 150 |
| China NLP | 13 | 10 | 20 | 10 | 1 | 0 | 2 × 75, 8 × 59 | 30.569 s | 140 |
| South Korea ML | 13 | 10 | 26 | 10 | 2 | 2 | 10 × 50 | 32.419 s | 140 |

Final regression on 1 January. All 3 completed, 0 partial, 0 failed. In each case the production browser reached FastAPI, the LangGraph worker, W01, three W02 batches, one W03 and the persisted shortlist after reload. Fourteen events per run. No retry, refinement, cache hit or model call. Korea screened 13 from 14 raw hits. Across the runs 40 authors were screened, 30 listed, 69 paper entries returned and 30 scores had linked support. No claim of 69 distinct papers. Four verified professors and two eligible contacts. The Korean selection was saved with the keyboard and persisted after reload. Japan and China had no selectable contacts.

The synthetic applicant confirmed computing, ML skills, materials and chemistry interests, and a clinical NLP project and interest. The two clinical NLP titles also matched the specific interest term “clinical”, producing a higher score than generic NLP matches. The broad ML phrase did little to separate subfields. For example, the copolymer and early recurrence papers tied despite their different application areas. Ties use evidence and stable IDs for display order and do not demonstrate relative superiority. Title support is not a human relevance judgment. These four pre-reviewed mappings and two topics cannot establish population accuracy, recall or the PRD evaluation targets. Re-evaluate against an independently audited sample in Phase 7.

Supporting IDs in display order, with the first paper linked in each row

- JP [W4404823970](https://openalex.org/W4404823970), W4412014213, W4404571357, W4413356114, W4396633327, W4413209494, W7116866630, W4409147844, W4403335332, W4408793232
- CN [W7167892328](https://openalex.org/W7167892328), W4414780862, W4399801878, W4400486570, W4402088743, W4403869681, W4413325586, W4404388980, W4413398856, W7125847188
- KR [W4407394502](https://openalex.org/W4407394502), W4402518893, W4405775385, W4410870176, W4391748485, W4403493448, W4400915195, W4391613073, W4411176417, W4401241647

### Claim audit

Reviewed public pages on 31 December 2026. Each mapping is specific to an OpenAlex author, institution and discovery work. The reviewed field and name order help distinguish researchers. A source-work link establishes publication association only.

| Official source | Discovery work | Claim allowed |
|---|---|---|
| [Keio chemistry](https://chem.keio.ac.jp/hatanaka-lab/hatanaka.html) | [W4404823970](https://openalex.org/W4404823970) | Miho Hatanaka, current professor. No literal address accepted |
| [Tsinghua electronic engineering](https://web.ee.tsinghua.edu.cn/wuji/en/) | [W4399801878](https://openalex.org/W4399801878) | Ji Wu, officially listed as Wu Ji, professor. Encoded address excluded |
| [KAIST chemical and biomolecular engineering](https://cbe.kaist.ac.kr/boards/view/faculty/5/1/) | [W4402518893](https://openalex.org/W4402518893) | Jihan Kim, professor. Explicit institutional address |
| [Seoul National University materials science](https://mse.snu.ac.kr/lee-tae-woo/) | [W4407394502](https://openalex.org/W4407394502) | Tae-Woo Lee, professor. Explicit institutional address |

An address on the reviewed page establishes public professional attribution only. No deliverability test. None of the four supplied an approved dated notice establishing an opening for this intake. The notice registry is empty. Unknowns remain unknown. Of eight candidates reviewed for source access and content, four stayed out for unavailable policy, TLS rejection, empty content or insufficient role evidence. Never bypass these restrictions.

Reviewed the two CSC routes, GKS and KAIST funding, and both MEXT routes against the six publisher links in the seed. Preserve expired calls and missing deadlines explicitly. A university-specific scholarship does not imply a vacancy or appear as a different institution’s programme.

### Visual evidence

Space toggles enabled selections, Enter opens evidence and expands scholarship details. Checked keyboard clearing, filtered results, disabled entries, light and dark modes, axe WCAG 2.0/2.1 A and AA rules and document width. Automated checks do not certify full accessibility. Only synthetic identities were used. Live professional addresses are masked.

| Width | Synthetic selection | Synthetic detail | Live sample |
|---|---|---|---|
| 375 | [List](screenshots/phase-5/synthetic-ranked-375.webp) | [Source](screenshots/phase-5/synthetic-source-375.webp) | [Japan](screenshots/phase-5/live-JP-results-375.webp) |
| 768 | [List](screenshots/phase-5/synthetic-ranked-768.webp) | [Source](screenshots/phase-5/synthetic-source-768.webp) | [Japan](screenshots/phase-5/live-JP-detail-768.webp) |
| 1280 | [List](screenshots/phase-5/synthetic-ranked-1280.webp) | [Source](screenshots/phase-5/synthetic-source-1280.webp) | [China](screenshots/phase-5/live-CN-results-1280.webp) · [South Korea](screenshots/phase-5/live-KR-detail-1280.webp) |
| 1440 | [List](screenshots/phase-5/synthetic-ranked-1440.webp) | [Source](screenshots/phase-5/synthetic-source-1440.webp) | Japan checked in browser |

## 4. Skills and MCP servers used

[Tool inventory](../tool-inventory.md) records the 11 applied skills, n8n MCP discovery and workflow operations, Context7 LangGraph guidance, official sources, Supabase CLI, Playwright and axe. n8n MCP cannot inspect billing, configure Cloud network enforcement or create credentials. The owner supplied dashboard readings and bound a separate Header Auth credential. No Gmail, LLM or paid service used.

## 5. Exit gate and cost

**PASS** · Actual W03 path verified. Bounded coverage, two selectable contacts and low ML score separation are documented limitations. No outreach has been authorized.

Phase 5 used 21 production attempts and three pinned tests, **24 of 170** when counting every attempt. That leaves 146 within this phase, with no carryover assumed. The ignored quota ledger records six pilot/probe reservations on 31 December and 15 final calls on 1 January between 05:56:49 and 05:59:06 UTC. Across both days W01 had six attempts, W02 nine and W03 six plus the three manual cases. The final browser runs reserved eight official requests for four policy/page pairs. A metadata search found no retained execution records for these calls. Production IDs and exact per-attempt billing are unavailable.

The owner reported 982 n8n executions before testing, then a new-period 0 used out of 1,000, 11 days left and 95% free OpenAlex before the final regression. The counter change prevents subtracting across the two readings. After the final regression the owner confirmed 15 of 1,000 executions used, 985 remaining, 11 days left and 91% OpenAlex remaining. The n8n delta agrees with 15 dispatches. Preserve 300, the 9 January 2027 16:00 PKT export and local stop deadline, and the owner-confirmed 11 January 16:00 PKT expiry. Recheck the dashboard before further use.

OpenAlex observed 46 keyword searches at 10 credits each. The pilots used 30 and the final sample used 430. The header went from the Phase 4 reading of 9,520 to 9,490 before the final regression and **9,060 credits** after it. The owner reported a 07:36 UTC daily reset. No provider upgrade, inference, Gmail or other mandatory spend. **$0**.

## 6. Suggested commit message

`feat: verify faculty evidence and rank selectable research leads`

## 7. Dedicated Phase 6 prompt

```text
I approve RasaiScholar Phase 5. Proceed with Phase 6 only — Personalized outreach and Gmail drafts.

Read the complete PRD v3.0, master prompt, applicable AGENTS.md, README, docs/phase-status.md, docs/phases/phase-5.md, docs/phase-3-readiness.md, docs/n8n-runbook.md, architecture, security, data, contracts, evaluation, design and planning documents. Verify the Phase 5 gate, GitHub main SHA and clean local state. Inspect installed skills and MCP tools. Use the relevant LangGraph, Python backend, FastAPI, Supabase, database, production security, frontend, UI/UX, evaluation and testing skills. Use n8n MCP, official Google and Gemini documentation, Context7 and Playwright.

Recheck n8n trial, OpenAlex and model limits, Google Testing status, scopes and both controlled users. Maintain the 300-execution reserve, 30% minimum, Phase 6 allocation and $0 spend. The last exact expiry is 11 January 2027 16:00 PKT and the owner set the export deadline at 9 January 16:00 PKT. Stop live work if safe capacity cannot be confirmed.

I authorize creation, validation, bounded testing and publication of RS-W04 draft coordination only and bounded use of the existing W01–W03. Do not change W01–W03 without approval. Follow the complete MCP SDK, node validation, pinned testing, production verification, sanitized export and rollback protocol. Preserve the approved FastAPI OAuth and outbound HTTPS W04 decision. Use only opaque, short-lived, single-use coordination data. Keep Gmail tokens and private content out of n8n and unpaid inference.

Implement per-user Gmail OAuth with PKCE, nonce, state and account binding, encrypted versioned grants, revocation, disconnect and deletion. Revalidate consent, exact current revision, explicit saved selection and fresh source-backed professional addresses server-side. Enforce five distinct draft items per user per Pakistan calendar day, reservations, idempotency, cancellation, duplicate prevention and ambiguous-result recovery. Generate distinct grounded messages, check every claim, require review and explicit approval, and block unsupported content. Persist real draft IDs and show correct-account Open Gmail controls. No automatic sending, send capability or shared mailbox.

Use only authorized synthetic test identities and a controlled test recipient. Obtain separate explicit authorization for the controlled real draft test before a Gmail write. Never send any message. Verify both account boundaries, stale and revoked grants, wrong mailbox, fabricated claims, quota exhaustion, replay, failures, duplicates and no-send behavior. Exercise the final real W04 coordination and correct-user Gmail draft path within authorization.

Run clean and repeated disposable migrations, pip check, pytest, contract drift and workflow tests, npm lint, typecheck, unit tests, production build, Playwright at 375/768/1280/1440, keyboard, accessibility, layout, redaction and secret checks. Update architecture, security, traceability, tool inventory, workflow runbook, phase status and docs/phases/phase-6.md with actual evidence, cost and counters. On PASS commit and push to GitHub, verify the remote SHA and give the seven-part report with a dedicated Phase 7 prompt. Otherwise keep changes local and provide remediation. Stop before Phase 7 and wait for explicit approval.
```
