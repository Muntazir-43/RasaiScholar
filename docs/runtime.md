# RasaiScholar runtime

[Overview](../README.md) · [Windows setup](setup.md) · [Six migrations](../supabase/migrations) · [Contracts](integration-contracts.md) · [Implementation history](architecture.md)

This is the executable design at the Phase 8 release. The earlier design documents record decisions over time. The controlled demo runs on one Windows machine. The browser talks to Next.js, the API verifies the user and admits work, and a separate process leases one job at a time. PostgreSQL holds both the queue and graph state. No external broker, vector store, always-on hosting or model inference service is required.

## Components and trust boundaries

Teal components run locally. Amber services are optional outbound integrations. Solid data paths include the local demo. Dotted paths require separately enabled integrations. The Gmail connection also needs browser consent, shown below. MCP is development tooling and has no role in handling an applicant's request.

```mermaid
flowchart TB
    UI["Next.js workspace<br/>same-origin API proxy"]
    AUTH["Supabase Auth<br/>loopback"]
    API["FastAPI<br/>JWT, ownership and admission"]
    PDF["Local PyMuPDF<br/>editable proposals"]
    DB[("PostgreSQL<br/>private rows + checkpoints")]
    W["One Python worker<br/>LangGraph + LangChain"]
    FX["Local fixtures"]
    O["Reviewed university pages"]
    N["n8n webhooks<br/>W01 + W02"]
    V["W03<br/>verify fragments"]
    C["W04<br/>approval receipt"]
    G["Gmail API<br/>draft only"]

    UI <-->|session| AUTH
    UI <-->|requests and polling| API
    API <--> PDF
    API <-->|rs_api| DB
    DB <-->|rs_worker| W
    W --> FX
    W -. public queries .-> N
    N --> OA["OpenAlex"]
    W -. bounded HTTPS .-> O
    W -. public evidence .-> V
    W -. opaque identifiers .-> C
    W -. authorized test only .-> G
    classDef local fill:#e6f7f5,color:#123f3d,stroke:#448982
    classDef remote fill:#fff4df,color:#593d13,stroke:#b38534
    class UI,AUTH,API,PDF,DB,W,FX local
    class O,N,V,C,G,OA remote
```

| Runtime | Actual responsibility |
|---|---|
| [Next.js proxy](../apps/web/app/api/%5B...path%5D/route.ts) | Same-origin session, CSRF and context checks, server-side forwarding. Tokens stay out of client JavaScript. No browser database access |
| [FastAPI](../apps/api/rasaischolar/main.py) | Typed HTTP resources, authenticated owner context, upload limits, validation, idempotent job admission and status |
| [Worker](../apps/api/rasaischolar/worker.py) | Lease, generation checks, persisted steps and safe resume. Remote requests occur between short transactions |
| [Fixture graph](../apps/api/rasaischolar/research.py) and [live graph](../apps/api/rasaischolar/live.py) | Conditional strategy, evidence checks and stop decisions. A fixture run uses fictional academics and local tools. A live run invokes typed, bounded public tools |
| [Writing](../apps/api/rasaischolar/writing.py) | LangGraph and LangChain compose and check copy deterministically. The [Gemini experiment](../scripts/phase6_public_eval.py) uses fixed synthetic themes in isolation |
| [Integration adapters](../workflows/n8n/README.md) | Authenticated HTTPS, fixed task contracts and short-lived correlations. No independent n8n agent loop or inbound tunnel |

## Account, upload and confirmation

```mermaid
sequenceDiagram
    actor Student
    participant Web as Next.js
    participant Auth as Supabase Auth
    participant API as FastAPI
    participant Parse as Local parser
    participant DB as PostgreSQL
    Student->>Web: Register or sign in
    Web->>Auth: Local session
    Auth-->>Web: Session credentials
    Web->>API: POST /account/consent with adult attestation
    API->>DB: Store consent for authenticated owner
    opt Text PDF within limits
        Web->>API: POST /profile/extract
        API->>Parse: Bounded subprocess
        Parse-->>API: Text or controlled failure
        API-->>Web: Editable proposal or manual recovery
    end
    Student->>Web: Correct facts and confirm
    Web->>API: POST /profile/confirm
    API->>DB: Insert revision and advance current pointer
    API-->>Web: Confirmed snapshot identifier
```

The [parser](../apps/api/rasaischolar/extraction.py) processes a text PDF locally. A proposal is not persisted as a confirmed revision. Confirmed profile facts and provenance are private. A later edit creates a revision. Existing runs retain their original snapshot.

## Asynchronous research

```mermaid
sequenceDiagram
    participant UI as Next.js
    participant API as FastAPI
    participant DB as PostgreSQL
    participant Worker as Worker and LangGraph
    participant Tools as n8n
    participant OA as OpenAlex
    participant Uni as Faculty site
    UI->>API: POST /runs with revision, objective and request key
    API->>DB: Validate current owner revision and enqueue once
    API-->>UI: 202 and run ID
    Worker->>DB: Claim lease and load thread
    alt Fixture mode
        Worker->>Worker: Execute local conditional tools
    else Authorized public run
        loop While useful and within budgets
            Worker->>DB: Checkpoint and reserve missing read, commit
            Worker->>Tools: W01 discovery or W02 recent works
            Tools->>OA: Bounded works query
            OA-->>Tools: Public metadata
            Tools-->>Worker: Correlated result
            Worker->>DB: Recheck lease and persist receipt
            Worker->>Worker: Deduplicate and evaluate next step
        end
        opt Exact reviewed author, institution and work
            Worker->>DB: Reserve W03 and commit
            Worker->>Uni: Check policy and read fixed page
            Worker->>Tools: W03 limited public fragments
            Tools-->>Worker: Role and contact verdict
            Worker->>DB: Verify ownership and store receipt
        end
    end
    Worker->>DB: Persist ranking, budget, events and terminal outcome
    loop During and after processing
        UI->>API: GET run, events and matches
        API->>DB: Owner-scoped read
        API-->>UI: Timeline, status and available evidence
    end
```

Polling starts as soon as admission succeeds. The diagram groups polls for clarity. [Limits and conditions](../apps/api/rasaischolar/live.py) can end a search early or schedule a bounded retry. Only an exact eligible match on a terminal live run can enter the selection. A missing contact can coexist with strong fit. [Ranking](../apps/api/rasaischolar/ranking.py) weighs topic alignment at 65% and confirmed experience at 35%. Unknown funding remains unknown.

## Separate Gmail consent and controlled draft

Historical approved path only. Default launch disables Gmail. This diagram describes the outbound W04 response contract. No Gmail credential belongs in n8n.

```mermaid
sequenceDiagram
    actor User
    participant UI as Browser and Next.js
    participant API as FastAPI
    participant DB as PostgreSQL
    participant W as Python worker
    participant N as W04
    participant Google as Google OAuth and Gmail
    User->>UI: Connect Gmail separately
    UI->>API: Start consent
    API->>DB: Bind temporary attempt to owner and session
    UI->>Google: Consent in browser
    Google-->>UI: Loopback redirect
    UI->>API: Forward callback with owner session
    API->>Google: Exchange code with PKCE and verify identity
    API->>DB: Store encrypted grant and version
    UI->>API: Save eligible selection and prepare review
    API->>DB: Check current evidence and store encrypted review
    API-->>UI: Checked local copy for review
    User->>UI: Review recipient and approve final content
    UI->>API: POST /outreach
    API->>DB: Enqueue and reserve unique draft items
    API-->>UI: 202 and outreach ID
    W->>DB: Claim and reserve challenge
    W->>N: Opaque approval references
    N-->>W: Short-lived coordination decision
    alt Coordination allowed
        W->>Google: Validate connected identity
    end
    W->>DB: Recheck authorization, lease, version and evidence
    alt Authorized and unused
        W->>DB: Consume permit and mark writing
        W->>Google: One users.drafts.create
        alt Confirmed response
            W->>DB: Save provider ID and creation status
        else Uncertain result
            W->>DB: Reconciliation required, no blind retry
        end
    else Denied or stale
        W->>DB: Record blocked or failed item
    end
```

The worker owns the provider POST. [Draft controls](../apps/api/rasaischolar/outbox.py) enforce five items per owner per Pakistan calendar day, up to five selected matches, current evidence and one-use authorization. The demonstrated override permitted **one self-addressed draft only**. A fresh checkout cannot renew that permission. Open Gmail targets the connected account's Drafts view. The project has no send operation. A saved draft remains in the user's mailbox after disconnect or local deletion.

## Physical relationships

The diagram groups the six migrations by actual table name. All unqualified application tables are in `rs_private`. The three checkpoint tables are in `rs_graph`. The user anchor is Supabase's `auth.users`. Edges show foreign-key relationships, including optional and composite references. Columns are omitted for readability.

```mermaid
erDiagram
    users ||--o| account : owns
    account ||--o{ profile_revision : records
    account |o--o| profile_revision : current
    account ||--o| preferences : chooses
    account ||--o{ job : owns
    profile_revision ||--o{ job : pins
    job o|--o{ job : source
    job o|--o| job : retry
    job ||--o{ step : logs
    job ||--o{ command : target
    job ||--o{ command : result
    job ||--o{ public_read : reserves
    job ||--o{ checkpoints : thread
    job ||--o{ checkpoint_blobs : thread
    job ||--o{ checkpoint_writes : thread
    account ||--o| oauth_attempt : binds
    account ||--o| mailbox : connects
    job ||--o{ review : research
    profile_revision ||--o{ review : grounds
    job ||--o{ draft_guard : outreach
    profile_revision ||--o{ draft_guard : protects
```

- The account's current pointer is nullable and restricted to the same owner. Revision numbers are unique per owner. The job thread ID derives from its UUID. The queue's unique running index permits one leased job. Commands record cancellation and retry results.
- Matches, evidence and papers are nested in `job.results`. Selected IDs are a UUID array on the job. Outreach progress uses `job.items`. Reviewed copy and approved content are encrypted. The guard records the mailbox **version** without a mailbox foreign key, allowing it to survive a disconnect.
- The graph migration counter has no job foreign key. Curated institutions, reviewed profiles and scholarships are versioned JSON. Quota reservations live in a separate private SQLite ledger. The consumed self-test marker is a private filesystem guard.
- [Schema and enforcement](../supabase/migrations) separate `rs_api` and `rs_worker` with forced RLS on private user records. The disposable launcher supplies temporary logins. Normal teardown drops the scratch cluster. It must never be used as persistent storage.

See [security review](security-and-privacy.md#phase-7-review), [evaluation](results.md) and [recovery](recovery.md).
