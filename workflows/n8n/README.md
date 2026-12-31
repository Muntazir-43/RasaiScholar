# Restoring Phase 4 public lookups

[RS-W01](RS-W01.json) and [RS-W02](RS-W02.json) are inactive copies of the two published designs. They contain no assignments to a Cloud account, credentials, production paths or pinned payloads. See the [evidence](../../docs/phases/phase-4.md) for version IDs. A JSON import alone cannot recover secrets.

## Setup for the existing instance

1. Use a trusted workstation. Check the [trial ledger and limits](../../docs/n8n-runbook.md) before any call. Keep the local budget ledger across disposable database resets and back it up privately. Never run multiple stacks against the same allocation. On a replacement machine reconcile prior spend before allowing traffic.
2. The HTTP node uses the existing OpenAlex Bearer Auth credential scoped to the fixed OpenAlex API. The two POST Webhook nodes use distinct Header Auth credentials. Both use header name `X-Rasai-Key`. Generate independent 32-byte keys encoded as 64 hexadecimal characters in a password manager when provisioning or rotating. Never display them or put them in webhook URLs.
3. Set `RS_W01_KEY`, `RS_W02_KEY` and `RS_N8N_ORIGIN` in the ignored repository-root `.env`. Use only the HTTPS instance origin, with no path. Under the ignored root directory `private`, store the following as `rs-cloud.json` with the actual values. Read just the final 32 lowercase hex characters of each production path from the corresponding authorized editor. No query string or test endpoint. Limit filesystem access to the operator.

~~~json
{
  "origin": "https://<instance>.app.n8n.cloud",
  "W01": "<private 32-hex path for discovery>",
  "W02": "<different private 32-hex path for publications>"
}
~~~

4. Verify `git check-ignore .env private/rs-cloud.json private/phase4.sqlite`. Keep the OpenAlex token exclusively in n8n. Start the [opt-in local stack](../../README.md#opt-in-public-discovery). No provider credentials belong in browser settings.

## Recovery on an explicitly approved isolated instance

1. Stop the live worker. Run `node --test workflows/n8n/exports.test.cjs` on these reviewed files. Confirm seven nodes per file, branch connections and matching registry. Import both inactive. Do not duplicate or overwrite the production workflows as a recovery test.
2. Check compatibility with Webhook 2.3, Code 2, If 2.4, HTTP Request 4.5 and Respond to Webhook 1.5. Set fresh random private paths, rebind the three credential slots above and match the ignored local configuration. Keep redirects and automatic retries off. Require no saved successes, errors, manual data or execution progress, no pins and a 48 s execution timeout.
3. Validate each node and workflow. Use synthetic valid and expired requests with pinned provider input. Check rejection and the single response on each path. Clear pins, inspect the complete graph and only publish with separate authorization. Verify wrong key, expired body and one bounded public sample through the actual app. Compare usage before enabling further traffic.
4. To roll back, stop live admission by restarting without `--live`. Preserve the ledger. An authorized operator can unpublish the affected workflow, restore the reviewed version, rotate both sides of compromised credentials, retest and update the mapping. Do not leave old and restored public endpoints active together. Keep fixture research available throughout.
