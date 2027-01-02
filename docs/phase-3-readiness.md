# Phase 3 external readiness checklist

Historical readiness evidence only. For the current demonstration use [local setup](setup.md). See [integration constraints](integrations.md) and [the final Cloud record](n8n-runbook.md#phase-7-cloud-checkpoint) before making any operational decision. Do not repeat the Gmail test.

**Registration and local configuration reviewed on 31 December 2026.** The fixture runtime has no external credential dependency. These steps describe how the owner can prepare controlled accounts when authorized. Keep external writes, test executions and sign-in grants off during this phase. Do not enroll in billing, connect a payment method, upgrade, or use a paid fallback. Stop if any control is unavailable or ambiguous.

Record only verified usage counts, UTC times, nonidentifying settings and a reviewer decision. Do not share keys, tokens, account names, tester addresses, project IDs, webhook URLs, environment files, screenshots of consoles or full responses. A public allowance cannot establish a specific account's eligibility.

## 1. n8n Cloud

1. Sign into the existing instance as its owner. Use the [Cloud administration dashboard](https://docs.n8n.io/manage-cloud/overview/) and open plan and usage information. Do not start another trial. Confirm plan, cancellation or renewal behavior and absence of a paid commitment.
2. Read the expiration time and its time zone, execution allowance, executions used, remaining and reset time for the same period. Record observation time in UTC. If only days or an ambiguous meter are visible, confirm the exact details with support. The [public trial terms](https://docs.n8n.io/manage-cloud/cloud-free-trial/) are not a measurement of this instance.
3. Reconcile any other usage. With verified remaining E, reserve at least 30%. Divide the normal pool floor(0.70 × E) among phases 4–7 in the proportions 180/170/110/240 out of 700, rounding down. Compare projected dispatches, retries, demo and QA with each share. Fit the work into remaining time with a sanitized export cutoff at least 24 hours before expiry. See the [runbook](n8n-runbook.md). If time or capacity is inadequate, keep the gate closed and agree a revised free plan.
4. Check workspace permissions and credential storage read-only. Approve the outbound HTTPS W04 return design below separately. Do not create, publish, execute or probe any workflow here.

## 2. Google OAuth

1. Use an isolated unbilled development project. When approved for configuration, enable Gmail API in APIs & Services. In Google Auth Platform set up Branding and use **External** audience with publishing status **Testing**. Add exactly two controlled consenting accounts under Test users, then reopen the list and verify both are registered. Record just the count. Local Supabase accounts do not qualify. See [Google audience settings](https://support.google.com/cloud/answer/15549945).
2. In Data Access verify the approved scopes `openid`, `email` and `https://www.googleapis.com/auth/gmail.compose`. The [restricted compose scope](https://developers.google.com/workspace/gmail/api/auth/scopes) also permits sending. Enforce draft creation only through a fixed backend operation. Do not request full mailbox access or expose a send action.
3. Under Clients create or inspect a **Web application** client. The approved development redirect is `http://127.0.0.1:3000/api/oauth/gmail/callback` on the same browser host and port used to sign in. Review and register the approved URI without a trailing slash or wildcard. Verify an exact match in the console following [Google's web server flow](https://developers.google.com/identity/protocols/oauth2/web-server). Keep client credentials in backend secret storage only.
4. Record Testing status, enabled API, tester count, approved scopes and URI match. Stop before granting access. The current Next proxy does not relay authorization codes. FastAPI rejects callbacks. Later authorization must require a single-use, expiring state bound to the owner and session, PKCE, nonce and provider identity checks, no query logging, a clean redirect and encrypted owner/version-bound grants. Only in the authorized Gmail phase test both accounts, mismatch, revocation, stale state and replay.

**Separate W04 decision.** Use the original authenticated outbound HTTPS request for a correlated response. The future local worker will check the pending opaque operation, item, request, attempt, challenge, expiry and decision, consume approval exactly once and recheck owner, mailbox version and eligibility before any provider action. No public tunnel, inbound hook, email address, draft text or Google credentials in n8n. A coordination receipt cannot prove draft creation. The Phase 3 test covers correlation only. The owner approved this strategy. Live validation remains a Phase 6 task.

## 3. OpenAlex

1. Sign in to [OpenAlex](https://openalex.org/) with a controlled account. Open Settings → API key. Follow the [authentication guide](https://help.openalex.org/api/authentication/) to activate free access if needed. Confirm no paid subscription, overage or auto-recharge.
2. Verify the key is active and check remaining free usage, reset time and endpoint costs in the account. The published free daily allowance is measured in usage credits. A small unkeyed allowance does not prove keyed access. Record only active status, balance and reset.
3. At the approved live stage use the stored key as a dedicated server-side Bearer Auth credential for the allowlisted OpenAlex origin. Never put it in a query string, workflow export or client. Before dispatch, reserve the maximum cost and verify sufficient allowance. Inspect rate headers on the first authorized bounded public lookup. Stop on auth failure, unknown cost or exhausted quota. Do not run a discovery request for this checklist.

## 4. Gemini

1. Check [supported regions](https://ai.google.dev/gemini-api/docs/available-regions) and [current terms](https://ai.google.dev/gemini-api/terms) against the actual adult developer, purpose and location. Pakistan appears on the public list. This alone does not establish eligibility.
2. Open [Google AI Studio](https://aistudio.google.com/) → API keys and review a dedicated free project. Confirm no billing link, paid tier or automatic upgrade. If approved for setup, create a restricted key for Gemini API in that project and store it server-side only.
3. Compare the exact standard model ID, input and output prices against [current pricing](https://ai.google.dev/gemini-api/docs/pricing). The owner confirmed `gemini-3.5-flash-lite`. Check [active project rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) and usage. Record eligible model, tier, request and token limits and remaining daily allowance if shown. Keep the adapter disabled if anything is unknown.
4. Only after authorization use a small synthetic structured-output check and verify actual token accounting and zero charge. Never submit student data, CV text, profile facts, private drafts, identifiers or confidential content to unpaid inference. Keep the deterministic local path available.

## Offline checks

From apps/api run `../../.venv/Scripts/python.exe -B -m rasaischolar.provider_check`. This optional inspection reads the ignored root file without interpolation, prints fixed labels and returns a nonzero status for a failed check. No provider is contacted. The five inputs are documented in [the environment example](../.env.example). FastAPI ignores these fields at runtime. A checked setting never enables a provider. Keep the OpenAlex key solely in the approved n8n credential.

See the [capacity review](development-plan.md#capacity-review-at-the-phase-3-gate) for the shortened trial plan. The following checklist distinguishes owner reports from local evidence. A registration cannot prove that a later provider request or scope grant will succeed.

## Evidence recorded 31 December 2026

The local file review and MCP inventory were checked around 10:20–10:22 UTC. Provider balances and console settings were supplied by the owner on the same date. The time of the owner's dashboard observations was not recorded.

| Service | Owner's configuration evidence | Independent checks and limits |
|---|---|---|
| n8n Cloud | Trial, no paid subscription. 12 days displayed, 1,000 executions remaining. Expiry reported as 11 January at 4:00 pm. Confirmed Pakistan Standard Time (UTC+5), equivalent to 11:00 UTC. Export by 10 January at 11:00 UTC. | Instance context was empty. MCP does not expose billing or expiry. No workflow runs initiated. No inferred account-wide consumption, reset or renewal setting. |
| Google OAuth | External audience in Testing, Gmail API enabled, two controlled testers and a registered Web client. The owner confirmed Data Access is limited to openid, userinfo.email and gmail.compose. FastAPI OAuth and outbound-only W04 approved. | Local web client ID structure, secret presence and exact redirect match passed. No attempt to authorize either user. No provider token or draft. |
| OpenAlex | Free account, 100% daily allowance remaining. Daily reset 07:36 UTC. No paid subscription or automatic top-ups. | One matching n8n Bearer Auth credential found using filtered metadata only. No local key needed. Provider activation and requests remain untested. |
| Gemini | Free tier, no paid billing. Confirmed model `gemini-3.5-flash-lite`, 15 RPM, 250,000 TPM and 500 RPD. | Key present and identifier matched. Standard free input and output listed in official pricing. No model request or metering test. No assumption about unused daily quota. |

The five private configuration entries are checked separately from the application settings. Exact-value comparisons include the local client ID and both secrets without displaying any value. Do not put credentials in the web application, CLI arguments, logs, screenshots, Git or exports. No public readiness route exposes these checks.

### Before any later activation

- Refresh all expiring balances and limits, confirm actual workflow timeout, concurrency, billing state and export cutoff. Require separate owner approval before publishing or running live workflow tests. Keep any unverified service disabled.
- Use the dedicated OpenAlex credential only on the approved provider host. Respect response headers and reserve the worst-case usage before retrieval. Public source permissions and destination validation must be reviewed before enabling new sources.
- Keep Gemini to eligible synthetic or permitted nonpersonal evaluation only. Reconfirm current project access, applicable terms and quota before any model use. No student data, identifying professor data or private email content in unpaid inference.
- Google client registration does not test consent, refresh, revocation or account isolation. The proxy still rejects browser callbacks. Only the authorized Gmail phase may implement a callback, exercise controlled grants or verify draft creation. No Gmail node, shared grant or send operation.
