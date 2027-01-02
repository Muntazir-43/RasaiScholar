# Tool inventory

## Phase 8 · 2 January 2027

- Reviewed the PRD with the PDF skill and local PyMuPDF. ReportLab generated the synthetic CV. Used the LangGraph, Python backend, FastAPI, Supabase, Supabase Postgres best practices, database, production security, deployment, frontend, UI/UX, LLM evaluation and software testing skills for the runtime audit, metric boundaries and release checks.
- Local Git and GitHub remote refs for clean clone and publication. PowerShell, Python 3.12, Node 24, Go, pinned Auth source, local PostgreSQL and Supabase CLI. The hosted Supabase connector was available and left unused. All database writes targeted disposable loopback clusters.
- n8n MCP `get_instance_context` and `get_workflow_details` only. No runtime webhook calls. Context7 resolved `/n8n-io/n8n-docs` and checked inactive recovery semantics. Official references linked in [recovery](recovery.md), [setup](setup.md) and [integration configuration](integrations.md).
- Playwright with installed Chrome and axe for browser tests. Local Mermaid for diagram rendering, Sharp for safe screenshot previews and a temporary FFmpeg encoder for the captioned MP4. These documentation utilities did not change application dependencies. No model or Gmail call and no deployment.

## Phase 6 · 1 January 2027

Checked main locally and on GitHub, read the full PRD with PyMuPDF, master prompt, project documents and prior report. No applicable AGENTS.md. Used PDF, LangGraph, FastAPI, Python backend, database, Supabase and PostgreSQL best practices, security, frontend, UI/UX, LLM evaluation and testing skills. Context7 covered PyJWT validation with required claims. Consulted official Google OAuth, OpenID Connect, draft creation, Gemini terms and model references. Used Gemini Docs search and a single isolated free-tier evaluation with fixed public themes. Supabase CLI managed only disposable databases. Playwright Chrome and axe exercised the UI.

n8n MCP context, preferences, project, workflow and credential discovery, SDK reference, web app and transformation guidance, node discovery and definitions, node and graph validation, creation, credential correction, readback, pin preparation, tests, execution lookup and publication were used for W04. No billing or credential creation operation. Owner confirmed configuration. [Operating record](n8n-runbook.md).

## Phase 5 · 31 December 2026

- Read the full twelve-page PRD via PyMuPDF, master prompt, README, approved report and architecture, contracts, design, security, planning and evaluation records. No applicable AGENTS.md found. Applied PDF, langgraph-engineer, python-backend-engineer, fastapi-engineer, supabase, supabase-postgres-best-practices, database-engineer, production-security, frontend-engineer, ui-ux-designer and software-testing skills. Git CLI confirmed the approved SHA locally and on GitHub.
- Context7 resolve_library_id and query_docs covered Python LangGraph durable replay. Used official [LangGraph](https://docs.langchain.com/oss/python/langgraph/fault-tolerance), [HTTP Request](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/), [SSRF controls](https://docs.n8n.io/hosting/securing/ssrf-protection/), [OpenAlex authentication](https://help.openalex.org/api/authentication/) and [pricing](https://help.openalex.org/access/example-costs/) references. Used the installed Playwright CLI with Chrome and axe, Next production build, Supabase CLI, local Auth and PostgreSQL, pytest and Node tests.
- Rediscovered 77 n8n MCP operations. Used get_instance_context, get_user_preferences, search_projects, search_workflows, list_credentials, get_workflow_sdk_reference, get_workflow_best_practices, search_nodes, get_node_types, validate_node_config, validate_workflow, create_workflow_from_code, get_workflow_details, prepare_workflow_pin_data, test_workflow, get_workflow_execution and publish_workflow. No billing view, credential creation or inspectable Cloud egress settings. Owner configured W03 separately. The two Phase 4 workflows remained unchanged. Readback provided the sanitized export. Production uses HTTPS independently of MCP. On 1 January, search_workflow_executions reported zero retained entries for all three. [Live outcomes and operator counters](phases/phase-5.md).

## Phase 4 · 31 December 2026

- Reviewed the complete 12-page PDF with PyMuPDF, master prompt, approved report, architecture, security, design and plans. No applicable AGENTS.md. Used PDF, langgraph-engineer, python-backend-engineer, fastapi-engineer, supabase, supabase-postgres-best-practices, database-engineer, production-security, frontend-engineer, ui-ux-designer and software-testing guidance.
- Context7 resolved LangGraph persistence and replay guidance. Checked official n8n, OpenAlex and Supabase documentation. Used local Supabase CLI against disposable PostgreSQL only, real Supabase Auth, pytest, Next production build, Playwright with Chrome and axe. Used Git CLI for local and GitHub ref checks.
- Rediscovered 77 n8n MCP operations. Queried instance context, preferences, projects, workflows and credentials without printing secrets. Read SDK reference and relevant best practices. Used node search, exact node types, validate_node_config, validate_workflow, create_workflow_from_code, get_workflow_details, prepare_workflow_pin_data, test_workflow, get_workflow_execution, publish_workflow and search_workflow_executions. Full readback supported sanitized exports. No billing view, secret retrieval or credential provisioning needed at runtime. Owner supplied the separate Header Auth bindings and dashboard readings. Execution history returned zero retained entries for both workflows. [IDs and counters](n8n-runbook.md).
- Only production W01 and W02 were called. No hosted database change, Google grant, Gmail activity, model call or third workflow.

## Phase 3

- Remediation on 31 December 2026 verified the approved callback and local provider settings with an offline Python command. Seven synthetic tests covered its outputs and failure cases. The n8n read-only inventory matched a Bearer Auth credential. The owner confirmed two Google testers, the three scopes, the full OpenAlex free balance and reset, free model limits, and a trial balance of 1,000 with expiry on 11 January at 16:00 PKT. No live provider request or workflow execution. See the [capacity review](development-plan.md#capacity-review-at-the-phase-3-gate).
- Read the 12-page PRD with PyMuPDF and applied PDF, langgraph-engineer, python-backend-engineer, fastapi-engineer, supabase, supabase-postgres-best-practices, database-engineer, production-security, frontend-engineer, ui-ux-designer, software-testing and llm-evaluation skills. No applicable AGENTS.md found.
- Context7 resolved LangGraph Python and supplied persistence and breakpoint guidance. Consulted [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts), Supabase MCP documentation search for RLS, [Supabase changelog](https://supabase.com/changelog.md) and the official provider references in the [readiness checklist](phase-3-readiness.md).
- LangChain 1.7.1, langchain-core 1.9.8, LangGraph 1.3.6 and langgraph-checkpoint-postgres 3.3.1 in the hash-locked Python environment. Local Supabase CLI 3.8.0 generated and applied the migration on disposable PostgreSQL. No hosted database writes.
- n8n MCP exposed 77 operations. Read-only get_instance_context returned empty. A filtered list_credentials check found one matching OpenAlex Bearer Auth entry. No credential values, identifiers or project data were recorded. No billing, expiry or quota capability was available. Chrome DevTools supplied no usage dashboard. No workflow actions, executions or Gmail operations.
- Local Playwright Test, Chrome and axe exercised the production application. Playwright MCP, shadcn, Gemini documentation, Gmail and GitHub connectors were discoverable. Browser tests used the repository runner. Existing components sufficed. Provider configuration evidence comes from the owner, the offline file checks and n8n credential metadata. See the [readiness evidence](phase-3-readiness.md). [Report](phases/phase-3.md).

Observed in the shared Windows workspace through 2026-12-31 local time. Rediscover at each phase. Personal identifiers, project IDs, browser data and credential values intentionally omitted.

## Phase 2

- Applied Supabase and Postgres best practices, database-engineer, fastapi-engineer, python-backend-engineer, production-security, frontend-engineer, ui-ux-designer, PDF and software-testing skills to session verification, SQL, PDF isolation, forms and tests.
- Supabase MCP supplied project discovery and documentation. No suitable hosted target was selected. Context7 supplied Supabase Auth and PyMuPDF references. Checked [Auth source](https://github.com/supabase/auth/tree/v2.201.0), [sessions](https://supabase.com/docs/guides/auth/sessions), [RLS](https://supabase.com/docs/guides/database/postgres/row-level-security) and [PyMuPDF Document](https://pymupdf.readthedocs.io/en/latest/document.html).
- The Windows stack uses PostgreSQL 18.7, CLI 3.8.0 and Supabase Auth v2.201.0 built with Go 1.27.5. Docker and WSL were unavailable. The local command runs migrations, repeat apply, list, optional advisors, real Auth and API. PyMuPDF 2.3, pywin32 312, PyJWT 2.15.1, python-multipart 0.0.37 and httpx 0.29.0 are pinned in the Python lock. Local Playwright 1.66.1, Chrome and axe cover the production build.
- n8n MCP read-only instance context returned empty with nothingExposed false. No billing, trial expiry or execution balance was exposed. No workflow operations or executions. [Phase 2 evidence](phases/phase-2.md).

## Phase 1.2 additions

- The exact frontend-ui-engineer and mcp-orchestration skill names were absent. Applied frontend-engineer, ui-ux-designer, software-testing, PDF, imagegen and plugin-management. Read all twelve PRD pages with local pypdf.
- Playwright MCP and Chrome DevTools MCP inspected the live reference and local pages. Local Playwright, axe, Chrome performance observers and CDP covered interaction, mobile scrolling and recording. The recording utility is confined to the ignored cache.
- Context7 supplied Motion LazyMotion guidance. shadcn MCP confirmed the project's Radix Button and Sheet conventions. GitHub integration verified repository identity, visibility and permissions. Git CLI handles the requested initial publication.
- No n8n executions, paid services or live integrations. [Phase report](phases/phase-1-2.md).

## Phase 1.1 additions

- Applied the UI/UX, frontend and testing skills to the responsive design, component reuse, keyboard interaction and browser matrix.
- Used Playwright MCP for desktop and mobile reference inspection and controlled public entry screens. Used local Playwright and axe for before-and-after captures and app verification. [Reference study](phases/phase-1-1-references.md) · [Phase 1.1 report](phases/phase-1-1.md).
- Used Context7 for the Next.js head theme script and responsive local images. Used shadcn MCP to verify Radix Tabs, Sheet and Input conventions before adapting the existing primitives.
- Used the built-in image-generation skill for the three original fictional campus scenes. Saved optimized WebP assets locally. [Prompts and provenance](phases/phase-1-1-references.md#exact-image-prompts).
- Rediscovered 77 n8n tool operations. No workflow operations or executions were initiated.

## Phase 1 additions

- Rediscovered the n8n MCP read-only. `get_instance_context` returned `empty=true` and `nothingExposed=false`. `search_projects` returned one personal project and `search_workflows` returned zero workflows. No billing read is exposed. The active trial's expiry and remaining balance were unavailable.
- Applied the engineering, UI, and PDF skills carried over from Phase 0. Read `supabase:supabase` and `supabase:supabase-postgres-best-practices`. Reviewed the Supabase changelog and RLS docs. No Supabase MCP operation was available in this session.
- Used Context7 for the Next.js App Router, local fonts and ESLint CLI guidance. Used the shadcn registry MCP to inspect the Button and Sheet dependencies. Styled those Radix-based components for the approved UI.
- Used Playwright MCP to verify the rendered landing page on loopback. The pinned local Playwright test runner verified the four required viewports. See the [Phase 1 report](phases/phase-1.md) for browser evidence.
- Initialized a local Git repository. Detected installed Chrome and Windows PostgreSQL 18.7 via a workspace-only tool download. Used Supabase CLI 3.8.0 to generate the migration filename. Docker and WSL remained unavailable.

## Phase 0 baseline

## n8n MCP · read-only proof

The tool catalog exposed **77 operations** under `mcp__n8n__`. Five were invoked, all read-only. Account owner separately confirmed an active trial. No billing or trial-status operation was found. No existing signed-in n8n dashboard was visible in the inspected browser inventory. Expiry, usage, balance, actual limits, version of the server and publication permissions remain unverified. Zero workflows in the search does not establish zero prior usage.

| Actual operation and arguments | Observed result |
|---|---|
| `get_instance_context({})` | Responded with empty=true, nothingExposed=false |
| `search_projects({})` | One personal project visible |
| `search_workflows({limit:5})` | Count 0 |
| `search_nodes({queries:[…]})` | Webhook, Respond to Webhook, HTTP Request, If, Code, HTML, Loop Over Items and Edit Fields found |
| `get_node_types({nodeIds:[…]})` | Eight type definitions returned. Confirmed headerAuth, responseNode, HTTP authentication options, timeout and followRedirects fields |

Observed `n8n-nodes-base.` types and versions are webhook 2.3, respondToWebhook 1.5, httpRequest 4.5, if 2.4, splitInBatches 3, set 3.5 (manual), html 1.3 (extractHtmlContent), code 2 (runOnceForAllItems). Node schema availability does not prove execution.

### Discovered for future use, not invoked

| Capability | Actual names and relevant signature details |
|---|---|
| Preferences and SDK | `get_user_preferences` before modification, `get_workflow_sdk_reference` before writing workflow code, `get_workflow_best_practices` by technique, `explore_node_resources`, `list_credentials` |
| Validation | `validate_node_config` accepts nodes with type, typeVersion and parameters. `validate_workflow` accepts full SDK code |
| Organization and writing | `search_folders`, `create_folder`, `move_workflows_to_folder`, `create_workflow_from_code` with code and optional project/folder, `update_workflow` with workflowId and operations. Supply versionName and versionDescription |
| Controlled testing | `prepare_workflow_pin_data` takes workflowId, `test_workflow` requires workflowId and pinData, `execute_workflow` takes workflowId, explicit manual/production mode and trigger inputs including webhookData |
| Publication and inspection | `publish_workflow` with workflowId and optional versionId, `unpublish_workflow`, `search_workflow_executions`, `get_workflow_execution` with workflowId and executionId. Avoid raw private payloads |
| Versioning and export | `get_workflow_details` with full/execution detail level, `get_workflow_history`, `get_workflow_version`, `get_workflow_versions_diff`, `restore_workflow_version`. No dedicated export action observed. Use authorized full payload review or UI download and verify sanitized import |

No folder, workflow, credential, agent, data table, publication, trial activation, validation run or execution occurred. No workflow IDs exist for this work. First-class n8n Agent operations are outside the one-orchestrator design. [Later protocol](n8n-runbook.md).

## Skills read and applied

| Installed skill | Application |
|---|---|
| pdf:pdf | Poppler metadata and full-page rendering for all 12 pages |
| python-backend-engineer, fastapi-engineer | Process isolation, worker, typed HTTP boundary, dependency lifetimes |
| database-engineer | Keys, tenant isolation, lease and migration plan |
| langgraph-engineer, llm-evaluation | Branches, replay safety, held-out checks and budgets |
| production-security, deployment-engineer | Threat model, secrets, local topology, exit and migration strategy |
| frontend-engineer, ui-ux-designer | Tokens, responsive sketches, SSR/client split, navigation and accessibility |
| software-testing | Negative cases, database, API, browser and release gates |
| computer-use:computer-use | Existing account-tab availability check only via CUA |

No standalone n8n skill was listed. Use the server's workflow instructions. RAG, generic document creation, deployment to a hosted site and unrelated integrations do not serve this planning scope.

## Other tools

- Invoked Context7 `mcp__codex_apps__context7_resolve_library_id` and `mcp__codex_apps__context7_query_docs` for Python LangGraph replay and durable work. Resolved `/websites/langchain_oss_python_langgraph`.
- Invoked `mcp__geminiDocs__gemini_search_docs` for structured output. Version-specific response format changes reinforce the need to test the chosen adapter. Invoked `mcp__shadcn__search_items_in_registries` against @shadcn for sheet, seven matches including the UI primitive. No component installed.
- Used web.run for official terms, framework requirements, database, Gmail, n8n and OpenAlex documentation. [Source links and implications](decisions.md). CUA getState and getApp inspected browser availability only. No sign-in or account changes.
- Discovered `mcp__playwright__browser_resize`, `browser_snapshot` and `browser_take_screenshot` plus Chrome DevTools `resize_page` and `take_screenshot` for later rendered app QA. No app exists yet. GitHub connector discovered, no linked repository established. Gmail connector is not the product's per-user OAuth path. Neither connector invoked.
- No dedicated Supabase/PostgreSQL MCP exposed. No database connection or schema inspected. Local commands used PowerShell, Git, Python, pdfinfo, pdftoppm and image inspection. No package installs or repository initialization.

## Environment

Initial root contained only the PRD, master prompt and six PNGs in logo/. No workspace AGENTS.md, drive-root AGENTS.md, app, package manifests, lockfiles, existing tests or migrations found. `git status --short --branch` reported no Git repository. Git 2.56.0.windows.3, Node executable 24.15.0, npm 11.12.1 and Python 3.12.7 found. The default Anaconda environment reports Pydantic 2.8.2, httpx 0.27.0 and pytest 7.4.4. FastAPI, LangChain, LangGraph, psycopg and PyMuPDF were absent from that package probe. Do not reuse the global environment as a lockfile. Docker, supabase, psql, gh and uv did not resolve on PATH. A bundled pnpm fallback path exists. Prefer npm for this new workspace. Recheck before installation.

## Phase 7 · 1 January 2027

- PDF, LangGraph, Python backend, FastAPI, Supabase, database, production security, frontend, UI/UX, LLM evaluation and software testing skills guided review. Read the PRD locally. Verified Phase 6 through Git and the remote main ref.
- Supabase CLI and local disposable Auth/Postgres provided migrations, advisors and isolation. Playwright Chrome, axe and local screenshot inspection covered fixture states and live public results. No hosted database changes.
- n8n MCP inspected capabilities, node schemas, workflow SDK, validation, pinned runs, publication and readback. W02 and W03 alone changed. Billing and exact remaining executions require the owner dashboard. See [the ledger](n8n-runbook.md#phase-7-cloud-checkpoint).
- Context7 and official references informed the OpenAlex and n8n review. Verified public metadata against [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/), [DataCite](https://support.datacite.org/docs/api) and official university or publisher pages. [Google OAuth](https://developers.google.com/identity/protocols/oauth2/web-server) and [Gemini terms](https://ai.google.dev/gemini-api/terms) reviewed. No Gemini evaluation or Gmail API write in Phase 7.
