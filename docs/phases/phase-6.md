# Phase 6 — Personalized outreach and Gmail drafts

**PASS · 1 January 2027**. Started from the clean [approved Phase 5 commit](https://github.com/Muntazir-43/RasaiScholar/commit/e5a439006837c511cf074a0c489d89a02928359c) verified on GitHub main. Phase 7 remains unauthorized.

## 1. Implemented

- Separate Google consent with state, S256 PKCE, signed OpenID identity, nonce, account binding, encrypted refresh grants and disconnect. The test target is the signed-in tester’s verified mailbox.
- Local composition uses a confirmed revision, selected professor, paper and relevant background. It asks about supervision and funding without assuming a vacancy. No attachments or sending.
- The protected workspace offers guided editing, one regeneration, manual approval, activity, cancellation and opening Gmail. Editing resets approval.
- A leased worker coordinates one opaque item with W04, consumes approval once and persists a successful Gmail provider ID. Uncertain writes require manual reconciliation.

## 2. Files and decisions

[API and OAuth](../../apps/api/rasaischolar/gmail.py) · [checked writing](../../apps/api/rasaischolar/writing.py) · [review and write guard](../../apps/api/rasaischolar/outbox.py) · [W04 client](../../apps/api/rasaischolar/coordination.py) · [migration](../../supabase/migrations/20270101060700_draft_review.sql) · [workspace](../../apps/web/components/draft-workspace.tsx) · [export](../../workflows/n8n/RS-W04.json).

Local mode is intentionally constrained. It uses a LangGraph sequence and LangChain runnables, confirmed facts and title-specific questions. It is not an unconstrained generative model. Free text altering a checked proposition is blocked. Subject alternatives, spacing and closing changes can pass. One fresh version is available per saved review. For the controlled test only, the recipient is explicitly replaced with the connected tester before constructing the MIME message. Production addresses were never authorized for testing.

Account and revision locks protect admission. Five reservations per Asia/Karachi day include cancelled and uncertain items. Repeated request keys return the original job when the digest matches. Another active job for the same professor and revision is blocked. A cancelled or refused pre-write guard may be released. No automatic provider retries. Network calls run outside database transactions. The disposable stack injects the versioned encryption key only into API and worker processes. See [security](../security-and-privacy.md) and [contracts](../integration-contracts.md).

## 3. Tests and verification

| Check | Result | Scope |
|---|---|---|
| Six migrations, repeated apply and advisors | Applied in order, up to date, no issues | Disposable Supabase Auth and PostgreSQL. Corrected constraint lookup after two failing applies |
| Python dependencies and contract drift | pip install with hashes, pip check and scripts/profile_types.py --check passed | Project venv |
| python -m pytest -q via scripts/phase2_stack.py pytest --cli LOCAL_CLI --advisors | 110 passed in 279.04 seconds | Real local owners, isolated Google and workflow doubles |
| Workflow export tests | 12 passed including three new W04 cases | Node tests of sanitized JSON |
| npm run lint, npm run typecheck, npm test, npm run build | Passed, 2 unit tests, 14 static pages | Corrected duplicate validation keys, production Next build |
| Playwright Chrome and axe | 48 of 48 cases passed across runs including four signed-in review tests. First run 36 passed. After fixes 11 of 12 reruns passed. One 1280 px dark case reported two HTTP 503s and passed alone with one worker. The source of those two responses remains undetermined. | Controlled UI responses, keyboard, approval reset, regeneration, overflow and WCAG 2.0/2.1 A/AA automation |
| Google and Gemini offline checks | Six configuration checks passed | No provider operation implied |
| git diff --check, ignore rules and browser assets | Passed. 246 repository files, 42 static assets, zero matches or broken documentation links | Known local secrets and pattern scanning |
| Real controlled Gmail exercise | Two distinct Gmail testers connected. One approval consumed and one matching provider ID stored. The owner verified exactly one unsent self-draft and no corresponding second-account item. | One separately authorized self-addressed draft maximum |

The browser suite used `npm run test:e2e` with local authentication and Chrome at 375, 768, 1280 and 1440 px. The first failures exposed a preview link entering the private workspace, stale workspace expectations and slow image and sign-out waits. Corrected the preview destination and tests, rebuilt and reran failed cases with `--last-failed`. No assertions suppress HTTP errors. This is a cumulative pass, with no claim of a single uninterrupted green run.

Two MIME tests initially failed when the message encoding lost Base64 padding. Preserving padding lets strict decoders reconstruct the original single-recipient message. Signed test identities exercise issuer, nonce, audience, authorized party, expiry and email verification. Test transport failures include revocation, incorrect owner, forged content, stale approval, retries, cancellation, timeouts and crash recovery. [Automated cases](../../apps/api/tests/test_drafts.py).

### Controlled test on 1 January 2027

The first disposable session ended after consent only. No draft was created. The replacement session used a new database and encryption key. The owner connected two distinct Google testers in separate browser sessions. In the first account the owner confirmed the synthetic profile, completed live discovery, selected one eligible professor and verified the review and connected-mailbox-only banner. The recipient override was visible before approval.

The audit recorded two connections, one review and one reservation. The worker completed W04 coordination, consumed one approval and stored one Gmail draft ID. One saved row matched both the owner and connection version. The one-use local guard is claimed. Preserve it. The Gmail ID and OAuth material are not part of this report. The disposable database retains the ID only for the life of the stack.

Open Gmail opened the intended mailbox. The owner verified one new self-addressed unsent draft and no corresponding Gmail draft or RasaiScholar activity for the other tester. Nothing was sent. When the accounts disconnected, active mailbox bindings dropped from two to one to zero. The provider ID count stayed at one. The disposable server and web process exited cleanly. The counter measures active grants, so it alone does not attest to Google's remote revocation status. Confirm removal in Google connections if any disconnect reported a pending revocation. This live result covers a single approved self-draft. It does not test writing to a faculty address, multi-item live batches or real provider fault injection. Offline tests cover the failure cases. Google’s compose scope is broader than the application, which implements only draft creation.

### Workflow validation

[W04](../n8n-runbook.md) WjXcluPmdN0Nf105, active version a8af8a3e-5340-4759-a528-b4ca9b4598ae. All six nodes and SDK wiring validated. An initial automatic W01 credential assignment on the inactive trigger was corrected before testing. Dedicated W04 binding verified by readback. Pinned examples 46, 47 and 48 returned execution success. No retained payload available. Four production probes with opaque synthetic identifiers observed wrong key 403, expired request 400, missing approval 400 and valid correlated response 200. Workflow success cannot confirm Gmail creation. W01–W03 unchanged.

### Synthetic visual evidence

No Gmail credentials, private drafts, authorization URLs or real mailbox screenshots. Only intercepted synthetic presentation data is shown.

| Width | Checked copy | Simulated status |
|---|---|---|
| 375 | [Review](screenshots/phase-6/synthetic-review-375.webp) | [Activity](screenshots/phase-6/synthetic-status-375.webp) |
| 768 | [Review](screenshots/phase-6/synthetic-review-768.webp) | [Activity](screenshots/phase-6/synthetic-status-768.webp) |
| 1280 | [Review](screenshots/phase-6/synthetic-review-1280.webp) | [Activity](screenshots/phase-6/synthetic-status-1280.webp) |
| 1440 | [Review](screenshots/phase-6/synthetic-review-1440.webp) | [Activity](screenshots/phase-6/synthetic-status-1440.webp) |

## 4. Skills and MCP servers used

[Tool inventory](../tool-inventory.md) lists applied engineering, design, PDF, evaluation and testing skills, n8n MCP SDK and operations, Context7, Gemini Docs, official guidance and Playwright. Google tester status and vendor meters are owner-reported. n8n MCP cannot supply billing readings.

## 5. Exit gate and cost

The Phase 6 gate passed with an actual checked write through W04 into the correct Gmail mailbox, a stored provider ID, owner isolation, and passing refusal and duplicate-prevention tests. No further draft is authorized.

Before testing the owner reconfirmed 985 n8n executions, 91% OpenAlex, the free Gemini tier (15 RPM, 250,000 TPM, 500 RPD), Google Testing with two accounts, Gmail API enabled and only openid, userinfo.email and gmail.compose. Export deadline 9 January 2027 16:00 PKT. Trial ends 11 January 16:00 PKT. Preserve 300 executions. The supporting live search reserved five dispatches (one W01, three W02 batches, one W03). The four OpenAlex batches used 10, 50, 50 and 30 credits, 14 requests in total. The last provider response showed 9,860 credits after the 07:36 UTC daily reset. This reading and the earlier dashboard percentage cover different windows. W04 had three pinned tests, four production probes and one coordinated Gmail operation. Total conservative phase usage was 13 of 110 attempts including the supporting search. Planning usage counts attempts even if rejected or unbilled. Subtracting all 13 from 985 gives 972 for planning, assuming no unrelated usage. A final Cloud dashboard balance was unavailable at the time of this record.

One explicit [Gemini evaluation](../../scripts/phase6_public_eval.py) using gemini-3.5-flash-lite returned HTTP 200, four synthetic methodological suggestions, 87 input tokens and 159 total tokens. No profile, professor identifier, private message or CV was included. Unreviewed output is never an authorization. The confirmed free tier and local tools incurred $0 additional spend.

Mandatory [Phase 7 evaluation](../evaluation.md) must address the limited four-record verification coverage and the title-only ML ties in Phase 5, and evaluate writing specificity on a broader audited sample.

## 6. Suggested commit message

`feat: gate reviewed outreach through per-user Gmail draft coordination`

## 7. Continuation

Phase 7 requires explicit approval. The one permitted Phase 6 write is complete.

```text
I approve RasaiScholar Phase 6. Proceed with Phase 7 — Full MVP QA, security and premium UX polish only.

Read the entire PRD v3.0, master prompt, applicable AGENTS.md, README, phase status, Phase 6 report, architecture, security, evaluation, contracts, design, traceability and n8n runbook. Verify the Phase 6 gate and GitHub main SHA. Use the relevant PDF, LangGraph, Python backend, FastAPI, Supabase, database, production security, frontend, UI/UX, LLM evaluation and testing skills, Context7, official docs, Playwright and n8n MCP.

Recheck trial, quotas and source policies first. Preserve $0 spend, 300 n8n executions in reserve and Phase 7 limits. Use only bounded approved live integrations with synthetic applicants and permitted public data. Export, sanitize and verify W01–W04 before 9 January 2027 at 16:00 PKT. Stop live workflow calls at that deadline. No workflow edits without approval. Never send email. The Phase 6 self-draft authorization is consumed. Do not reset its guard. Obtain separate explicit permission before any new Gmail write.

Exercise P0 end to end. Audit and improve the four-record verification coverage and title-based ML ranking ties. Evaluate 10 synthetic CVs, 30–50 audited records and 10–15 diverse outreach messages. Report actual denominators, relevance, affiliation and contact accuracy, funding and route sourcing, paper accuracy, personalization, completion and partial rates, latency, usage and cost against the PRD targets. Separate live, simulated and missing evidence.

Check ownership, RLS, deletion, uploads, OAuth, revocation, replay, SSRF, injection, privacy, logs, duplicate prevention and no-send behavior. Fix material issues and polish responsive states. Run clean and repeated disposable migrations, advisors, pip check, pytest, contract drift and workflow tests, npm run lint, npm run typecheck, npm test, npm run build and Playwright with accessibility checks at 375, 768, 1280 and 1440 px in both themes. Investigate the prior 503s. Verify screenshots, Git exclusions, exports and client bundles. Update traceability, tool inventory, runbook, phase status and docs/phases/phase-7.md.

On full PASS only commit, push and verify GitHub, then provide the seven-part report and Phase 8 prompt. Otherwise keep changes local and provide remediation. Stop before Phase 8 and await explicit approval.
```
