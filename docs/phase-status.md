# RasaiScholar phase status

**Phase 4 PASS. Awaiting explicit approval for Phase 5. Only W01 and W02 are live.**

| Phase | State | Evidence |
|---|---|---|
| 0 · Architecture and planning | Approved | [Phase 0 report](phases/phase-0.md) |
| 1 · Foundation and design system | Complete | [Phase 1 report and screenshots](phases/phase-1.md) |
| 1.1 · Complete UI/UX redesign | Superseded on the landing page | [Phase 1.1 report](phases/phase-1-1.md) |
| 1.2 · Landing page and motion | Approved by owner | [Report and visual evidence](phases/phase-1-2.md) |
| 2 · Authentication, CV auto-fill and profile | Approved by owner | [Phase 2 tests, limits and visual evidence](phases/phase-2.md) |
| 3 · Agent core and asynchronous contracts | Approved by owner | [Phase 3 report](phases/phase-3.md) · [Readiness checklist](phase-3-readiness.md) |
| 4 · Live discovery and publications | PASS · 3 live searches, 70 Python tests, 40 offline browser cases across runs | [Phase 4 report](phases/phase-4.md) · [workflow exports](../workflows/n8n/README.md) |
| 5–8 · Verification, outreach, QA and release | Planned | [Requirements traceability](requirements-traceability.md) |

## GitHub publication after each successful phase

The owner authorized a commit and push to GitHub after each phase passes. Review the staged changes for scope, private data and secrets, commit the completed phase, push to origin/main and verify the remote commit ID. Include the commit link in the report. If a phase is partial or blocked, keep its work local. Approval is still required before starting the next phase.

## Resume safely

Use the [RasaiScholar repository](https://github.com/Muntazir-43/RasaiScholar) on main. The PRD, master prompt, original logos and older screenshot archives remain local. Follow the [Windows setup](../README.md) for the disposable Supabase Auth, PostgreSQL and FastAPI stack. Run the full browser suite through that harness. Test credentials and database state do not carry over between runs.

Phase 3 was approved at [21d4c12](https://github.com/Muntazir-43/RasaiScholar/commit/21d4c128092e5441f08c812d7153717f2d80461f). The disposable stack uses fixtures unless explicitly given `--live`. See [setup](../README.md#opt-in-public-discovery) and [operating limits](n8n-runbook.md). Live searches display authors affiliated on publications. Positions, contacts, grants, recruitment and eligibility remain unverified. Outreach is blocked. No Gmail grant, draft or model call.

The owner reported 982 executions and 12 days remaining on 31 December 2026. Keep 300 in reserve. The last exact expiry was 11 January 2027 at 16:00 PKT. Reconcile usage before any further traffic and finish exports by 10 January at 11:00 UTC. Both current versions are saved without bindings. OpenAlex reported 9,520 credits left at last read with daily reset at 07:36 UTC. The ledger covers one installation. Keep it across stack resets. Review source permissions and safe fetch controls before any official page retrieval.

## Copy-ready Phase 5 prompt

See [the dedicated prompt in the Phase 4 report](phases/phase-4.md#7-dedicated-phase-5-prompt). No W03 or Phase 5 activity is authorized until the owner approves.
