# RasaiScholar

**A controlled agentic AI MVP for graduate supervisor research.** RasaiScholar helps Pakistani MS and PhD applicants explore research groups in China, South Korea and Japan. It connects a confirmed academic profile to papers and faculty evidence, then helps the applicant review an individual inquiry.

[56-second walkthrough](docs/demo/rasaischolar.mp4) · [Run locally](docs/setup.md) · [Architecture](docs/runtime.md) · [Evaluation](docs/results.md) · [Demo script and CV bullets](docs/demo/README.md)

![RasaiScholar landing page with a search for research supervisors](docs/phases/screenshots/phase-1-2/hero.webp)

## Why verification matters

In one public software engineering search, **ten authors produced one selectable contact**. A publisher attribution dispute blocked another lead. The shortlist exposes these differences so students can inspect the evidence before deciding whom to approach. A high fit score cannot establish a funded opening, supervision eligibility or admission prospects.

| Run the local demo | Inspect earlier integration evidence |
|---|---|
| Real local sign-in, PDF extraction, profile confirmation, worker, checkpoints and database. Fictional research tools. No provider keys required. | Controlled OpenAlex and university-source checks through n8n, plus one separately authorized self-addressed Gmail draft. No email sent. |
| [Try the sample CV](docs/demo/sample-cv.pdf) | [Public search](docs/phases/phase-7.md#live-synthetic-research) · [Mailbox test](docs/phases/phase-6.md#controlled-test-on-1-january-2027) |

This repository supports a local demonstration on Windows. It has no public deployment, production service guarantee or public OAuth rollout. The historical Gmail authorization is consumed.

## What works

- **Review a CV.** PyMuPDF reads a text PDF locally, up to 5 MB and 20 pages. Correct proposed fields or enter them manually. Each run pins a confirmed revision.
- **Watch a bounded search.** FastAPI returns a job ID. A LangGraph worker can refine weak results, retrieve recent work, investigate a reviewed identity or stop with partial evidence. Reload the timeline without resubmitting.
- **Compare leads.** Screen up to 20 candidates per run across a seed list of five institutions per country. Return up to ten matches and three recent papers each. Fit combines topic alignment (65%) and confirmed experience (35%). Contact, funding, recruitment and eligibility remain separate.
- **Review an inquiry.** On eligible live records, select up to five contacts. LangChain composes and checks a deterministic local message grounded in confirmed facts and a cited paper. The prior controlled test used a one-use Gmail draft guard. There is no send operation.

## Inside the workspace

| Local fixture run | Recorded public result |
|---|---|
| ![Persisted research progress with fictional data](docs/demo/timeline.webp) | ![China research results with one verified selectable lead](docs/demo/public-search.webp) |
| The worker records decisions and timing in PostgreSQL. | A partial result can still contain verifiable evidence. |

[CV review](docs/demo/review.webp) · [Mobile detail](docs/demo/mobile.webp) · [Simulated outreach editor](docs/phases/screenshots/phase-7/synthetic-review-1280.webp) · [More screenshots](docs/phases/phase-7.md#visual-inspection)

## Architecture

```mermaid
flowchart TB
    UI["Next.js + TypeScript"] <-->|session| Auth["Supabase Auth"]
    UI <-->|admission and polling| API["FastAPI"]
    API --- PDF["Local PyMuPDF"]
    API <--> DB[("PostgreSQL + RLS<br/>jobs, results, checkpoints")]
    DB <--> Agent["One Python worker<br/>LangGraph + LangChain"]
    Agent --> Local["Fictional research tools"]
    Agent -.-> Sources["Reviewed faculty pages"]
    Agent -.-> N["n8n webhooks<br/>W01 through W04"]
    N -->|W01 and W02| OA["OpenAlex"]
    Agent -. authorized self-test .-> G["Gmail drafts"]
    classDef local fill:#e6f7f5,color:#123f3d,stroke:#448982
    classDef external fill:#fff4df,color:#593d13,stroke:#b38534
    class UI,Auth,API,DB,PDF,Agent,Local local
    class Sources,N,OA,G external
```

Teal components support the credential-free journey. Amber indicates optional external systems. The Python worker owns the decisions. n8n runs bounded tools over authenticated outbound HTTPS. W01 and W02 query OpenAlex. For W03 the backend reads approved pages locally and submits limited public fragments for verification. W04 returns an opaque decision. The backend alone holds a user's Google grant and can make a separately authorized draft request.

The ordinary application uses deterministic local planning, ranking and composition. Gemini was tested once on synthetic topic suggestions in a separate experiment. It did not parse private CVs, compose the twelve evaluation emails or judge their quality.

[Sequence and ER diagrams](docs/runtime.md) · [Security and privacy](docs/security-and-privacy.md) · [API contracts](docs/integration-contracts.md) · [PRD traceability](docs/requirements-traceability.md)

## Run locally

Use Windows x64, PowerShell 7, Git, Python 3.12, Node.js 24, npm, Go 1.27.5, PostgreSQL 18 binaries, Supabase CLI 3.8.0 and Chrome. See [prerequisites and troubleshooting](docs/setup.md) first. Replace the two executable paths with your installation. The launcher initializes its own disposable services. Do not supply a hosted database or copy private configuration.

```powershell
git clone https://github.com/Muntazir-43/RasaiScholar.git
Set-Location RasaiScholar
py -3.12 -m venv .venv
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python -m pip install --require-hashes -r apps/api/requirements-dev.lock
& $python -m pip check
$env:NEXT_TELEMETRY_DISABLED = '1'
npm.cmd --prefix apps/web ci --prefer-offline --no-audit --no-fund
& ./scripts/build-auth.ps1
$cli = 'C:\Tools\supabase.exe'
$pg = 'C:\Program Files\PostgreSQL\18\bin'
& $python scripts/phase2_stack.py dev --cli $cli --postgres $pg
```

Open [Get started](http://127.0.0.1:3000/get-started). Create a disposable account, upload the [fictional CV](docs/demo/sample-cv.pdf), correct the certification and confirm. Choose **China · PhD · Autumn 2028 · Preferred funding · NLP**, then start a fixture run. Follow Runs to the seven fictional matches. Fixture contacts cannot enter outreach. Ctrl+C stops the stack and discards its database on normal teardown.

### Verify the build

Stop the interactive stack first. From the same shell run the [complete validation sequence](docs/setup.md#5-reproduce-verification), including these checks.

```powershell
& $python scripts/profile_types.py --check
node --test workflows/n8n/exports.test.cjs workflows/n8n/verification.test.cjs workflows/n8n/coordination.test.cjs
npm.cmd --prefix apps/web run lint
npm.cmd --prefix apps/web run typecheck
npm.cmd --prefix apps/web test
npm.cmd --prefix apps/web run build
& $python scripts/phase2_stack.py test --cli $cli --postgres $pg --advisors
```

The harness applies all six migrations twice, runs advisors, invokes pytest with an isolated database and starts the production Next build for Playwright. [Release verification](docs/phases/phase-8.md) records the observed results.

## Evaluation and limits

| Measure | Observation |
|---|---|
| Synthetic CVs | 10 PDFs, 95/95 populated facts correct and 15/15 expected blanks after fixes. Arbitrary layouts remain untested |
| Shortlist relevance | **30/40 (75%)** pooled, **22/30 (73.3%)** previously unseen. One assistant reviewer using independent sources. No second human rating |
| Faculty verification | Initial 7 faculty identities and 2 contacts among 60 leads. Targeted checks brought distinct supported claims to 10/10 identities and 4/4 contacts. Only 1/30 selectable in the repeat cohort |
| Sources and funding | No fabricated titles found in 142 author/work occurrences. Six routes checked. Zero positive live funding claims, so positive precision is unmeasured |
| Local outreach | 12 distinct checked synthetic messages. The separate live Gmail test produced one unsent self-addressed draft across two controlled testers |
| Research reliability | 6 complete and 3 explicitly partial out of 9 live runs including repeats. Median 35.685 seconds, maximum 39.219 seconds |
| Cost | $0 additional mandatory software spend on existing hardware and free allowances. No assumption of ongoing free hosting |

[Full denominators and limitations](docs/results.md) · [40 audited cases](docs/phases/phase-7-audit.md) · [Score-free worksheet](docs/phases/phase-7-review.md)

## Opt-in public discovery

Default startup requires no `.env`. The [environment template](.env.example) and [OAuth guide](docs/integrations.md) describe the optional backend bindings. Never commit real CVs, tokens, workflow paths or private state. Do not reconnect a tester or repeat the historical draft.

The n8n Cloud stop is **9 January 2027 at 16:00 PKT**. The four [sanitized workflow exports](workflows/n8n/README.md) were tested offline and compared to the published versions. A self-hosted restoration has **not** been tested. The current client pins Cloud. Changing an environment variable alone cannot complete a migration. See [local restoration steps](docs/recovery.md) and [quota history](docs/n8n-runbook.md).

## Repository guide

| Path | Contents |
|---|---|
| [apps/web](apps/web) | Next.js App Router, TypeScript, Tailwind CSS, shadcn/ui and browser tests |
| [apps/api](apps/api) | FastAPI, Pydantic, LangGraph, LangChain, integration adapters and pytest |
| [supabase](supabase) | Versioned SQL, RLS, checkpoints and scholarship routes |
| [workflows/n8n](workflows/n8n) | Four inactive recovery exports and offline contract tests |
| [scripts](scripts) | Disposable launcher, build helpers and evaluation utilities |
| [docs](docs/phase-status.md) | Implementation history, demo, release evidence and limitations |
