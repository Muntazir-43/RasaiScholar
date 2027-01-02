# Recover the four n8n tools

**Verified** · The four JSON exports are inactive. A read-only comparison against the published Cloud versions found matching nodes and edges after removing credential bindings and webhook IDs and substituting placeholder paths. Every exported setting matched. The instance-specific `availableInMCP` setting is intentionally omitted. The local Node tests execute workflow logic on synthetic inputs.

**Not performed** · No new n8n instance was installed, no workflow imported, no live traffic redirected and no credential rebound during release. A successful export test cannot establish self-hosted compatibility. The steps below are a future operator procedure requiring approval. The safe fallback after expiry is [fixture mode](setup.md).

## 1. Freeze and identify

1. Keep the app in default mode. Stop Cloud traffic by **9 January 2027 16:00 PKT / 11:00 UTC**, two days before the recorded expiry. Preserve the private quota ledger and consumed draft guard across checkouts and reinstalls. No post-expiry Cloud access is required to recover the files.
2. Choose the reviewed Git revision. From its root inspect the [version ledger](n8n-runbook.md#phase-7-cloud-checkpoint), check the four files against Git and run the offline checks below. If the JSON differs, reconcile before import. Back up the repository and the operator's private state separately. A Git clone contains no Cloud credentials or execution history.
3. Use existing hardware and a zero-cost local runtime only if eligible under the [n8n Community license](https://github.com/n8n-io/n8n-docs/blob/main/docs/n8n-community-license/license-faq.md). No paid hosting, public tunnel, subscription, top-up or license upgrade is required for the offline path.

```powershell
git diff --exit-code HEAD -- workflows/n8n
Get-FileHash workflows/n8n/RS-W0*.json -Algorithm SHA256
node --test workflows/n8n/exports.test.cjs workflows/n8n/verification.test.cjs workflows/n8n/coordination.test.cjs
```

## 2. Prepare a fresh isolated instance

After separate approval, use a compatible stable Community Edition image. Check its node versions against the table below. Pin a reviewed digest in place of the placeholder. Consult the [container installation guide](https://docs.n8n.io/deploy/host-n8n/install-options/install-using-docker-compose/) for that version. This example assumes a new empty volume, Linux containers, Docker-compatible CLI and PowerShell. Do not reuse a production data volume.

```powershell
$image = 'n8nio/n8n@sha256:<approved-image-digest>'
docker volume create rs_n8n_data
docker run -d --name rs-n8n --publish 127.0.0.1:5678:5678 `
  --volume rs_n8n_data:/home/node/.n8n `
  --env N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true `
  --env N8N_DIAGNOSTICS_ENABLED=false `
  --env EXECUTIONS_DATA_SAVE_ON_ERROR=none `
  --env EXECUTIONS_DATA_SAVE_ON_SUCCESS=none `
  --env EXECUTIONS_DATA_SAVE_MANUAL_EXECUTIONS=false `
  --env EXECUTIONS_DATA_SAVE_ON_PROGRESS=false `
  $image
```

Open the local editor at `http://localhost:5678` only on the operator workstation. Complete owner setup before importing. Retain the protected volume and securely back up the [credential encryption key](https://docs.n8n.io/hosting/configuration/configuration-examples/encryption-key/) outside the repository. If preprovisioning a key, do so before first launch through a protected secret facility. Never print keys or commit the volume. Stop if a required node or local execution feature is unavailable. Avoid exposing the editor on a LAN.

## 3. Restore inactive and rebind

Create **four** Header Auth credentials in the target editor, named RasaiScholar W01 through W04. For each, set the header name to `X-Rasai-Key` and generate a distinct random 32-byte secret encoded as 64 hexadecimal characters. Create one separate Bearer Auth credential for the free OpenAlex account. Use the credential store. Do not paste the Bearer into workflow JSON or the application.

For **each** row, open a new blank workflow, use the editor menu **Import JSON** (older editors may label it **Import from File**), select the linked file and save it unpublished. See [n8n import and export](https://docs.n8n.io/workflows/export-import/). Do not import into an existing workflow.

| File, processing order | Nodes | Bind at Authorized request | Additional binding | Deadline |
|---|---:|---|---|---:|
| [RS-W01 Professor Discovery](../workflows/n8n/RS-W01.json) | 7 | W01, `RS_W01_KEY` | Read OpenAlex works → Bearer Auth | 48 s |
| [RS-W02 Recent Publications](../workflows/n8n/RS-W02.json) | 7 | W02, `RS_W02_KEY` | Read OpenAlex works → same OpenAlex credential | 48 s |
| [RS-W03 Official Source Verification](../workflows/n8n/RS-W03.json) | 6 | W03, `RS_W03_KEY` | None. Check [the eleven-source registry](../apps/api/rasaischolar/official.json) | 12 s |
| [RS-W04 Draft Coordination](../workflows/n8n/RS-W04.json) | 6 | W04, `RS_W04_KEY` | None. No Google node, token or message content | 12 s |

1. In each **Authorized request** Webhook, keep POST, Header Auth and the response-node mode. Replace `replace-private-path-w0N` with a different random 16-byte value in lowercase hex. Re-select the matching credential explicitly. Record only the final 32 hex characters of the production path in the private operator mapping. Never share or log the webhook URL.
2. Inspect Webhook 2.3, Code 2, If 2.4 and Respond to Webhook 1.5, plus HTTP Request 4.5 in W01/W02. Check success and rejection branches. Preserve the fixed works host, limits, response mode, redirects off and automatic retries off. W03 validates public fragments from a bounded backend fetch. W04 issues only a correlated receipt.
3. In workflow settings enforce the table's timeouts, v1 execution order, no workflow callers, no saved success/error payloads, no manual data, no execution progress and zero pinned items. Keep workflow access in MCP off unless explicitly required. Save and reopen each definition, checking assignments and unique paths privately.

## 4. Reconnect the application only after a separate change

The following is the **existing Cloud layout**, given to document mapping semantics. Do not populate it for a fixture demo. Local restore needs an independently reviewed local configuration and new secrets. Paths are relative to the repository root. Use UTF-8 without a BOM and owner-only permissions.

| File | Shape |
|---|---|
| `.env` | [Template](../.env.example), with `RS_N8N_ORIGIN` and the four distinct header values |
| `private/rs-cloud.json` | `{"origin":"https://<instance>.app.n8n.cloud","W01":"<path-1>","W02":"<path-2>"}` |
| `private/rs-w03.json` | `{"W03":"<path-3>"}` |
| `private/rs-w04.json` | `{"W04":"<path-4>"}` |

**Import alone does not restore network operation.** The [client](../apps/api/rasaischolar/openalex.py) pins a Cloud hostname and stop timestamp. [W03](../apps/api/rasaischolar/verification.py) and [W04](../apps/api/rasaischolar/coordination.py) depend on that configuration and its ledger. Simply changing the origin to localhost will fail.

For a separately authorized migration, add a distinct local transport with a single pinned loopback HTTPS origin and a locally trusted certificate. Forward only the four allowed POST paths and the uncached HEAD `/healthz` with a fresh Date header. Preserve the 60-second request window, correlated response checks, no redirects, verified TLS, timeouts, source limits and independent accounting. Keep the Cloud deadline unchanged. Maintain separate local paths and keys and reconcile the OpenAlex allowance against the existing meter. Do not disable TLS, use arbitrary URLs, reuse historical approvals or restart the free allowance by changing ledgers.

## 5. Acceptance and rollback

- Validate imported node configurations and edges on the chosen release. Use isolated synthetic payloads from the three Node test files. Verify missing or wrong authentication, stale inputs, malformed schemas, W03 identity conflict and missing evidence, W04 denial and correlated receipt. Avoid storing test payloads. W04 has no authority to create a provider draft.
- Export the restored workflows, redact instance fields, compare node parameters, connections and settings against this release and rerun the three local tests. Check backup restoration on a second isolated volume before relying on persistence. Keep auth secrets and encryption material out of test output.
- Only with separate publication and testing approval, publish the verified workflows on loopback and test one bounded public lookup from the backend. Confirm the returned work, institution and receipt, stage persistence, terminal state, dashboard and quota deltas. Keep Gmail disabled. Do not create or send mail as part of recovery.
- If any check fails, disable live admission, pause the worker, unpublish only the local copies with approval and retain evidence and guards. Restore the protected volume with its matching encryption key or repeat inactive import on a fresh instance. Never replay an uncertain write. Remain in fixture mode until the failed check passes.
