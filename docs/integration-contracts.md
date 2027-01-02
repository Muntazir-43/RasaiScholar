# Integration contracts v1

Use the Phase 6, 5, 4 and 7 implementation sections for the effective contracts. The [release sequences](runtime.md) and [actual job routes](../apps/api/rasaischolar/job_routes.py) supersede the early design proposals below. The default fixture demo has no operational Gmail or n8n capability.

## Phase 6 · Active contracts superseding fixture-only behavior

- Gmail status returns availability, masked label, version, remaining capacity and a destination policy. Start requires a local return enum. GET callback consumes owner and session state, then redirects to a fixed local page. DELETE fences and revokes. POST /oauth/gmail/open validates the current version and returns only a Gmail Drafts URL for that account.
- POST /reviews/{run_id} takes revision_id and optional regenerate match UUID. The owner receives checked proposals for the exact saved set. POST /outreach requires explicit approval, revision, run, exact distinct matches, destination policy, current connection UUID, each review ID and the final subject/body. Review digests bind idempotency. Missing, stale, overlapping or unsupported data blocks the batch.
- W04 accepts exactly one opaque operation, request, item, approval and single-use challenge (distinct UUIDv4), attempt 1–3, version 1, tool W04, action create_draft, scope gmail.compose, three true flags and 60-second issue/expiry milliseconds. It returns a decision, correlations, attempt and timestamp on the authenticated connection. FastAPI's worker owns replay control and all mailbox actions. No provider retry. Pre-write failures may be resubmitted with fresh checks and a new reservation. A lost result after consumption is reconciliation_required. Status remains historical even if the user later edits or deletes a draft in Gmail.

## Phase 5 · W03 and explicit selection

- W03 accepts only authenticated HTTPS POST, v1, registry `faculty-1`, opaque UUIDs for operation, run and request, attempt 1–3, issuance and expiry exactly 60 s apart, and one or two source records. One source reserves a policy request and a profile read. Payloads over 4096 characters, duplicates, unknown fields or invalid time windows are rejected. Each record contains source ID, public author, institution and work IDs, the approved identity and role markers and at most one explicit public email. No destination URL, student text, raw HTML or account identity.
- The six-node [export](../workflows/n8n/RS-W03.json) checks the exact tuple and source-specific role marker. The result is professor, conflict or unavailable. The worker rejects mismatched replies, unsupported emails, cardinality errors, stale correlations and replies over 16 KiB. Successful evidence stores the publisher, fixed URL, review time, basis, snippet and official address if present. A role alone cannot authorize selection.
- `GET /runs/{id}/matches` includes the reviewed country routes. `PUT /runs/{id}/selection` replaces the set with `revision_id` and up to five distinct `match_ids`, or clears it with an empty list. Require the authenticated owner, current revision, eligible completed or partial live run, verified professional contact, fresh supporting publication, no explicit exclusion and no duplicate address. Reject the entire request on any invalid member. The Next proxy requires session context and the usual origin checks. The response echoes only the stored IDs. Existing live outreach admission remains closed.

## Phase 4 executable public reads

The authenticated configuration route `GET /runs/config` returns only a live enablement flag. `POST /runs` accepts an explicit fixture or live mode, immutable objective and current confirmed revision. Existing owner, idempotency, retry and deadline rules apply. Status, events and matches preserve source context. A live run is rejected by outreach admission.

[Python wire types](../apps/api/rasaischolar/openalex.py) and the [workflow tests](../workflows/n8n/exports.test.cjs) define version 1, registry oa-1. A POST contains an opaque run_ref, operation_id, unique request_id, tool, attempt, issued_at and expires_at in milliseconds. W01 payload contains country, topic and remaining slots (1–20). W02 replaces remaining with 1–5 distinct author/institution pairs. The receiver resolves the five institution IDs and canonical search terms internally. There is no user-controlled URL. Invalid auth returns 403 and expired envelopes return 400 on the tested deployment.

The client verifies the echoed envelope, bounded JSON size (256 KiB), time, request count, outcome, allowed errors, country registry, pair membership, deduplication, date range and per-author cap. Receipts include usage, raw hits, elapsed time and checked_at. The graph rejects conflicting W02 names. Clock calibration uses an unauthenticated same-origin health HEAD, no redirects, maximum 5 seconds and 180 seconds of skew. Requests have a 60-second validity window. Failure is closed. A public read cannot authorize any write.

## Phase 3 executable surface

[FastAPI router](../apps/api/rasaischolar/job_routes.py) · [Pydantic contracts](../apps/api/rasaischolar/contracts.py) · [generated TypeScript](../apps/web/lib/profile-types.ts). Use `scripts/profile_types.py --check` with the project Python. The planned live contracts below extend this fixture surface.

- All requests require the authenticated active owner. Browser calls use the same-origin /api prefix. Preferences support GET (null until saved) and PUT. Specify CN/KR/JP, MS/PhD, Spring/Autumn, year 2026–2040, funding required/preferred/open and one to eight distinct controlled topics.
- Send a UUID Idempotency-Key on submissions and commands. POST /runs binds revision_id and objective. POST /outreach accepts a run, its current revision, 1–5 unique eligible match IDs, explicit approval and only connection_version `fixture-only`. Both return 202, Location, mode, state, status_url and run_id or job_id with item_ids. An accepted job does not prove provider success.
- GET /runs and /outreach accept an owner cursor and limit 1–50. Read the corresponding /{id} for status. Run /events takes after_seq and limit. Run /matches supports order, contact, funding, eligibility and recruitment, with /{match_id} for one record. Unknown or foreign objects return 404. POST /{id}/cancel or /retry is restricted to permitted states. Unsafe retries return 409.
- Five outreach reservations per owner per Asia/Karachi day, including unresolved items. No free-form recipient. Stale evidence (>30 days), missing grounding, invalid selection and incompatible evidence block admission. Worker fails closed with OAUTH_DISABLED and blocked items. No draft, provider grant, dispatch, or email is produced.
- OAuth GET and DELETE return disconnected/unavailable. A valid start request returns 503 and a well-shaped unbound callback returns 403. The browser proxy omits the callback route. The owner approved the [same-host redirect and outbound W04 response](phase-3-readiness.md). Live handling is deferred.
- The isolated W04 test compares opaque request, operation, attempt, item and challenge within validity. No network transport is registered. Live authentication, one-time consumption, provider receipts and workflow validation remain future work.

Planned interfaces, subject to executable schema tests. Paths below are FastAPI paths. Next.js exposes a same-origin `/api` prefix. Supabase Auth handles registration, verification if enabled, sign-in, refresh and sign-out through server routes. Forward verified-session bearer to FastAPI server-side. Only probes and explicitly validated redirects bypass the standard bearer dependency. Apply origin and CSRF checks at cookie boundaries. Never accept an owner field from a client.

## Implemented Phase 2 boundary

The Next.js server handles POST /api/signup, /api/signin, /api/renew and /api/signout. Browser mutations require the exact loopback Origin and X-RS-Request header. Private operations bind X-RS-Context to the login-specific context cookie. Access and refresh cookies are HttpOnly. The API verifies the bearer and current user. Only the server supplies the owner. Private proxy errors may return only the stable error code.

Consent requires literal adult and consent booleans set to true and version `privacy-v1`. DELETE /account takes the current password and confirmation `DELETE`. HTTP 202 with status deleted follows successful local Auth deletion. A pending fence blocks access until deletion is retried. GET /profile/revisions accepts an optional exclusive `before` revision number and returns up to 20 newest summaries. Confirmation includes origins keyed by field path (local, corrected or manual), the complete facts, review flag, base revision and UUID Idempotency-Key. The editor treats origins as user-reported context. They cannot authorize an action or verify a claim. Generated response types live in `apps/web/lib/profile-types.ts`.

## HTTP surface

JSON except upload and redirects. Pydantic is authoritative, export OpenAPI and derive TS types with a drift check. Reject unknown keys, invalid enums, wrong types, excessive nesting, unsafe links, control characters and oversized payloads. Proposed limits below can tighten on measurement. UUID IDs, ISO 8601 UTC instants, explicit null for unknown, cursor pages default 20 and max 50. Private responses use no-store.

| Operation | Request | Response and invariant |
|---|---|---|
| GET /health, GET /ready | None | 200 process alive, 200/503 DB and schema readiness with safe codes. No vendor calls |
| POST /account/consent, GET /account | adult=true and current policy version, or read | 201 or 200 for repeat, account state without DOB. Require explicit consent before processing |
| DELETE /account | Recent reauthentication and explicit confirmation | 202 erasure receipt. Start deny-access lifecycle immediately |
| POST /profile/extract | One PDF multipart file, ≤5,000,000 bytes | 200 editable typed proposals, uncertainty flags, suggestions and warnings. 413/415/422 or safe parser failure with manual option. No raw text echo |
| GET /profile, GET /profile/revisions/{id} | Current or owned revision | 200 confirmed fields, origins, revision ID and time, or null current. No stored unconfirmed data |
| POST /profile/confirm | Full facts, reviewed=true, base_revision_id nullable | 201 immutable revision. Explicit clear versus omitted. Stale base 409. Idempotent submission |
| GET /preferences, PUT /preferences | Complete objective on write | 200 saved explicit choices. No inferred defaults beyond one-country selection mode |
| POST /runs | revision_id plus objective | 202 run_id, state, mode and status URL. Require active, consented owner and current confirmed revision |
| GET /runs, GET /runs/{id} | Cursor list or one | 200 owner history, real summary counts, stage, timestamps, deadline, budget used/limit, errors, progress, available actions |
| GET /runs/{id}/events | after_seq, limit | 200 ordered events, next_seq, stable dedup by sequence. Reconnect using last seen sequence |
| GET /runs/{id}/matches, GET /runs/{id}/matches/{match_id} | Optional fit order, contact, funding, recruitment and eligibility filters | 200 total, filtered count, immutable scoring, current stale warnings, reasons, papers, official evidence and routes, selection eligibility and block reasons. Validate both path IDs |
| POST /runs/{id}/cancel, POST /runs/{id}/retry | Intent and request key | 202 cancellation requested or safe linked retry, 409 terminal/unsafe/budget exhausted. Resume only authorized steps |
| POST /oauth/gmail/start | Authenticated intent and local return-path enum | 200 consent URL bound to server-side attempt. No client-controlled redirect host |
| GET /oauth/gmail/callback | Browser code, state or denial | Validate session-bound attempt then 303 to clean local status page, strip query and referrer. Never include tokens |
| GET /oauth/gmail, DELETE /oauth/gmail | Read or explicitly disconnect | 200 masked label, state, expiry/reconnect. Disconnect disables immediately and reports pending or completed revocation |
| POST /outreach | run_id, revision_id, distinct match_ids[1..5], connection_version, approved=true | 202 job_id, item IDs and status URL. Validate whole set atomically. Resolve recipients on server. Duplicate request returns same job |
| GET /outreach, GET /outreach/{id} | Cursor history or job | 200 per-item status, professor, reason, observed creation time, masked account, allowed actions and safe Gmail entry. No draft body or token |
| POST /outreach/{id}/cancel, POST /outreach/{id}/retry | Explicit subset and intent | 202 only pre-write eligible items. Recheck selection, connection, status and cap. Never replay an uncertain write |

Bound JSON body to 64 KiB, individual free text ≤2,000 characters, list sizes ≤30 unless stricter. Objective contains country CN/KR/JP, degree MS/PhD, 1–8 topics of ≤80 characters, structured intake year/term and funding preference (required, preferred or open). Route-level requirements and student choices remain distinct. Require degree context and at least one confirmed skill/project for useful grounding, surface missing inputs for outreach without inventing a CV requirement for search.

Require `Idempotency-Key` on queued commands and profile confirmation. Reuse on lost responses and double-clicks. Return Location on accepted jobs. Errors use `{error:{code,message,field_errors,retryable,request_id,retry_after_s}}`. 400 malformed, 401 invalid session, 403 missing consent, 404 absent or foreign object, 409 state/key conflict, 413 oversize, 415 media, 422 validation, 429 cap with Retry-After, 503 unavailable. Never reflect secrets, traces or raw invalid values.

Event fields are seq, stage, tool nullable, purpose_code, outcome, counts, elapsed_ms, started_at, finished_at, error_code, attempts and remaining budget. Poll every 2 s while active, back off to 10 s with jitter, pause hidden tabs, cancel obsolete requests, resume from durable sequence, stop at terminal. Show last observed time when disconnected. No artificial progress.

## Runtime tools

FastAPI worker sends HTTPS POST to configured **production** webhook URLs only. Development MCP is separate. One authenticated endpoint per workflow, TLS verification and independent Header Auth credentials. Reject wrong version or action, unknown fields, invalid correlation, expired nonce and excessive batches. Use high-entropy request IDs. A transport timeout cannot certify the remote workflow stopped.

| Envelope | Required content |
|---|---|
| Request | v=1, tool, request_id, opaque run/job reference, operation_id, attempt 1–3, issued_at, expires_at, registry_version, bounded payload. W04 uses only opaque item and challenge data |
| Reply | v, tool, matching IDs and attempt, outcome ok/partial/error, typed items, item-level safe errors, observed request counts, elapsed_ms, checked_at, usage where available |
| Error | code, retryable, optional retry_after_s, affected opaque key. Allowlist codes including BAD_INPUT, UNAUTHORIZED, EXPIRED, RATE_LIMIT, TIMEOUT, SOURCE_BLOCKED, IDENTITY_CONFLICT, SCHEMA_INVALID, BUDGET_STOP |
| Bounds | Proposed ≤16 KiB input and ≤256 KiB normalized response. Validate content type and bytes before decode. Unknown IDs, extra fields, HTML error pages and malformed 200s fail closed. 200 for typed partial batches, 4xx permanent except 429, 5xx transient only within caps |

Backend persists operation IDs and consumes responses once. Suppress duplicate dispatch via DB reservations. Within n8n validate short TTL, scope, batch and unique keys. For write coordination the backend is the sole atomic replay guard. Public reads may repeat on transport ambiguity and consume quota. Count every attempt. [Runbook](n8n-runbook.md) defines nodes, payloads and proof.

## Draft action

1. Selection creates an immutable approval tuple of principal, run, revision, match, exact professional address evidence, paper IDs, OAuth subject/version, requested action and request key. Revalidate before generation and write. A changed binding, source withdrawal or expired authorization requires fresh user action.
2. LangChain returns subject, body and claim references. Require one or two verified papers, official research context, a specific link to confirmed student work, introduction, supervision/funding question and professional close. Aim 120–200 words. Compare normalized subject/body and substantive sentences across selections. Reject template substitution, generic praise, copied claims, unsupported dates, grant-as-vacancy, invented achievements, private identifiers, attachments and unsafe headers. Verify exact recipient outside model output. Check entailment against cited fields and snippets. If uncertain, block. One regeneration total, then needs_review. Correction requires reviewed facts and renewed approval where changed.
3. W04 success permits the scoped worker action only. Consume authorization and mark writing before the provider call. Construct a single plain-text RFC email, one To, no CC/BCC, address or header control characters, encoded as Gmail message.raw base64url. Submit only `POST /gmail/v1/users/me/drafts` with bound token. Disable automatic POST retries at every layer.
4. Item transitions queued → generating → checking → coordinating → writing → created. Alternatives include needs_review, reconnect_required, blocked, failed, cancelled, reconciliation_required. Persist actual nonempty provider draft ID and connection atomically before displaying success. A lost response, malformed success, uncertain 5xx or crash at writing locks out further creation. Student inspects Gmail manually. Never infer success without a provider ID or scan the inbox. Preserve uncertainty until verified resolution. A confirmed pre-write rejection may be retried safely within caps.
5. Open Gmail links to the verified Gmail HTTPS origin and Drafts view where tested. Display the intended masked account and prompt an account switch if necessary. Avoid guessed per-draft deep links, mailbox index assumptions and automatic sending. Student may edit and attach manually. External deletion or sending does not update the historical creation event.

## Phase 7 compatibility

W02 adds optional `context` to each paper. The default is an empty array for historical results. Nonempty arrays require abstract availability, one to eight unique vocabulary terms and no free text. See [Paper](../apps/api/rasaischolar/contracts.py) and [generated browser types](../apps/web/lib/profile-types.ts). W03 expands its closed source list while keeping the same verification envelope. Degree restrictions are enforced by the local projection. No OAuth, approval, quota bypass or Gmail authority travels in either payload. Workflow storage and authentication rules remain unchanged.
