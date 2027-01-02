# RasaiScholar phase status

**Phase 8 passed · 2 January 2027. Controlled local MVP. Release work is complete.**

| Phase | State | Evidence |
|---|---|---|
| 0 · Architecture and planning | Approved | [Phase 0 report](phases/phase-0.md) |
| 1 · Foundation and design system | Complete | [Phase 1 report](phases/phase-1.md) |
| 1.1 · Complete UI/UX redesign | Superseded on the landing page | [Phase 1.1 report](phases/phase-1-1.md) |
| 1.2 · Landing page and motion | Approved by owner | [Report and visual evidence](phases/phase-1-2.md) |
| 2 · Authentication, CV auto-fill and profile | Approved by owner | [Phase 2 tests, limits and visual evidence](phases/phase-2.md) |
| 3 · Agent core and asynchronous contracts | Approved by owner | [Phase 3 report](phases/phase-3.md) · [Readiness checklist](phase-3-readiness.md) |
| 4 · Live discovery and publications | Approved by owner | [Phase 4 report](phases/phase-4.md) · [workflow exports](../workflows/n8n/README.md) |
| 5 · Verification, ranking and shortlist | Approved by owner | [Phase 5 report](phases/phase-5.md) · [W03](../workflows/n8n/RS-W03.json) |
| 6 · Personalized outreach and Gmail drafts | Approved by owner | [Phase 6 report](phases/phase-6.md) · [W04](../workflows/n8n/RS-W04.json) |
| 7 · MVP QA, security and premium UX | Approved with measured limitations | [Phase 7 report](phases/phase-7.md) · [40 judgments](phases/phase-7-audit.md) |
| 8 · Release | PASS | [Release verification](phases/phase-8.md) · [Final traceability](requirements-traceability.md#final-release-map) |

## GitHub publication after each successful phase

The owner authorized a commit and push to GitHub after each phase passes. Review the staged changes for scope, private data and secrets, commit the completed phase, push to origin/main and verify the remote commit ID. Include the commit link in the report. If a phase is partial or blocked, keep its work local. Approval is still required before starting the next phase.

## Reproduce the demo

Use [Windows setup](setup.md), [the script, video and fictional CV](demo/README.md) and the [actual runtime diagrams](runtime.md). Source and dependencies were tested from a clean checkout of [8fcc7d5](https://github.com/Muntazir-43/RasaiScholar/commit/8fcc7d54c2efa8e6124fd366f30cb9925d7f78a7). The release changes are documentation, safe sample media and environment guidance. No application or workflow definitions changed. The owner-supplied requirements, original logo files and early screenshot archives remain local.

## Known limits

- [Final results](results.md) preserve 30/40 pooled relevance and 22/30 previously unseen. One assistant reviewer, sparse contact coverage, no positive live funding denominator. The curated sources need date and policy review before reuse.
- A [single self-addressed unsent draft](phases/phase-6.md#controlled-test-on-1-january-2027) was authorized and observed previously. Both Google grants were disconnected. No further write is authorized. Never reset or remove the guard. Never send an email.
- Historical owner readings were 927 n8n executions remaining and 85% OpenAlex free balance. Preserve the 300 reserve and the private ledger. Stop Cloud calls by 9 January 2027 16:00 PKT, before the recorded trial end of 11 January 16:00 PKT. [Recovery exports](recovery.md) have been checked. Local n8n installation and migration have not occurred.

## Stop

Phase 8 closes the approved plan. No automatic continuation. A public deployment, self-hosted migration, new registration or mailbox operation, expanded study or other development needs separate authorization.
