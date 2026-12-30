# RasaiScholar phase status

**Phase 1.2 is the design approval gate. The workspace layout was accepted. Phase 2 remains paused.**

| Phase | State | Evidence |
|---|---|---|
| 0 · Architecture and planning | Approved | [Phase 0 report](phases/phase-0.md) |
| 1 · Foundation and design system | Complete | [Phase 1 report and screenshots](phases/phase-1.md) |
| 1.1 · Complete UI/UX redesign | Superseded on the landing page | [Phase 1.1 report](phases/phase-1-1.md) |
| 1.2 · Landing page and motion | Visual approval pending | [Report and visual evidence](phases/phase-1-2.md) |
| 2 · Authentication, CV auto-fill and profile | Awaiting explicit approval of Phase 1.2 | [Development plan](development-plan.md) |
| 3–8 · Research, outreach, QA and release | Planned | [Requirements traceability](requirements-traceability.md) |

Use the [project repository](https://github.com/Muntazir-43/RasaiScholar) on `main`. The original PRD, master prompt, raw logo assets, older screenshot archives and animation recording stay in the owner’s local workspace. Start from the [setup guide](../README.md). Phase 1 used an isolated PostgreSQL database with a minimal Auth contract fixture. Phase 2 needs an authorized local or development Supabase stack for real sign-in and two controlled user accounts.

The n8n trial was confirmed active during Phase 0. The Phase 1 read-only check could not establish expiry, remaining executions or current subscription state. No workflow executions were initiated. Recheck the account counters before scheduling live work. See the [tool inventory](tool-inventory.md) and [n8n runbook](n8n-runbook.md).

## Copy-ready Phase 2 prompt

~~~text
I approve the Phase 1.2 landing page, motion design and themes. Proceed with RasaiScholar Phase 2 — Authentication, CV auto-fill and profile only.

Read PRD v3.0, the master prompt, applicable AGENTS.md, docs/phase-status.md, docs/phases/phase-1.md, docs/phases/phase-1-1.md, docs/phases/phase-1-2.md and the linked architecture, security, contracts and UI documents. Verify the two foundation gates, Git state and tools. Use the Supabase, database, FastAPI, Python backend, production security, frontend, UI/UX, PDF and testing skills, official docs, Context7 and Playwright as appropriate. Recheck n8n read-only for the trial's expiry and balance.

Implement real Supabase signup, sign-in and sign-out on an authorized development stack with two controlled users, server-verified sessions, age attestation, consent, protected routes, RLS and account deletion. Add bounded local PyMuPDF text extraction, editable auto-fill, markers for missing and uncertain fields, manual recovery, explicit confirmation and immutable owner-scoped revisions. Keep raw CVs ephemeral and private inputs out of unpaid cloud inference. Preserve the design system.

Run clean migrations, pytest including auth, JWT, owner isolation, parsing and privacy cases, web lint, typecheck, unit tests and production build. Run Playwright at 375, 768, 1280 and 1440 px. Verify signup, consent, CV upload, correction, confirmation, reload, profile revision history, manual fallback, deletion and the profile confirmation guard used by future research. Cover malformed, scanned, encrypted and oversized PDFs, missing GPA, injected document text and cross-account requests. Record actual results, evidence, trial status and cost. Update traceability, phase status, inventory and docs/phases/phase-2.md. Give the seven-part report and the next-phase prompt only on PASS. Otherwise provide a remediation prompt. Stop after Phase 2 and await approval.
~~~
