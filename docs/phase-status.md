# RasaiScholar phase status

**Phase 6 passed. W01–W04 are published. Awaiting Phase 7 approval.**

| Phase | State | Evidence |
|---|---|---|
| 0 · Architecture and planning | Approved | [Phase 0 report](phases/phase-0.md) |
| 1 · Foundation and design system | Complete | [Phase 1 report and screenshots](phases/phase-1.md) |
| 1.1 · Complete UI/UX redesign | Superseded on the landing page | [Phase 1.1 report](phases/phase-1-1.md) |
| 1.2 · Landing page and motion | Approved by owner | [Report and visual evidence](phases/phase-1-2.md) |
| 2 · Authentication, CV auto-fill and profile | Approved by owner | [Phase 2 tests, limits and visual evidence](phases/phase-2.md) |
| 3 · Agent core and asynchronous contracts | Approved by owner | [Phase 3 report](phases/phase-3.md) · [Readiness checklist](phase-3-readiness.md) |
| 4 · Live discovery and publications | Approved by owner | [Phase 4 report](phases/phase-4.md) · [workflow exports](../workflows/n8n/README.md) |
| 5 · Verification, ranking and shortlist | Approved by owner | [Phase 5 report](phases/phase-5.md) · [W03](../workflows/n8n/RS-W03.json) |
| 6 · Personalized outreach and Gmail drafts | PASS | [Phase 6 report](phases/phase-6.md) · [W04](../workflows/n8n/RS-W04.json) |
| 7–8 · QA and release | Planned | [Requirements traceability](requirements-traceability.md) |

## GitHub publication after each successful phase

The owner authorized a commit and push to GitHub after each phase passes. Review the staged changes for scope, private data and secrets, commit the completed phase, push to origin/main and verify the remote commit ID. Include the commit link in the report. If a phase is partial or blocked, keep its work local. Approval is still required before starting the next phase.

## Resume safely

Use the [RasaiScholar repository](https://github.com/Muntazir-43/RasaiScholar) on main. The PRD, master prompt, original logos and older screenshot archives remain local. Follow the [Windows setup](../README.md) for the disposable Supabase Auth, PostgreSQL and FastAPI stack. Run the full browser suite through that harness. Test credentials and database state do not carry over between runs.

Phase 4 was approved at [f0c3a67](https://github.com/Muntazir-43/RasaiScholar/commit/f0c3a67712ef3bcd7492f67c4ff68ae0cdec747c). The owner approved the bounded local fetch and W03 extraction variation. Read the [operating record](n8n-runbook.md), [recovery steps](../workflows/n8n/README.md) and [evidence](phases/phase-5.md). The default remains fixture-only. Keep the ignored quota ledger. Review the four mappings within seven days, check scholarship deadlines at the source and distinguish publication authors from verified professors. The owner approved [Phase 5](https://github.com/Muntazir-43/RasaiScholar/commit/e5a439006837c511cf074a0c489d89a02928359c). The [controlled Phase 6 exercise](phases/phase-6.md#controlled-test-on-1-january-2027) used two testers. The only authorized draft was verified in the intended mailbox and remains unsent. No more Gmail writes are authorized.

Keep at least 300 executions in reserve. The owner reconfirmed expiry at 16:00 PKT on 11 January 2027 and moved the export deadline to **9 January 2027 at 16:00 PKT**. Recheck all current limits before any new external work. The owner authorized one unsent self-addressed draft after explicit review. Never repeat a consumed authorization. Phase 7 is not approved.

For Phase 5 on 1 January the owner confirmed 1,000 remaining before the final regression. After the final regression the owner confirmed 15 of 1,000 executions used, 985 remaining, 11 days left and 91% OpenAlex remaining. The n8n delta agrees with 15 dispatches. The final provider reading was 9,060 credits. See [counters and cost](phases/phase-5.md#5-exit-gate-and-cost).

For Phase 6 the [ledger](n8n-runbook.md) records 13 attempts including pinned cases, with 9,860 OpenAlex credits at the last response. Charge all attempts against the starting n8n balance for planning pending a dashboard check.

## Continuation

Read the [Phase 6 verification record](phases/phase-6.md). The [Phase 7 prompt](phases/phase-6.md#7-continuation) requires explicit approval. Evaluate the [limited verification coverage and title-based ranking ties](evaluation.md#mandatory-phase-7-follow-up). Preserve the one-use guard.
