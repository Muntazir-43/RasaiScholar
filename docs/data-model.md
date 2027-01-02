# Data model and transaction boundaries

See the [release ER diagram](runtime.md#physical-relationships) and the [six applied migrations](../supabase/migrations). Later design sketches below are historical. Matches and evidence are nested in job results. Scholarship and institution catalogs are versioned files.

## Phase 6 · [Durable review and write guard](../supabase/migrations/20270101060700_draft_review.sql)

The four new tables use forced owner RLS with deletion cascades. The API stores the single-use, session-bound oauth_attempt and an encrypted mailbox keyed by owner and unique provider subject digest. A version change invalidates old requests. Each review is bound to the exact run, match and revision. It expires after 30 minutes and can be regenerated once. The job payload contains a digest of approved edits. The encrypted snapshot lives in draft_guard with distinct approval, item, challenge, mailbox and optional provider ID. A partial unique index prevents another active write for that owner, professor and revision. Cancelled or refused pre-write reservations can release this duplicate guard. They still count toward the Pakistan calendar day. Uncertain results retain the guard. The status API never returns provider IDs or message bodies.

## Phase 5 · Selection and official evidence

[Migration 20261231165724](../supabase/migrations/20261231165724_verified_selection.sql) adds W03 to the worker-only receipt table and a maximum-five UUID array to each research job. Nonempty selections require a terminal live research row. Only the API receives the new column update grant. Existing owner policies, account deletion fence, forced RLS and cascading deletion continue to apply. The API locks the account and job, resolves IDs against its persisted results and recomputes eligibility. No separate recipient table or mail queue is created.

Job projections carry separate identity, evidence, topic and background scores, supporting work ID, selection state, availability and contact labels. Official response reuse is owner-scoped, exact batch and registry version only, for at most 12 hours within the same UTC date. Local profile inputs are used to compute categories. They never enter W03. The fixed scholarly routes are read from a versioned seed on API startup. Reassess route dates and evidence age at read time.

## Phase 4 local persistence

[Migration 20261231104027](../supabase/migrations/20261231104027_live_research.sql) adds a constrained job mode, default fixture, and forced-RLS `rs_private.public_read`. Only the worker can reserve and finish a receipt. Owner and job form a cascading foreign key. Per-job operation and attempt are unique. The worker locks the lease, charges the worst-case batch and commits the reservation. PostgreSQL is idle during HTTPS. The same generation must still own the running job to finish the row. A subsequent local node consumes that receipt and checkpoints in the same transaction as the step and budget. An unresolved reservation after a crash stops with INTERRUPTED. Owner cancellation or deletion prevents a late response from reviving the job.

Successful receipts may be reused by the same owner for the identical registry version, tool and exact payload for up to 12 hours within one UTC date. Original source timestamps survive reuse. Job results keep OpenAlex author, institution and work IDs, links and bounded public metadata. No new global person directory. The independent ignored SQLite file records only time, day, reserved request count, observed credits, remaining balance and cooldown. It protects a single local installation across disposable database resets. It cannot observe independent Cloud use.

## Phase 3 deployed locally

[Migration 20261230162421](../supabase/migrations/20261230162421_research_jobs.sql) adds four private relations. The more detailed normalized entities below describe planned live data.

| Relation | Identity and consistency rules |
|---|---|
| rs_private.preferences | One editable objective per account. Submission copies the validated objective. |
| rs_private.job | Owner/revision composite FK, unique owner/kind/request key, one child per retry, same-owner source run, one global running slot. Bounded immutable terminal projections in JSONB hold up to ten fixture matches or five item statuses. |
| rs_private.step | Job and increasing sequence, owner FK, timings, counts, tool, purpose, safe outcome and budget snapshot. Append inside the job transaction. |
| rs_private.command | Owner/key maps cancel or retry to its source and result. Account and job locks serialize decisions. |
| rs_graph | PostgresSaver 3.3.1 migration level 9. Checkpoints, writes and blobs reference a unique job thread and cascade with account deletion. Validate saver schema before any upgrade. |

All owner data has forced RLS. API and worker roles have separate grants. Only the worker may execute the fixed-search-path claim function owned by a restricted non-login dispatcher. It returns a job ID, subject and increasing epoch. Worker checkpoint access also requires a matching thread, active job, epoch and unexpired lease. The 60-second lease renews on each committed node. The API cannot read serialized checkpoints. The local harness provisions random logins and grants neither runtime role table ownership.

## Implemented through Phase 2

[Migration 20261230065401](../supabase/migrations/20261230065401_profile_confirmation.sql) adds an owner-scoped unique request key and same-owner base revision reference. Existing records may have null keys. New API confirmations require a UUID key. Lock the account, resolve an exact replay or reject a changed request, compare the current pointer, insert a new revision and update that pointer in one transaction. The API role cannot edit saved revisions. Forced RLS applies the verified owner from transaction-local rs.owner_id. Restrictive policies hide profile rows, deny inserts and prevent clearing deleting_at during erasure. Hard deletion of the Auth subject cascades to the account and revisions.

Logical schema for review. No database objects created. All application IDs are UUIDs unless a natural key is shown. Dates and deadlines retain source precision and timezone. Audit instants use UTC timestamptz. Every private child carries owner_id with a composite foreign key to its parent's unique (owner_id, id). IDs alone confer no access.

~~~mermaid
erDiagram
  AUTH_USER ||--o| ACCOUNT : owns
  ACCOUNT ||--o{ PROFILE_REVISION : confirms
  ACCOUNT ||--o| PREFERENCES : edits
  ACCOUNT ||--o{ JOB : queues
  JOB ||--o{ STEP : records
  JOB ||--o{ CHECKPOINT : resumes
  JOB ||--o| SEARCH_RUN : specializes
  PROFILE_REVISION ||--o{ SEARCH_RUN : anchors
  SEARCH_RUN ||--o{ CANDIDATE : screens
  PROFESSOR ||--o{ CANDIDATE : resolves
  INSTITUTION ||--o{ AFFILIATION : documents
  PROFESSOR ||--o{ AFFILIATION : holds
  PROFESSOR ||--o{ AUTHORSHIP : writes
  PAPER ||--o{ AUTHORSHIP : credits
  CANDIDATE ||--o| MATCH : qualifies
  MATCH ||--o{ MATCH_EVIDENCE : cites
  EVIDENCE ||--o{ MATCH_EVIDENCE : supports
  MATCH ||--o{ MATCH_ROUTE : presents
  ROUTE ||--o{ MATCH_ROUTE : applies
  JOB ||--o| OUTREACH : specializes
  OUTREACH ||--|{ DRAFT_ITEM : contains
  MATCH ||--o{ DRAFT_ITEM : selected
  PROFILE_REVISION ||--o{ DRAFT_ITEM : binds
  ACCOUNT ||--o{ OAUTH_CONNECTION : authorizes
  OAUTH_CONNECTION ||--o{ DRAFT_ITEM : scopes
~~~

## Owner records

| Relation | Minimum columns beyond keys and creation/update time | Constraints and access |
|---|---|---|
| account | auth subject, consent version/time, adult attestation time, current revision, deletion state | Subject PK linked to auth.users. No DOB. Guard active account on every operation |
| profile_revision | number, validated typed facts JSON, provenance, confirmed_at, schema version | Unique owner + number. Append-only except erasure. Same-owner current pointer, compare and swap on confirm |
| preferences | country, degree, topics, intake, funding, version | One current per owner. Separate from extracted facts |
| job | kind, request key and payload digest, state, queued_at, deadline, lease_until, generation, worker, next_attempt, cancellation, stage, counts, budget, terminal reason, retry_of | Unique owner + kind + key. One active research lease. Job type and subtype agree |
| search_run | job PK, revision, objective snapshot, source/rubric/model/prompt versions, mode | Immutable inputs. Owner and revision checked together |
| step | job, sequence, stage, tool, operation key, attempt, reason code, started/finished, latency, counts, usage, result refs, outcome, safe error | Unique job + sequence and job + operation + attempt. Append-only timeline, distinct retry attempts |
| candidate | run, source key, resolved professor when known, disposition, alias basis, gaps | Unique run + canonical key. Unresolved leads stay private and cannot rank |
| match | candidate, professor, run, rank, assessments, score, explanation, funding/recruiting/international/contact states | Unique run + professor and run + rank. Rank 1–10, component/total bounds 0–100. Enforce candidate/run/professor consistency |
| match_evidence, match_route | match, evidence or route version, role, paper link if applicable, eligibility/result at check | Unique link per version and role. Store snapshot references, prevent silent re-ranking |
| outreach | job PK, run, revision, confirmation time, selected-set digest, connection version | One run per request. Persist only submitted selections |
| draft_item | outreach, match, professor, revision, request key, connection, approved contact evidence/version, checker state, regeneration count, content digest, write state, provider draft ID, last error | Unique owner + professor + revision + request key, unique outreach + match and connection + provider ID when present. Composite references bind selection to run/revision. Created requires ID |

## Protected operational data

| Relation | Protection and use |
|---|---|
| oauth_connection | Owner, provider subject, masked account label, approved scopes, version, ciphertext, nonce, key version, expiry, revoked_at. One active Gmail binding per owner. Prevent concurrent cross-owner reuse in controlled tests. Tombstone revoked links without tokens |
| oauth_attempt / coordination_receipt | Separate single-use states bound to owner, session, action, expiry, consumed time. Protect PKCE verifier. W04 additionally binds job item, approval digest and attempt. Atomic consume |
| job_thread / checkpoint | Job-to-thread map with owner, schema and last stage. Isolated LangGraph saver tables including writes/blobs, no browser grants. Delete all namespaces by thread on erasure. Reference domain IDs only |
| operation / allowance | Unique job + logical operation, attempt and outcome. Lock per-owner day row and global vendor bucket before reservation. Store counts, resets, spent, reserved, observed provider delta and uncertainty. No credentials or payloads |
| deletion_task | Idempotent erasure steps, opaque subject until complete, short-lived status receipt. Delete identifying references on completion |

## Shared professional facts

Read through approved projections only. No private queries, user IDs, profile similarities or draft text in shared records. Writer is restricted to the ingestion/maintenance role.

| Relation | Keys, history and provenance |
|---|---|
| institution / source_registry | Country, name, unique OpenAlex institution ID, aliases. Registry version, reviewed canonical host/path, policy, source type, permitted selectors, last check, disabled flag |
| professor / affiliation | Unique authoritative external ID, normalized names, supplied ORCID where available. Version affiliations by institution, role, validity and evidence. Official professional address linked to contact evidence only |
| paper / authorship | Unique work ID and partial unique normalized DOI where present, title, publication date, stable link, access level and publisher. Unique paper + professor, source author ID and affiliation context |
| evidence | Versioned assertion, typed subject links (professor, institution, paper or route), publisher, canonical URL, checked_at, valid_until, snippet, identity basis, type, status and fingerprint. Require relevant FK per type. Index subject/type + descending checked_at |
| route | Versioned route code, country, sponsor, degree, intake, funding type, nationality/eligibility terms, application path, letter rule, nullable deadline, evidence URL, checked_at. Unique code + version |

## Enforcement

- Place private runtime tables in unexposed schemas. Enable RLS on private records. Use explicit grants and owner policies on reads and writes with both USING and WITH CHECK. API uses a dedicated non-owner role without BYPASSRLS. Install verified subject transaction-locally before queries, reset via transaction end. No direct client writes to confirmed facts, jobs, selections, tokens or results. Enforce state transitions in guarded services and SQL constraints. Test under actual roles.
- Worker claims via narrowly granted queue routine with fixed search path and explicit parameters. Recheck owner, active state and lease generation at commit. Restrict saver, token and quota roles independently. Keep privileged maintenance and Auth deletion separate. Deny anon and authenticated Data API access to internals. No reliance on UI filters.
- Index job(state, next_attempt, queued_at) for ready rows, running lease expiry, owner + descending created_at history, job + sequence, match(run,rank), step receipts and owner FK paths. Add partial uniqueness for a running research job. Inspect query plans on representative seeds. Start small pools (API 3, worker 2 plus saver 1) and reduce to account capacity.
- Confirm, enqueue, select/reserve, consume-before-write and finalize are separate short transactions. Derive selection count from distinct matches. Lock the daily bucket, reject overflow as a unit, insert items and reservations together. A duplicate key with identical digest returns existing IDs, a changed digest conflicts. Keep a pending/uncertain write guard across different keys. Never hold a lock over Gmail.
- Migrate by version with a single runner on an authorized disposable target. Start with roles, account/revision and foundational grants, then job, ingestion and outreach migrations as features land. Verify clean apply, second application as no-op, rollback or forward repair, and owner isolation. Use additive changes, backfill and verify before tightening. Review saver setup SQL against the locked release. No destructive reset of existing data.
