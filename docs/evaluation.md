# Acceptance and evaluation protocol

[Final evaluation](results.md) reconciles original observations, repeat runs, the sampled audit and the one controlled Gmail write. The original protocol and historical results remain below for reproducibility. [Release regression](phases/phase-8.md).

## Mandatory Phase 7 follow-up

Evaluate the four-record verification limitation against independent audited author and institution pairs across all three countries. Report both coverage and precision, including blocked and obfuscated sources. Improve reviewed source coverage only after safe-access review. Measure and improve title-only ranking, especially the all-50 ML ties, using an independently annotated multi-topic sample. Preserve the distinction between relevance, identity, funding and actual openings. Compare revised rankings on held-out judgments without inflating unsupported scores.

For outreach, audit 10–15 distinct synthetic messages for entailment, factual claims, useful project-to-paper connections, excessive similarity and appropriate questions. Include difficult negatives and unsupported edits. Record privacy mode and provider usage separately. [Phase 6 evidence](phases/phase-6.md).

## Phase 5 two-topic audit

[Final live evidence](phases/phase-5.md#live-quality-and-coverage) covers one synthetic confirmed profile. Three completed jobs, no partials or failures. Of 40 screened, 30 were displayed. All 30 scores matched the formula and linked to returned titles. Four faculty claims and two professional contacts were supported by the four reviewed pages. No positive funding or recruiting claim. No accuracy ratio for funding is computable with zero positives. ML results tied at 50 even across subfields. The two NLP titles with specific clinical overlap scored 75 and the other eight scored 59. These checks establish traceability. The larger blinded relevance and identity audit remains for Phase 7.

## Phase 4 retrieval sample

[Three controlled live journeys](phases/phase-4.md) cover one ML query per country. All three completed. They screened 42 leads and displayed 30 author records with 88 paper entries. The denominator is displayed author-paper associations. No unique global paper count, faculty precision, recruitment status, country-wide recall or representative latency percentile follows from this small sample. Separate isolated contract failures and simulated lease loss from live provider responses.

Figures below are targets. See [F01–F14](requirements-traceability.md) for feature test names and [Phase 2](phases/phase-2.md) for controlled Auth, profile, isolation and UI results. Synthetic document scenarios verify supported inputs and recovery. They do not measure population-wide extraction accuracy. Every report must separate local deterministic, isolated fixture, live controlled and skipped cases.

## Test layers

| Check | Exercise | Expected observation |
|---|---|---|
| BASE-00 | Isolated dependencies, config errors, API lifespan, health and dependency readiness, ordered migration, seed validation and repeated apply | Clean setup works, no secret echoes, missing dependency yields safe 503, actual grants and RLS enforce owner policy |
| LIMIT-15 | Fake clock, 20/21 candidates, 10/11 matches, 3/4 papers, date boundary, 2/3 refinements and retries, 5/6 daily items, concurrency, 429/5xx, provider cap and expired trial | Stop before extra calls. Respect retry guidance, no paid fallback, explicit partial or actionable error. Checkpoint/retry does not reset counters |
| UX-16 | All affected screens and states at 375, 768, 1280 and 1440 px, keyboard, zoom, long content, empty/loading/error, reconnect and mobile back | [Visual gate](ui-design-system.md) passed by actual rendered inspection, safe evidence before/after, no clipped UI or false success |
| SAFE-17 | Two users and anonymous requests through API and SQL. Swap run, selection, revision, thread, callback state and mailbox. Revoke, delete and restart. Test expired JWT, CSRF, role leakage, upload boundary and content canaries | No foreign reads, writes, prompts, logged secrets or residual authorized jobs. Private deletion honors boundaries, no inbox access or send |
| GRAPH-18 | Enough evidence, weak first query then improved results, targeted missing identity, repeated strategy, false tool instruction, cancellation, lease loss and replay | Distinct persisted decisions and correct reducer counts. Denied tools never execute, committed stages reused, no duplicated write |
| LIVE-19 | Approved production webhooks and actual FastAPI path. Validate normal, malformed, missing auth, replay, blocked, stale, duplicate and timeout outcomes. Compare returned data with official URLs. Test W04 denial before write | Recorded workflow IDs, versions, status, safe traces, provider IDs retained privately, quota delta and sanitized reimportable exports |
| AUDIT-20 | Held-out review below plus release rehearsal from a clean checkout | Reproducible counts, uncertainty, spend and limitations. Required live evidence available before a public-facing demo |

Use pytest with FastAPI/httpx lifespan, Pydantic and OpenAPI contract checks, real PostgreSQL/RLS integration tests, UI components, ESLint, TypeScript, production build, Playwright and manual review. Inject failures only in controlled development environments. Include empty, encrypted, oversized, scanned, malformed and malicious PDFs, missing GPA and conflicting grade scale, malicious page text, blocked redirects, missing evidence, shifted expiry and unsupported model claims. Use deterministic fakes for provider denial, crash after write and unexpected responses. Test previously successful duplicate keys and parallel submissions. Never exercise send, even as a negative test. Inspect deny lists, exposed routes, tools, node inventory and captured outbound calls.

## Measurement protocol

Freeze anonymized case IDs, seed version, model/prompt version, configuration, environment and code revision. Split tuning cases from held-out assessment, cover both personas, all countries and varied computing subjects. Sample across score bands and unknown evidence. An independent human review should inspect cited pages and claims. Log disagreements and limitations if only one reviewer is available. Repeat changed rubric on the same held-out cases. Never treat the generator as the sole judge.

| Measure | Denominator and decision |
|---|---|
| CV | 10 synthetic profiles with reference fields. Report exact normalized matches / present facts, populated correct / populated, corrections / populated, null handling and failures by field group. Zero invented missing or invalid facts |
| Relevance | 30–50 sampled match records. Relevant means official work addresses the selected topic with a defensible connection to confirmed coursework, projects or research. Count supported relevant / all audited matches ≥75%. Report unavailable evidence, do not drop it |
| Identity | Among entries claimed verified, correct person, affiliation and official address / audited claimed-verified entries ≥95%. Report separate coverage and individual affiliation/contact denominators. Sample additional verified records if needed, disclose any shortfall |
| Evidence | Supported positive funding claims / all positive claims = 100%. Audit every curated route against current official source, 100% accurate. Check every sampled title and DOI/URL, zero fabricated titles |
| Outreach | 10–15 varied checked drafts. Record unique and grounded subject/body, 1–2 papers, accurate student claims, appropriate length and professional inquiry, errors, retries and review decisions. Separate generated, validated and provider-created totals. Zero wrong recipients, wrong mailboxes, duplicates or automatic sends. Report live subset separately. Spread requests across days within caps |
| Reliability | Predeclare test runs. Report completed, explicit partial, failed, cancelled and unresolved counts over all admitted runs. Target (completed + partial) / admitted ≥90%. Break out intentional fault/cancellation suite and clean cohort. Include timeouts and partial reasons |
| Performance and cost | Time from admission to persisted result and terminal, queue and per-tool durations, median, p95 where meaningful, maximum, calls, retries, tokens, execution deltas and actual out-of-pocket spend. Initial target <5 min, hard stop 15 min. Verify webhook deadlines and $0 target |

Check metric arithmetic on known counts before scoring. A zero denominator is unmeasured, never 100%. If coverage is inadequate, show counts and limitations and leave the affected gate unresolved. Record failing IDs, remediation and reruns. No removal of failed tests.

## Release demonstration

After P0 gates pass, demonstrate consent → supported CV auto-fill → correction → confirmation → research → sourced shortlist → eligible selection → authorized Gmail draft → user-controlled opening. Verify history, deletion, revocation, two accounts and no-send. Use only synthetic student data and controlled mailboxes, crop identifying details and exclude tokens. Document a demo video, screenshots, real vs fixture modes, README reproduction steps, workflow JSON and import instructions, evidence date, post-trial limitations and observed results.

## Phase 7 measured results · 1 January 2027

[Protocol and run breakdown](phases/phase-7.md) · [Forty decisions and faculty evidence](phases/phase-7-audit.md) · [Score-free reviewer worksheet](phases/phase-7-review.md) · [Public metadata audit](../scripts/audit_publications.py)

| Check | Observation | Interpretation |
|---|---|---|
| CV exact match | 95/95 populated facts, 15/15 expected blanks across 10 reference PDFs | Synthetic labeled formats only. Three initial failures fixed. No invented fields or corrections needed on final inputs |
| Topic relevance | Development KR ML 8/10. Held-out JP vision 8/10, CN software engineering 4/10 and KR NLP 10/10. Pooled 30/40 (75%). Held-out 22/30 (73.3%) | All displayed leads retained. An isolated topic word, correction or disputed authorship was insufficient. A transfer of the method counts even across application areas. No claim of multilingual or domain equivalence |
| Authority and reach | Initial 60 results, 7 faculty claims and 2 contacts. All 7/7 roles and 2/2 contacts supported. Zero claims among the 30 initially unseen. Three new official sources subsequently yielded three faculty and two contacts | 10/10 distinct roles and 4/4 claimed contacts after supplementation. Small, targeted sample. Do not generalize 100% precision or retrospectively credit the original runs |
| Publication existence | 142 author/work occurrences, 139 distinct DOIs. 129 literal normalized title matches in Crossref, 2 instances resolved with subtitle, 11 Crossref misses checked via DataCite. Zero invented titles found | Author attribution is separate. Five work associations disputed across two names. Reversed names and initials required separate review |
| Funding and routes | Zero positive openings or grant assertions in 60. Six of six official route records supported | Positive funding precision is unmeasured. Unknown eligibility stays unknown |
| Local composition | 12/12 passed checks with distinct questions, subjects and bodies. No provider writes | Project and one paper in each. Methods and tone checked separately from validation. No Gemini judge |
| Operations | 5/6 completed, 1/6 explicitly partial, 0 failures. Median 31.773 s, maximum 38.725 s | 100% completed or partial. Small cohort. Separate hostile-input, cancellation, replay and recovery tests |

### Limits of this review

The annotations come from the assistant's source review, separate from deterministic scoring. No independent human ratings or inter-rater agreement were obtained. The scorer did not supply the labels. See the worksheet to reproduce or challenge each one. Using only the unseen set would miss 75%. These are lead-level judgments, not proof that an author is a supervisor. Coauthorship can put one work in several rows. Replaying the same work after tuning measures regressions only.

In the original held-out set a title word scored a conference sponsorship study, a correction and an ambiguous author. Replay now rejects the latter two. The ethics paper still illustrates a false positive. Initial China cases without a cited anchor stayed in the denominator. Adding terms helped distinguish specific experience but did not solve cross-field attribution. The Phase 6 rule gave all 20 JP/KR ML rows 50, the revised replay yields 50, 66 and 83. A different distribution alone is no evidence of higher precision. Do not use these cases as an untouched future holdout.
