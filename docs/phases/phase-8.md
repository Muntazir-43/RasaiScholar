# Phase 8 — Reproducible release and portfolio readiness

**PASS · 2 January 2027** · Final controlled portfolio scope. No public deployment or paid resource.

## 1. Implemented

- A [GitHub landing page](../../README.md) with setup, screenshots, workflow boundaries, architecture and observed results.
- [Windows reproduction instructions](../setup.md), [placeholder configuration](../../.env.example), [Google test-client guidance](../integrations.md) and a [four-workflow recovery procedure](../recovery.md).
- [Current component, sequence and physical ER diagrams](../runtime.md) based on the six applied migrations, application routes and worker. The early design history remains accessible.
- A [fictional CV](../demo/sample-cv.pdf), [walkthrough, interview script and three CV bullets](../demo/README.md), [captioned video](../demo/rasaischolar.mp4) and [consolidated results](../results.md).
- [F01–F14 release map](../requirements-traceability.md#final-release-map). F01–F12 have local or prior controlled evidence. F13/F14 remain deferred. No frontend, application logic, schema, dependency lock or workflow definition changes.

## 2. Files and decisions

Started with clean local and GitHub main at [8fcc7d5](https://github.com/Muntazir-43/RasaiScholar/commit/8fcc7d54c2efa8e6124fd366f30cb9925d7f78a7). Reviewed all twelve PRD pages, the master prompt, project history, [Phase 7 report](phase-7.md), [audit](phase-7-audit.md) and [score-free worksheet](phase-7-review.md). No project-level AGENTS.md governed these files. The dependency-specific Next.js notice applies inside its package.

The approved [Phase 7 gate](phase-7.md#5-exit-gate-and-cost) was based on the predeclared 40 cases. It included real discovery and the [previously authorized self-draft](phase-6.md#controlled-test-on-1-january-2027). It did not establish general accuracy, public readiness or the reliability of self-hosted recovery. Historical examples are labeled. The release uses a disposable, credential-free default path, a separate public-search recording and a simulated editor. It does not replay the original private session.

## 3. Verification

The release rehearsal used a separate `git clone --no-local --no-checkout` of the verified repository with detached checkout of the full SHA. The clone contained neither an operator environment file nor a private directory. App tests used that unmodified checkout. New release documentation and media received separate checks. No hosted service was used as a test database.

| Check | Observed result |
|---|---|
| Runtime | Windows x64, Python 3.12.7, Node 24.15.0, npm 11.14.1, PostgreSQL 18.7 binaries and Supabase CLI 3.8.0 |
| Auth | Fresh `scripts/build-auth.ps1` build with Go 1.27.5 from upstream 7912aac23d4258996092ea038c7c7a273df413e9. Regression used the previously installed pinned build. The second rehearsal used the freshly built executable. |
| Dependencies | Fresh virtual environment and hash-locked development install. `python -m pip check` clean. `npm ci --prefer-offline --no-audit --no-fund` installed 448 packages. Local package caches were available. ESLint 9.39.5 produced a support warning |
| Database | `scripts/phase2_stack.py test` with explicit binary paths and `--advisors`. Auth started. Applied six migrations, repeated with no new migrations, listed versions and read “No issues found”. CLI warned of future advisor command deprecation |
| Backend | Uvicorn and readiness succeeded. Harness `python -m pytest -q` passed 129 tests in 278.97 s. `python scripts/profile_types.py --check` passed |
| Workflow contracts | `node --test` on exports, verification and coordination suites passed 12/12. No live submissions |
| Web | `npm run lint`, `npm run typecheck`, `npm test` (4/4) and `npm run build` passed. Production Next.js 16.5.3 using webpack |
| Browser | 48/48 Playwright Chrome tests passed in one 7.4-minute run with two workers and 159 local screenshot files. No 503 or retry diagnostic observed in the run log |
| Artifacts | Six Mermaid blocks rendered in Chrome using Mermaid 11.12.2. Inspected desktop and mobile captures. Verified PDF extraction, decoded all eight scenes of the 56 s H.264 video at 1920×1080 and 24 fps, checked 704 relative references in 35 Markdown files and confirmed the four inactive workflow exports |
| Safety | 14 private paths excluded, 13 local credential and path sentinels plus token patterns checked against Git inputs and 42 production static files. No matches. No change to the existing draft guard. Added binary Git attributes after Windows line-ending warnings on the PDF and verified checkout bytes for the PDF, MP4 and four WebP files |

### Live evidence versus release regression

The browser regression used disposable local Auth, FastAPI, a Python worker, PostgreSQL and a production web build. External actions used fixture data or intercepted responses. Captures were inspected at 375, 768, 1280 and 1440 px in light and dark themes. Tests exercised keyboard navigation, contrast and other axe WCAG 2.0/2.1 A/AA rules, overflow, reduced motion, profile correction, history, isolation, deletion, failure handling and draft review safeguards. Automated coverage cannot certify accessibility. No material layout issue warranted a change.

A second clean startup used the rebuilt Auth executable and an isolated production Next process on port 3000. FastAPI /health and /ready both returned HTTP 200. Playwright registered a disposable local applicant, uploaded [the exact sample](../demo/sample-cv.pdf), verified BS and 3.40, added a missing certification and checked that it survived reload. A China PhD NLP fixture run returned HTTP 202, retained its activity through refresh and produced seven matches. The grant filter left one fictional record. Selection stayed disabled. No external browser request was allowed. Both stacks stopped cleanly.

[Confirmed input review](../demo/review.webp) · [Fixture timeline](../demo/timeline.webp) · [Dark mobile detail](../demo/mobile.webp) · [Prior public search excerpt](../demo/public-search.webp). The 56-second silent video uses these local screens, a prior public result, simulated draft UI and an audit summary. The mock editor does not represent provider content.

The [n8n version table](../n8n-runbook.md#phase-7-cloud-checkpoint) was matched by read-only MCP inspection. W01 `HjQMQvk0XsvDeQZk` and W02 `nVPQV7i8FVLoXkM0` each have seven nodes. W03 `QuivQ15XT080PyuA` and W04 `WjXcluPmdN0Nf105` each have six. All four were published with zero pins. Sanitized nodes, connections and the exported settings matched. Instance-specific MCP visibility is absent from the files. No import, new instance, publication or workflow execution occurred.

## 4. Skills and MCP servers

[Inventory and scope](../tool-inventory.md#phase-8--2-january-2027). Used local Supabase CLI, PostgreSQL, Playwright and axe. Context7 and official references informed the recovery and consent procedures. No Gmail access or Gemini inference.

## 5. Gate, cost and limitations

- [Measured evidence](../results.md). Ten labeled PDFs, 95/95 populated facts and 15/15 blanks after repairs. Pooled relevance **30/40**, previously unseen **22/30**. Recounted from the case-level decisions. Single assistant reviewer. No independent human replication. Ten supported faculty claims and four contacts including targeted checks, but just one selectable contact among 30 repeat results.
- No fabricated titles found across 142 occurrences. Six sourced route checks. No live positive funding claims to grade. Twelve local synthetic inquiries and one historical self-draft with zero duplicates or wrong mailbox. Six completed and three explicitly partial real research jobs including repeats.
- The single test draft remains under user control. The authorization is consumed. Both testers reported disconnection. No new OAuth or mailbox action. No send operation. The original Phase 6 503 cause remains unknown.
- Owner-reported 927 executions remaining and 85% OpenAlex free balance. No new runtime webhook, provider query or paid service. **$0** additional mandatory spend. Protect 300 executions. Stop Cloud calls on 9 January 2027 at 16:00 PKT, before the recorded 11 January 16:00 PKT expiry.
- The current client rejects a local n8n origin. Self-hosting is a documented future option requiring approval, application changes and independent validation. No public release or production security certification.

## 6. Commit

`docs: publish reproducible RasaiScholar MVP walkthrough and release evidence`

## 7. Stop

Phase 8 is the final planned phase. No next implementation prompt or deployment is authorized. Future investigation could obtain independent ratings on a fresh sample, improve policy-compliant coverage and audit positive funding claims. Keep the draft guard and trial cutoff intact.
