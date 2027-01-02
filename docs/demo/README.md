# Show RasaiScholar in one minute

[Watch or download the captioned walkthrough](rasaischolar.mp4) · [Synthetic CV](sample-cv.pdf) · [Setup](../setup.md) · [Results](../results.md)

The video is a silent, captioned tour of captured screens. It interleaves a local fixture journey, a dated public search and a simulated review. The individual screens are identified. No video frame contains a tester mailbox, authorization code or actual Gmail draft.

## Interview or LinkedIn narration

| Time | Show | Suggested narration |
|---|---|---|
| 0–7 s | Landing | “A paper can show research fit. Can it tell you whether the author supervises students or has funding? RasaiScholar keeps those questions separate.” |
| 7–14 s | Profile | “The applicant reviews a locally parsed CV. Each search is tied to the exact version they confirmed.” |
| 14–21 s | Discover | “I’ll choose China and natural language processing. For this offline demonstration, the faculty are fictional.” |
| 21–28 s | Runs | “FastAPI queues the job. When the first search finds too few candidates, LangGraph changes strategy. Refreshing the page keeps the timeline.” |
| 28–35 s | Fixture results | “The score combines topic alignment with experience. I can inspect the evidence, but I can’t contact a fictional professor.” |
| 35–42 s | Archived public search | “Here’s an earlier OpenAlex run. Ten leads produced one selectable contact. The app withheld a disputed author.” |
| 42–49 s | Synthetic editor | “LangChain composes a local inquiry for human review. A separate controlled Gmail test created one self-addressed draft. Nothing was sent.” |
| 49–56 s | Audit | “Thirty of forty audited matches were relevant. The unseen subset was weaker. Wider verification coverage is the next problem I’d investigate.” |

## Rehearse locally

1. Start [the Windows stack](../setup.md#4-start-and-demonstrate). Open Get started. Use a throwaway address such as `demo-student@example.com` and a unique local password. Complete age and consent. Do not use a real CV or account.
2. Upload [Sam Example](sample-cv.pdf). Verify BS, Computer Science and 3.40/4.00. The singular label “Certification” illustrates a skipped field. Add “Example Institute research methods workshop” in Certifications, review the facts and confirm. Reload and check that revision 1 is preserved. For manual recovery use **Enter manually** with a degree and Python skill.
3. In Discover, leave the source on fixtures. Choose China, PhD, Autumn 2028, preferred funding and NLP only. Save preferences, then start **one** fixture run. These are demonstration inputs, not an eligibility assessment.
4. On Runs, refresh once. Find the weak-coverage decision, refinement and weighted fit. Open the seven matches. Filter to active grants, inspect Min Park and show why fixture selection is disabled. Return to Overview to show saved history. The fixture grant is fictional.
5. Switch to [the recorded China result](../phases/screenshots/phase-7/held-out-CN.webp). Label it as a **separate** Phase 7 software engineering search, with one verified contact and one disputed identity. The [Korea repeat](../phases/screenshots/phase-7/held-out-KR.webp) illustrates unavailable evidence. No public query is necessary.
6. Show the [simulated editor](../phases/screenshots/phase-7/synthetic-review-1280.webp) and [written record of the controlled self-test](../phases/phase-6.md#controlled-test-on-1-january-2027). Do not open Gmail, connect a mailbox, show a private draft or attempt another write. End with [the audit](../results.md).
7. Stop the disposable stack. Before sharing externally, check for other browser tabs, addresses, account menus, tokens, notifications or terminal logs. Share the provided safe assets instead of a personal session.

## Portfolio description

RasaiScholar is a controlled agentic AI MVP for Pakistani graduate applicants researching supervisors in China, South Korea and Japan. It ties each asynchronous search to a confirmed academic profile and explains the evidence behind each match. The project demonstrates bounded tool use, durable recovery, verification failures and human approval. It runs locally with a separate, previously tested integration path for public research and a controlled Gmail draft.

## Three CV bullets

- Built a full-stack research assistant with Next.js, TypeScript, FastAPI and LangGraph, using PostgreSQL leases and checkpoints to resume asynchronous jobs and expose progress across three destination countries.
- Integrated four authenticated n8n workflows for OpenAlex discovery, recent publications, faculty verification and draft coordination. Evaluated 40 matches with 75% pooled relevance and 73.3% relevance on 30 previously unseen records.
- Implemented grounded local outreach composition with LangChain, Supabase Auth, row-level security and per-user Gmail OAuth 2.0. Verified mailbox isolation with two testers and one authorized self-addressed draft, with no automatic sending.

## Interview follow-ups

**Why use a graph?** The worker can refine weak coverage, skip unsupported sources and stop on evidence or budget limits. Deterministic calculations stay local. A model never grants permission to use an external tool.

**Why only one selectable contact?** Discovery identifies authors. Eligibility requires the right institution, recent evidence, a reviewed faculty role and a literal official address. Uncertain identity blocks the action.

**Where is Gemini?** An isolated experiment proposed methodological questions from synthetic themes. The ordinary application and the twelve evaluated outreach examples use constrained local composition. No private CV was sent to an unpaid model.

**What would need more work?** Independent human review on fresh cases, wider official-source coverage and a measured positive funding sample. Public deployment would also require persistent secret management, provider approvals, operational controls and a separate security assessment.
