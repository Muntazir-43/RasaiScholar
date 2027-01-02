# RasaiScholar workflow exports

Start with the [release restoration procedure](../../docs/recovery.md) and [final Cloud versions](../../docs/n8n-runbook.md#phase-7-cloud-checkpoint). The following sections retain the original per-phase credential mappings and historical recovery notes. The current backend accepts Cloud endpoints only. This repository contains no running self-hosted instance.

## Phase 6 draft coordination

[RS-W04](RS-W04.json) is an inactive copy of version a8af8a3e-5340-4759-a528-b4ca9b4598ae on workflow WjXcluPmdN0Nf105. The production graph contains Webhook 2.3, Code 2, If 2.4 and Respond to Webhook 1.5. No Gmail connection or data store belongs in n8n.

1. Restore only with approval into an isolated inactive workflow. Install a separate Header Auth credential named RasaiScholar W04 with header X-Rasai-Key and a random 64-character hexadecimal secret. Supply the same value as RS_W04_KEY only in the ignored root environment. Never reuse another workflow's assignment.
2. Replace the placeholder with a fresh private 32-character lowercase hexadecimal path. Save the W04 mapping in ignored private/rs-w04.json using the same structure as W03. Check the actual credential ID, all nodes and branches, timeout 12 seconds, no saved execution payloads and zero pins by readback. Never trust automatic credential assignment.
3. Validate in the SDK. Exercise allowed, expired, denied, malformed and wrong-auth cases with synthetic data. Confirm the correlated result directly before enabling worker coordination. Preserve the original W01–W03 assignments. The returned decision carries no mailbox authority on its own.
4. On mismatch disable Gmail admissions, pause the worker, resolve any writing items manually and have an authorized operator unpublish W04 or restore the exact reviewed version. Never reset a provider guard or replay a consumed permit. Export immediately and verify redaction after every approved update.

[RS-W01](RS-W01.json) and [RS-W02](RS-W02.json) are inactive copies of the two published designs. They contain no assignments to a Cloud account, credentials, production paths or pinned payloads. See the [evidence](../../docs/phases/phase-4.md) for version IDs. A JSON import alone cannot recover secrets.

## Phase 5 official verification

[RS-W03](RS-W03.json) is an inactive recovery export. It uses Webhook 2.3, Code 2, If 2.4 and Respond to Webhook 1.5. No HTTP node or OpenAlex credential belongs in W03. The backend reads only fixed reviewed profiles under the approved [security controls](../../docs/security-and-privacy.md). It sends the registry ID, public tuple and allowlisted fragments only. Validate this export and the two earlier workflows with `node --test workflows/n8n/exports.test.cjs workflows/n8n/verification.test.cjs`.

1. Reuse the exact published instance for authorized checks. Maintain a third independent Header Auth binding named RasaiScholar W03 with header name `X-Rasai-Key`. Store the same new 64-hex value only in the root ignored `.env` as `RS_W03_KEY`. Do not reuse a W01/W02 value. Keep the existing origin and two-path mapping intact.
2. In the ignored file `private/rs-w03.json` store `{"W03":"<private 32 lowercase hexadecimal characters>"}` with the final segment of the authorized production webhook. Confirm all local settings and the ledger are ignored. Never echo these values in support messages.
3. For an explicitly approved isolated restore, import inactive. Replace the placeholder path with a fresh value and rebind the dedicated credential. Preserve the 12 s workflow timeout, no retained payloads and no pins. Validate the exact registry against [official.json](../../apps/api/rasaischolar/official.json). Use signed-in synthetic samples for positive, conflict and unavailable branches. Publish only when separately approved. Do not change W01 or W02 while restoring W03.
4. If the source policy, DOM, work, authority or role changes, leave the source unverified until reviewed. Refresh source permissions within seven days and version the registry in both components together. If a credential is exposed or response validation fails, stop live admission, have an authorized operator disable W03 and rotate the binding before revalidation. See the [operating record](../../docs/n8n-runbook.md) for cutoffs.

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

## Phase 7 recovery checkpoint · 1 January 2027

Use [the current version table](../../docs/n8n-runbook.md#phase-7-cloud-checkpoint) before older phase instructions. W02 now returns bounded vocabulary terms. W03 must match the eleven reviewed sources in [official.json](../../apps/api/rasaischolar/official.json). Run all three export suites, including coordination. Preserve the original export files offline with their recorded versions. Do not copy the private production mappings, database, user data or account credentials into a demo.

### Optional local Community Edition recovery at zero software cost

1. Obtain separate approval and confirm the [Sustainable Use License](https://github.com/n8n-io/n8n-docs/blob/main/docs/n8n-community-license/license-faq.md) permits the proposed internal use. Use existing hardware and an eligible free local container runtime. Leave live mode off if no such option exists. Avoid a public tunnel, hosted rental or trial conversion.
2. Follow [Docker installation](https://docs.n8n.io/hosting/installation/docker/). Pin a compatible tested image, bind only to loopback, persist the n8n data volume, maintain an offline backup of the encryption key separately and secure the owner account. Disable telemetry and execution payload retention. Never mount the app's private directory.
3. In a fresh isolated instance [import](https://docs.n8n.io/workflows/export-import/) the four inactive JSON files individually, using the editor or `n8n import:workflow --input=/imports/RS-W01.json` and the corresponding other filenames. Inspect connections, credentials and HTTP destinations before enabling anything. Create distinct Header Auth credentials and fresh per-workflow paths as described above. Bind an OpenAlex free Bearer credential only to the W01/W02 HTTP nodes. Keep Google exclusively in FastAPI.
4. The current client pins Cloud and enforces its deadline. A separate approved implementation must pin an exact local TLS origin with a trusted certificate, preserve the Cloud stop, no redirects, request limits and independent budget accounting. Never loosen the host check globally or turn off certificate validation. Do not reset the draft guard.
5. Validate all four inactive workflows, failure paths and recovery from the backup with synthetic inputs. Remove all pins, compare the sanitized graphs and require explicit publication approval. Only then check a bounded public lookup and denial paths. Keep Gmail writes disabled. On failure, revert to fixture mode, retain the ledger and revoke unused bindings.

Export parity and local tests were checked. No self-hosted deployment, fresh import, paid infrastructure or workflow cutover occurred.
