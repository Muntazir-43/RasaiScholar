# RasaiScholar system architecture

The [release architecture, three sequence diagrams and physical ER diagram](runtime.md) describe the actual implementation. The sections here record design history. Earlier proposals for hosted infrastructure, separate match tables, scoring, callbacks and model use are superseded by the runtime guide.

## Phase 6 · Draft boundary

The [Drafts workspace](../apps/web/components/draft-workspace.tsx) loads a separate Gmail connection and owner history. Review is an explicit local action. [LangGraph and LangChain](../apps/api/rasaischolar/writing.py) select a relevant confirmed field, skill or project and a research question based on the strongest matching public title. A closed set of approaches keeps factual assertions traceable. The government ID, unrelated profile fields, contact, raw CV and private message never enter a cloud prompt. The separate [Gemini evaluation](../scripts/phase6_public_eval.py) has a fixed four-theme input and no access to a live run. Model proposals require human review and cannot authorize a draft.

The authenticated API stores the checked copy encrypted. Approval snapshots the exact approved edits and binds them to the versioned account, confirmed profile, source facts and selected match. The leased worker makes an outbound HTTPS request to W04 between database transactions. It verifies the short-lived reply, checks Google's account identity and refreshes the grant if needed. A fresh local transaction rechecks ownership, lease, selection, evidence, deadline and version before consuming one opaque authorization and marking the item writing. Only then is a single provider draft POST permitted. A crash at writing requires reconciliation. No n8n callback to localhost, Gmail node, send route or automatic resend.

## Phase 5 · Official evidence and local fit

The owner approved the bounded local fetch variation in the [runbook](n8n-runbook.md). The published W01 and W02 are unchanged. After the publication stage LangGraph checks for an exact reviewed author, institution, source work and normalized alias. Unsupported authors stay publication leads. For a qualifying batch the worker persists a W03 reservation and releases the database transaction. It checks the fixed source policy, fetches the individual profile and sends only the approved public fragments with opaque correlations to the authenticated W03 webhook. W03 independently checks the registry, role and institutional address. The worker validates the reply against what was actually submitted. No generic fetch endpoint exists.

[Scoring](../apps/api/rasaischolar/ranking.py) is deterministic and runs inside the final local stage using the pinned revision. Each candidate takes its best evidenced title match. Grade topic alignment at 50 for a controlled title phrase and 75 only when the student's interests share that phrase and an additional distinctive term. Grade background at 25 for a documented academic field, 50 for a skill or experience and 75 for a project, thesis or publication with the same phrase. Absent evidence earns zero. Scores use the existing 65/35 half-up rule. This conservative title-only rubric does not award 100 on either axis. Sort by fit, topic, verified status and stable author ID. Show unrated leads separately by label when no title supports a score. Never use publication count or opportunities to determine fit.

The [registry](../apps/api/rasaischolar/official.json) and [scholarship catalogue](../supabase/seed/routes-v1.json) are versioned public data. Opportunities require explicit, dated, scoped evidence. None of the four initial faculty records substantiated a current opening. Grants, calls for students, international eligibility and an individual scholarship route each have separate meaning. The signed-in selection endpoint saves only eligible match IDs. No live outreach job is admitted yet.

## Phase 4 public research path

Discover → authenticated Next proxy → FastAPI → PostgreSQL job → leased LangGraph worker → authenticated production W01/W02 → OpenAlex works → validated receipt → checkpoint, activity and results → owner-scoped polls and detail. The worker alone talks to Cloud. The API and worker require explicit enablement. The fixture graph remains the default and never falls through to a provider.

The live graph plans from an immutable objective. It chooses a typed LangChain Runnable for each transition, with a separate request boundary for remote work. W01 starts with the first selected topic. Fewer than five distinct leads can trigger up to two unused selected or related queries. W02 groups up to five exact author and institution pairs by query topic. Incomplete, ambiguous or exhausted operations can leave a partial result. The projection prioritizes paper availability, direct topic hits, count and stable identifiers. There is no inference about faculty position, funding, eligibility, recruiting or contact. Verified ranking is deferred.

[Integration contract](integration-contracts.md) · [storage](data-model.md) · [deployment and recovery](../workflows/n8n/README.md) · [observations](phases/phase-4.md). Older diagrams below include planned capabilities.

## Phase 3 implementation boundary

The signed-in Discover, Runs, Shortlist and Overview now use owner-scoped state. The public preview stays synthetic. Local Supabase Auth and PostgreSQL are real. The research catalog and planner decisions are deterministic fixtures, with no provider client or runtime n8n mock. See the [evidence](phases/phase-3.md) and [external gate](phase-3-readiness.md). The diagrams below also describe future live work.

1. Next uses the existing same-origin session boundary. FastAPI locks the active account and checks the supplied UUID against its current confirmed revision inside admission. The queued objective is independent of later preference edits. Owner, job type and request key identify a submission. Reusing a key with a different payload conflicts.
2. One local worker claims a due or expired job through a non-login dispatcher. The worker checks the lease generation and database clock on every stage. Each pure node, budget update, sanitized event and synchronous checkpoint commit together. No remote I/O belongs inside this transaction. A recovered thread resumes with null input from the last saved step following the [LangGraph persistence contract](https://docs.langchain.com/oss/python/langgraph/persistence).
3. The LangChain planner takes only coverage counts, missing evidence, remaining strategy and refinement state. A typed local Runnable supplies the default policy. The output must pass a closed action schema and a deterministic permission check. Model and external consumption stay zero. Four typed local tools receive enums, counts and synthetic IDs. Profile skills and projects are read locally from the pinned revision for scoring outside the serialized graph state.
4. Direct matches can finish without refinement. Weak coverage can trigger a related topic search, and missing affiliations can trigger a targeted roster check. Ranking uses half-up 65% topic and 35% experience. Topic grades below 50 are excluded. Ties use higher topic grade then stable fixture ID. Funding, recruiting, eligibility and contact are separate. No synthetic verification can authorize real outreach.
5. Research permits three fresh submissions per rolling hour per owner, three searches, two total refinements, sixteen tool attempts, two retries, twenty screened faculty and ten results. At most three papers per match pass a rolling three-year filter. A 900-second deadline includes queue time with a 15-second finalization margin. Safe transient failures requeue with bounded exponential delay and jitter. Explicit retries inherit the original budget and deadline. Cancellation takes effect between atomic nodes. Provider reservations and ambiguous remote write recovery remain future gates.

### Approved external boundaries

The owner approved a server-side Gmail grant managed by FastAPI, with the browser returning to the same development host at `http://127.0.0.1:3000/api/oauth/gmail/callback`. A future dedicated Next.js handler must bind the browser session and relay the authorization response safely to FastAPI. The current proxy rejects this traffic. The grant is separate from Supabase sign-in. W04 is an independent outbound authenticated HTTPS exchange using the original response channel. There is no public inbound endpoint or shared Google connection.

The [offline check](../apps/api/rasaischolar/provider_check.py) inspects the root file on demand. Only that command uses the five provider fields. No runtime provider client is constructed. OpenAlex belongs in dedicated n8n Bearer Auth storage for W01/W02. See [configuration evidence and limits](phase-3-readiness.md).

## Phase 2 runtime

The public landing and synthetic /preview remain available without login. Next.js on loopback checks the account before rendering workspace pages. Same-origin handlers exchange credentials with local Supabase Auth on port 9999 and forward bearer tokens to FastAPI on 8000. The browser receives HttpOnly access and refresh cookies plus a random login context. Only FastAPI talks to the private Postgres schema as rs_api. Confirmed details are read under that owner. No research or Gmail operations run from the preview.

The parser reads a single PDF through a bounded child process. Pydantic validates deterministic proposals. The browser keeps unsaved edits in memory. A separate confirmation transaction appends a revision. Job admission now calls `store.require_current_profile` in the job-creation transaction and retains its exact revision ID. [Phase 2 evidence and limits](phases/phase-2.md).

Phase 0 design for approval · PRD v3.0, pp. 1–9 · controlled non-commercial portfolio MVP

A Pakistani applicant aged 18+ should be able to explain why a supervisor fits, which claims are still uncertain, and exactly whose mailbox receives a draft. A final-year BS applicant can use projects in place of publications. An MS graduate can trace thesis overlap to recent papers. Neither needs to supply sensitive identifiers. The first subjects are CS, software engineering, AI, ML, NLP and related computing fields in China, South Korea and Japan.

## Components and trust boundaries

~~~mermaid
flowchart LR
  subgraph Client["Student device"]
    U["Browser"]
  end
  subgraph Local["Local development host"]
    N["Next.js App Router"]
    A["FastAPI services"]
    P["Restricted PDF process"]
    W["One worker · same API package"]
    L["LangGraph + LangChain"]
    M["Local private model"]
    D["Draft-only Gmail adapter"]
  end
  subgraph Data["Supabase"]
    S["Auth"]
    B[("Postgres · RLS + private schemas")]
  end
  subgraph External["External providers"]
    G["Gemini · permitted evaluation only"]
    H["n8n · authenticated W01–W04"]
    O["OpenAlex + approved sources"]
    E["Google OAuth + Gmail"]
  end
  U --> N
  N --> A
  N --> S
  A --> S
  A --> P
  A <--> B
  W <--> B
  W --> L
  L --> M
  L -.-> G
  L <--> H
  H --> O
  W --> D
  D --> E
  A --> E
  U --> E
~~~

- `apps/web` owns English-first presentation, same-origin route forwarding, Supabase SSR sessions and typed reads. Server components load private views uncached. Client islands handle file selection, editable forms, progress polling, filters and explicit selection. Only owner-safe fields cross to the browser.
- `apps/api` separates HTTP/auth dependencies, Pydantic contracts and domain services from I/O adapters. API and worker are two entry points in one codebase. No long work in request background hooks. Share bounded HTTP/DB clients per process, use separate per-operation transactions. Parser runs outside the event loop. Typed settings reject dangerous combinations at startup.
- PostgreSQL is the queue, authoritative timeline and result store. LangGraph alone chooses research transitions. LangChain encapsulates model adapters, structured assessments, prompt versions and typed tools. n8n has fixed retrieval/coordination workflows. No Redis, Celery, vector index, separate agent service, public backend or management API needed.
- `supabase/migrations` owns ordered SQL and grants. `supabase/seed` contains reviewed public records. `workflows/n8n` holds sanitized, versioned exports. `tests/{fixtures,integration,e2e}` separates synthetic data, integration evidence and browser checks. These are future paths.

## Onboarding and revision boundary

~~~mermaid
sequenceDiagram
  actor S as Student
  participant UI as Next.js
  participant A as FastAPI
  participant P as Local parser
  participant DB as Supabase
  S->>UI: Register, attest 18+, consent, sign in
  UI->>DB: Supabase Auth
  UI->>A: Session JWT and consent version
  A->>DB: Verify principal and record consent
  opt Text CV supplied
    UI->>A: Upload for extraction
    A->>P: Check bytes and parse within limits
    P-->>A: Local facts and redacted academic text
    A->>A: Structure permitted fields and validate
    A-->>UI: Editable proposals or recoverable error
  end
  S->>UI: Review, correct or enter manually
  UI->>A: Explicit confirmation with base revision
  A->>DB: Append revision and advance pointer atomically
  DB-->>A: Confirmed revision
  A-->>UI: Revision ID and confirmation time
~~~

Raw bytes, extracted text and unconfirmed proposals expire with processing or the form. Parse stated name, email and country locally. Education includes degree, field, institution, graduation precision (year or date), grade and original scale. Keep skills, roles, internships with dates, described projects, thesis, declared interests, publications with DOI/URL, awards, certifications, competitions and professional links. Use repeatable typed groups. Missing values stay null, ambiguous fields need a choice or clearing, inferred topics require opt-in. Never infer nationality, grade scale, achievements or preferences. A replaced file requires review again. Save confirmed facts with minimal per-field origin (local, reviewed suggestion, corrected, manual) and timestamp. On concurrent edit return a conflict and preserve input. Historical runs retain their revision. New searches require the current confirmed revision. Show revision on historical outreach and require explicit agreement to that snapshot or a new run.

## Research and durable progress

~~~mermaid
sequenceDiagram
  participant UI as Next.js
  participant A as FastAPI
  participant DB as Postgres
  participant W as Worker and LangGraph
  participant H as n8n
  participant X as Sources
  UI->>A: POST /runs with confirmed revision
  A->>DB: Authorize and reserve job
  A-->>UI: 202 and run_id
  W->>DB: Lease job, load revision and checkpoint
  loop While evidence needed and within caps
    W->>W: Plan or refine with constrained tools
    W->>DB: Reserve budget and record attempt
    W->>H: Authenticated batch W01, W02 or W03
    H->>X: Fixed allowed requests
    X-->>H: Public results or failures
    H-->>W: Typed results with provenance
    W->>DB: Upsert public facts, persist private progress
  end
  W->>DB: Commit ordered matches, final status and event
  UI->>A: Poll run, events and matches
  A-->>UI: Authorized snapshots and gaps
~~~

### Graph contract

| State group | Serializable values and update |
|---|---|
| Immutable | UUID run, owner, revision, objective snapshot (country, degree, intake, declared topics, funding preference), schema, source-registry, prompt, rubric and model versions, deadline |
| Plan | Stage enum, validated terms and tool choice, tried strategy hashes, next action and short reason code. Single writer replaces stage |
| Working set | Ordered map of candidate key to public ID, screen disposition, paper/evidence IDs. Merge by stable key, union IDs, preserve conflicting evidence separately |
| Control | Last committed step, checkpoint/thread ID, operation receipts, attempts by operation, refinements, remaining time/calls/tokens/executions, cancellation signal. Reload authoritative counters from DB, never add them again on replay |
| Output | Structured topic/skills grades, short grounded reasons, evidence gaps, eligibility, ordered match IDs and sanitized errors keyed by step. Runtime secrets, clients, CV text, draft bodies and hidden reasoning excluded |

~~~mermaid
flowchart TD
  P[Plan] --> D[W01 discover]
  D --> K[Normalize and deduplicate]
  K --> V[W02 recent papers and W03 official checks]
  V --> A[Assess relevance and gaps]
  A -->|Too few relevant results| R[Refine within remaining budget]
  A -->|Material identity or source gap| R
  R -->|New terms or seed subset| D
  R -->|Specific missing evidence| V
  A -->|Sufficient or no useful step| F[Validate and rank]
  R -->|Repeated strategy or cap| F
  F --> S[Persist complete or partial]
~~~

Proposed policy for testing. Plan from sanitized topic vocabulary, degree and seed IDs. A structured model suggests search terms and chooses among permitted actions. Reject unsupported tools, repeats and arguments outside the registry. Prefer targeted verification when it could change eligibility for a strong match. Below five supported matches, allow a new synonym or seed subset if it can help. At five or more, stop when no material gap remains. Reduce results if needed. Cap all refinements at two combined, including targeted checks. Hard guards before each node override model requests. Log reason codes such as `missing_affiliation`, counts and tool durations. Test direct finish, alternate search, targeted verification and exhausted paths. See [budgets](n8n-runbook.md).

### Identity, evidence and ranking

1. Default one destination per run, choose any of CN/KR/JP. Screen a target 15–20 distinct candidates total, hard maximum 20 across attempts. Resolve author and institution IDs on the same authorship. An author is a lead until official faculty or lab role and current affiliation corroborate identity. Compare names including transliterations, field, institution, ORCID when supplied and paper links. Quarantine conflicting namesakes. Collapse aliases only on corroboration. Never merge on name alone.
2. Require supported academic identity and topic evidence to rank. Normalize DOI then work ID, confirm title, author link, institution context and date within the rolling last three years. Use at most three recent relevant works per candidate. Show title, DOI or stable URL and abstract-only or metadata-only flag. No unsupported full-text claims. Official profile email must be explicitly associated with that person, never derived from a domain pattern.
3. Store source publisher, canonical HTTPS URL, short supporting excerpt, checked UTC timestamp, category, match basis, publication/validity dates when present. Recheck after 30 days or sooner on expiry. Show stale, unavailable, contradictory or unknown explicitly. Preserve date-stamped history even if a new check changes status, subject to source removal. Recheck current eligibility before drafting.
4. Proposed auditable rubric for each axis uses 0/25/50/75/100. Topic progresses from unrelated to adjacent field, shared subtopic, directly shared problem, then problem plus method. Experience progresses from no documented overlap through related coursework, relevant skill, demonstrated project, then directly applicable research or project result. Require confirmed field and evidence references for positive grades. Missing evidence is unknown, never impute a positive score. If either assessment cannot be supported, hold for verification. A documented lack of demonstrated experience can score zero with an explicit explanation. No publication requirement. Compute `round_half_up(0.65 × topic + 0.35 × experience)` deterministically, break ties by topic then stable professor ID. Proposed minimum topic 50 for qualification, tune only after recorded evaluation. Persist at most ten, aim 5–10, explain shortfalls. No admissions prediction.
5. Keep funded student opening, active grant and unknown funding separate from recruitment indicated, not accepting or unknown, international eligibility, scholarship eligibility and contact verification. A grant or paper proves no vacancy. A current official position needs an explicit offer. Known conflicts and non-acceptance block outreach. One route's ineligibility only closes that route unless it also rules out supervision. Unknown funding stays unknown. Display route checklist independently of rank.

## Outreach and failure boundary

~~~mermaid
sequenceDiagram
  actor S as Student
  participant UI as Next.js
  participant A as FastAPI and worker
  participant DB as Postgres
  participant H as n8n W04
  participant G as Google
  S->>UI: Select eligible contacts and connect own Gmail
  UI->>A: Start separate OAuth flow
  A-->>S: Google consent redirect
  S->>G: Authorize controlled account
  G-->>A: Browser redirect with code and state
  A->>G: Exchange code and verify account binding
  A->>DB: Encrypt tokens for owner and connection version
  S->>UI: Confirm recipients and Generate drafts
  UI->>A: POST /outreach
  A->>DB: Validate selection and reserve unique jobs and slots
  A-->>UI: 202 and job_id
  loop Each explicitly approved item
    A->>A: Ground, generate, check and reauthorize
    A->>H: Opaque validated item and one-time challenge
    H-->>A: Reject or return scoped coordination receipt
    alt Authorized, checked, still eligible
      A->>DB: Consume receipt and mark writing
      A->>G: users.drafts.create for bound user
      G-->>A: Provider ID or uncertain outcome
      A->>DB: Created with ID or reconciliation required
    else Check failed or approval invalid
      A->>DB: Needs review, blocked or cancelled
    end
  end
  UI->>A: Poll per-item status
  S->>G: Open Gmail, review, edit and send manually
~~~

LangGraph outreach branch runs grounding → generation → claim checks → one regeneration at most → coordination → isolated write. Use one or two verified papers, official lab context and confirmed experience. The model cannot set recipients or write to Gmail. Details in [contracts](integration-contracts.md) and [privacy](security-and-privacy.md). No shared credential, attachments, send operation or inferred delivery.

## Job semantics and recovery

- Transactionally authorize and enqueue, allocate idempotency key and append sequence 1. One active research job globally initially. FIFO eligible jobs, short `FOR UPDATE SKIP LOCKED` claim, fencing generation and 60 s lease renewed independently every 15 s. Release locks before I/O. Rate-limit admission and reject saturation with retry advice.
- `queued → running → completed | partial | failed | cancelled`. Cancel queued immediately. Mark running cancellation requested, check between batches and before writes. After a provider call begins preserve any success or uncertainty, cancel only unstarted work. A completed search may legitimately find zero. Partial requires a persisted useful subset or explicit verified coverage with material gaps. Fatal failure without useful work is failed. Mixed outreach results are partial with item outcomes. Never overwrite approved facts on errors.
- Persist each stage and attempt with unique operation identity, sanitized event, budget debit and result refs. Use Postgres-backed LangGraph checkpoints with synchronous durability, UUID thread per job and owner-authorized lookup. Checkpoint writes may lag domain commits. On restart fence the old lease, consult receipts, reuse committed outcomes and reconcile progress before replay. Never infer provider failure from a missing checkpoint. Unknown write status goes to review, including process failure after dispatch.
- On shutdown stop claims and checkpoint safe work. Resume only nonterminal, unexpired safe steps. Explicit retry links to prior job, honors original objective, deadline and cumulative caps for resume. Require a fresh confirmed request for a new budget. DB clock enforces deadlines across restarts. Distinguish queue time and total elapsed time. See [schema](data-model.md) and [tests](evaluation.md).

## Phase 7 evidence path

A confirmed revision supplies project, thesis, research, skills and field evidence **locally**. Only the public search constraints and academic identifiers reach W01 and W02. W02 intersects keys in the [OpenAlex works metadata](https://help.openalex.org/data/works/attributes/) with a fixed vocabulary. It never reconstructs text. Zero to eight distinct terms accompany abstract-backed papers only. The default empty list preserves older receipts. The API validates the list before checkpointing. No new database permission, table, private inference call or credential was needed.

The [scorer](../apps/api/rasaischolar/ranking.py) requires a topic in a recent title. It excludes research notices, known deposit patterns and disputed attributions. Repeated independent titles and interest-specific domain evidence each add a quarter of the topic scale to its base half. Generic language and uncorroborated materials labels cannot supply that bonus. Direct experience gains more credit than a shared domain alone. Topic and experience retain 65/35 weighting. Contact, funding and openings do not affect fit. Corrections and title duplicates cannot corroborate a paper. A narrow publisher conflict register protects both fresh projections and existing selections. It cannot detect every name collision.

[W03](../workflows/n8n/RS-W03.json) and the local [registry](../apps/api/rasaischolar/official.json) cover eleven fixed sources. Degree-specific supervision constrains the use of a public contact. An unavailable profile never grants eligibility. Public HTTPS reads stay outside transactions. See the [coverage results](phases/phase-7.md) before interpreting these scores as a measure of discovery quality.
