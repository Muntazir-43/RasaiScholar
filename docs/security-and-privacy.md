# Security and privacy plan

The [release guide](integrations.md) separates the keyless local demo from prior controlled integrations. Do not load real applicant data or reuse consumed authorizations. The release checks cover [Git and bundle exclusions](phases/phase-8.md). No penetration test, durable key management or public deployment assessment is claimed.

## Phase 6 · Google and draft controls

The [server adapter](../apps/api/rasaischolar/gmail.py) uses the [web flow](https://developers.google.com/identity/protocols/oauth2/web-server), [OpenID identity checks](https://developers.google.com/identity/openid-connect/openid-connect), offline access, S256 PKCE, an encrypted verifier and nonce, hashed single-use state, a ten-minute window and validated issuer, audience, signature, email and subject. Require only openid, email and [gmail.compose](https://developers.google.com/workspace/gmail/api/auth/scopes). Compose can also permit sending. The sole message operation in code is [draft creation](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.drafts/create).

Only use a production Next build for consent. No access logs, query logging, traces or screenshots of real OAuth or drafts. The browser callback is restricted to the registered loopback host and forwarded to authenticated FastAPI with the same session. AES-GCM ciphertext is bound to owner, purpose or record version, and key ID. A fresh backend-only key is injected for each disposable database lifetime. A durable deployment requires independently managed retained keys, rotation and re-encryption before upgrading. Do not reuse the disposable launcher against retained data.

A disconnect immediately fences a grant before remote revocation. Failed revocation requires retry. If the stack is lost, remove access from [Google connections](https://myaccount.google.com/connections). Disconnect both testers before shutdown. Existing provider drafts remain under the user's control. No external writes are allowed for ordinary regression tests.

## Phase 5 · Approved local retrieval

The [official source reader](../apps/api/rasaischolar/official.py) accepts a reviewed key only. It restricts HTTPS, port, host suffix and canonical path, rejects non-public DNS answers, pins the socket address, checks the peer before and after TLS and verifies the certificate against the hostname. No redirects, proxy settings, login, browser automation, cookies, external scripts, archives or compressed responses. Limits are 64 KiB for robots policy, 1 MiB for profile HTML and eight seconds per read. Deny access on ambiguous policy, crawl restrictions, rate restrictions or unavailable pages. Require a fresh source review within seven days and a single exact approved identity marker. A 404 policy permits the fixed page unless the manual policy review forbids it.

By explicit owner approval only the separate W03 key, stored in the ignored root environment and n8n Header Auth, authenticates the bounded public fragments. The worker never sends the original document, applicant record or a generated address. Phones, biographies and unrelated addresses are excluded. Only a literal institutional address next to the reviewed individual may pass. Obfuscated or encrypted contacts are withheld. The workflow has no HTTP node, no saved payloads, no pins and no ability to authorize email. See [source review](phases/phase-5.md).

## Phase 4 live boundaries

Only country, controlled topic, count or public OpenAlex pairs, protocol fields and opaque correlations leave the worker. No identity of the applicant, owner key, CV, revision, profile facts, OAuth material or prompt is serialized. n8n holds the OpenAlex Bearer credential. Separate Header Auth keys and deployment paths stay out of the repository, logs, public DTOs, exports and client. A fixed TLS origin, no redirects, no ambient proxy credentials and strict response validation bound the worker. No model is invoked. The n8n workflows discard execution payloads and pins. Browser links are explicit public-source links. No browser-side provider call is needed.

Public affiliation on one work is insufficient to establish identity or a current position. Keep contacts unavailable, reject selection on the server and disable outreach in the UI. Credentials authenticate webhook access. The worker guards replay by operation and lease. n8n does not keep a global nonce database. A leaked key or calls outside the worker can bypass the local quota fence. Stop traffic and rotate compromised bindings using the [recovery guide](../workflows/n8n/README.md).

## Phase 3 local enforcement

The authenticated subject comes from the verified session. Objective and tool inputs use closed vocabularies. The worker reads skills and projects from the pinned revision locally. No CV bytes or free-form profile text enter the checkpoint, event, model or coordination contract. Stored objective, match reasons and skill overlap are still private account data. No remote tracing, credentials or inference are needed. The disposable harness filters inherited environments. Keep worker database credentials out of FastAPI, Next and public variables.

Fencing account deletion acquires the account lock and cancels queued or running work before marking the account inaccessible. This releases the single worker slot even when upstream deletion must be retried. Successful deletion cascades through preferences, jobs, commands, events, checkpoints, writes and blobs. A transaction-local owner context protects against accidental cross-account SQL. The backend and worker remain trusted processes. Do not distribute their logins or accept arbitrary SQL.

The optional offline check reads only the repository-root file with interpolation disabled. It reports fixed labels for Google client configuration, model selection, Gemini key presence and public variable checks. It does not print values or set process environment variables. Keep this command separate from public probes and the application. An ignored file is still plaintext. Restrict local access and never copy it into a build or workflow export.

Gmail contracts are disabled. Draft eligibility in the synthetic catalog has no authority over a real mailbox. No n8n transport is loaded by the worker. See the [external readiness checklist](phase-3-readiness.md).

Controlled 18+ test users only. This is a threat model and test specification. No controls have been deployed.

## Data flows and retention

| Data | Allowed boundary | Retention and controls |
|---|---|---|
| Session and app identity | Browser session cookies, Next.js server, Supabase Auth and API | HttpOnly where server-managed, Secure under HTTPS, SameSite, rotate, expire and invalidate on sign-out. No Gmail grant implied |
| CV and unconfirmed fields | Student form and local API/parser only by default | Stream, process in memory or restricted ephemeral files, remove on success, error, cancellation and restart cleanup. No raw archive, tracing or browser persistence |
| Confirmed academic facts | Owner view, API, protected Supabase records and approved local inference | Retain revisions for owned history until deletion. Show disclosure before cloud DB storage. Explicit consent required for real data |
| Research | Controlled topic vocabulary, country and public academic IDs to n8n/OpenAlex. Approved public professional sources only | No owner identity, private free text, rare personal project titles or CV excerpts in queries. Refresh or mark stale. Honor correction/removal and disable affected facts and selections |
| Draft text | Backend memory, approved private model and user's Gmail. Synthetic generation may use permitted representations below | Do not expose content through app API, logs or workflow history. Retain checker outcome, digest, references and provider ID. Drafts remain in the user's Gmail after disconnection or deletion |
| Credentials | Server secret store, restricted token vault, n8n credential manager where needed | Per-user OAuth tokens encrypted at rest with authenticated encryption using vetted libraries, unique nonce, owner/connection binding and rotation version. Store key outside DB and repository. No reusable browser secret |
| Diagnostics | Allowlisted counts, trace IDs, stage, elapsed time, codes and quota deltas | Proposed 7-day operational logs, no third-party tracing by default. Keep user-visible job summaries until deletion. Suppress request bodies, cookies, prompts, CV fields, draft text, OAuth query strings, URLs with keys and raw validation errors |

### Inference policy

Classify before dispatch on the server. All uploads and arbitrary user text are private by default. Only a controlled server fixture catalog can designate synthetic test inputs. A checkbox cannot downgrade real data.

- Local path uses PyMuPDF text extraction, deterministic typed section parsing and optional approved local structured inference for uncertain academic fields. Remove addresses, CNIC/passport numbers, DOB, unrelated contacts and secrets. Extract name/email locally. Genuine auto-fill must work on supported documents. Keep manual recovery for unsupported PDFs. Never send raw real CVs to unpaid models.
- Unpaid Gemini is restricted to permitted developer evaluation using synthetic data or nonpersonal, nonconfidential material. Remove real professor names, contact, student details and private prose. If using a synthetic student with public academic material, send only permitted nonidentifying research concepts and citation placeholders. Bind verified references and names locally, recheck complete claims. If terms, anonymity or rights are uncertain, use local processing or stop. No private email enters unpaid evaluation.
- For real private drafting, use an approved local model with network egress disabled, consent and adequate hardware. If unavailable, disable private AI drafting and explain the limitation. Synthetic proof still requires individual AI generation and a real authorized Gmail draft. No template fallback, silent cloud downgrade, paid failover or invented completion.

## Controls to test

| Risk | Required control and negative case |
|---|---|
| Cross-owner read/write | Validate JWT signature, trusted issuer, audience, time, subject, allowed algorithms and active account. For asymmetric signing use trusted JWKS and refresh on rotation. Otherwise use supported Auth server verification. Reject forged, expired, foreign and deleted users. Enforce owner checks for every row, thread, retry, polling cursor, export and connection at API and RLS levels |
| Session abuse | Same-origin forwarding, strict origin and CSRF checks for mutations, narrow development CORS, no wildcard with credentials, safe redirect allowlist, CSP, no raw HTML, no caching private content. Throttle by account/IP with bounded queues, e.g. 3 uploads/minute, 3 research submissions/hour per user initially. Return retry time |
| Parser abuse | Validate part count, extension, MIME, magic, byte length even without Content-Length, encrypted/empty/scanned/unparseable input. Initial parser isolation target 10 s, 20 pages, 100k extracted characters and 256 MiB. No scripts, embedded files, external resources or network. Use reviewed patched build, surface retry/manual on limits |
| Fetch abuse | Fixed HTTPS registry, exact canonical host and path, port 443, reject credentials, arbitrary URLs, non-public IPv4/IPv6, loopback, private, link-local, multicast, metadata and reserved destinations. Validate all DNS answers and actual peer, pin safe connection with TLS hostname check or equivalent enforced egress. Disable redirects by default. Enforce streamed/decompressed sizes (initial 1 MiB HTML, 2 MiB metadata), media type and time. No login, paywall or anti-bot bypass |
| Prompt injection | CVs, snippets, model results and workflow JSON are data. Enforce schema and size checks, allowlisted references, deterministic policy, separate instructions, constrained terms and tools, no execution of generated text. Reject source instructions to leak data, change destination, invent claims or send |
| Gmail mix-up | Bind one-time state to logged-in owner and session, exact registered redirect, short expiry (10 min), PKCE S256 with supported web flow, server-side code exchange, verify granted scopes and provider account identity. Use minimal OpenID identity scopes as needed for verified subject and account label with nonce validation. Confirm masked connected account. Prevent swapped state, replay, account changes and revoked grants |
| Unwanted send or duplicate | Expose only drafts.create through a restricted adapter and egress policy. No message send, drafts.send, inbox read, generic Google proxy, model write, shared credentials or n8n Gmail node. Assert exact path, method, subject binding, one address, approval digest, current evidence and cap. Guard in-flight and uncertain writes across restarts and new request keys |
| Credential exposure | Typed server-only settings, ignored local files, separate keys per integration and environment, no secrets in NEXT_PUBLIC, commits, exports, screenshots, command lines or error payloads. Secret-scan fixtures, built client, Git index and JSON. Use synthetic canaries to inspect redaction |

## Phase 2 local safeguards and limits

The development stack binds to 127.0.0.1. Its email confirmation shortcut and HTTP cookies are limited to a trusted workstation and synthetic users. FastAPI pins the local HS256 issuer, authenticated audience and role, checks expiry, subject and session, then verifies the live user with Auth. Credentials for hard deletion stay server-side. No hosted key or remote Auth is configured. A hosted release would need HTTPS, secure cookies, trusted origins, a provider-specific signing-key policy and renewed verification.

The API buffers at most 5,008,192 bytes per multipart request, with one file up to 5,000,000 bytes. The parser has two slots per API process. A worker receives only PDF bytes via stdin and a minimal environment. It extracts text without following links, executing document actions or calling models. It rejects repaired, password-protected and embedded-file PDFs. The process memory limit and timeout constrain resource use. This is process isolation, with no OS-level network sandbox. Line filters are conservative and cannot guarantee detection of every sensitive string. Use synthetic documents, review every proposed field and leave unnecessary data out.

Validation errors omit offending values. Raw documents, rejected text and unconfirmed edits have no application storage path. Browser test traces stay off. Operational rate limits are per API process. The disposable cluster is removed on normal exit. Interrupted development sessions can leave ignored local data, so restrict access to the workspace. Recheck OS protections, diagnostic retention and egress controls before wider use.

## Revocation and erasure

Disconnect immediately fences new actions, cancels pending items and revokes provider grant. Handle provider invalid_grant by invalidating connection and requiring explicit reconnect. Refresh once under a per-connection lock before a write when safe. Never retry an uncertain provider action on refresh. Never migrate pending actions to a new account silently.

Deletion requires recent authentication and clear confirmation. Mark account deleting and deny all new work. Fence leases and dispatches, handle any in-flight result conservatively, invalidate sessions, revoke Google and remove encrypted credentials. Delete private attempts, drafts metadata, checks, graph blobs/writes, cache keys, steps, history, revisions, preferences and auth record in dependency order. Make cleanup resumable. If revocation fails, disable local access immediately, bound retries, report residual provider action and give Google account revocation instructions. Do not falsely confirm completion. Document provider backup/retention limitations. Verify a second account and public facts remain intact and saved Gmail drafts are still under user control.

## Phase 7 review

- Supabase Auth and owner-bound RLS remain the boundary for account data. The disposable SQL and API tests cover anonymous and second-user access, revision checks, deletion and lease fencing. Local PDFs still run through the bounded parser. Malformed grades now leave empty fields. Missing facts require review.
- Official sources use fixed approved hosts and paths, policy checks, connected address checks, byte/time caps and no redirects. W03 validates the public record independently. Source fragments and title terms are untrusted data. No applicant text, raw abstract or mailbox data goes to a model.
- The same-origin proxy can repeat an ordinary read once on transport failure or HTTP 503. It records an allowlisted failure category in test diagnostics only. It never repeats consent callbacks, mutations or token refresh. Existing CSRF, state, PKCE, owner and claim checks remain in force.
- The owner verified both live disconnects and absence of the app from both Google connected-app lists. [Local revocation tests](../apps/api/tests/test_drafts.py) exercise provider failure, pending revocation and removal of stored grants and attempts after success. The original disposable database is unavailable for a post-disconnect row count. No new grant, draft or send was requested. Retain the consumed guard. See [Google revocation](https://developers.google.com/identity/protocols/oauth2/web-server#tokenrevoke).
