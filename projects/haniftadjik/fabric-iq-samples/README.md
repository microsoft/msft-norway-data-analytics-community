# Fabric IQ: planning, maintenance and procurement

**Owner:** Hanif Tadjik — haniftadjik@microsoft.com  
**Last updated:** 2026-12-15  
**Status:** Demonstration only; not production-ready or a supported product.

## Overview and architecture

Explore business questions over synthetic Contoso operations data: delivery progress,
equipment maintenance, purchasing and live telemetry. The sample combines batch data,
Direct Lake models and subject-area Data Agents with an optional Operations Hub web app.
It is not a safety monitoring system, financial control or production approval service.

```mermaid
flowchart LR
  CSV[Synthetic CSVs] --> Silver[18 Silver tables]
  Silver --> Gold[13 Gold tables]
  Gold --> Models[3 Direct Lake semantic models]
  Models --> Agents[Planning / Maintenance / Procurement agents]
  Producer[Bounded telemetry producer] --> Stream[Eventstream]
  Stream --> Eventhouse[Eventhouse / KQL dashboard]
  Eventhouse --> Agents
  Models --> App[Operations Hub / Fabric Apps preview]
  Agents --> App
  Eventhouse --> App
  App --> SQL[App SQL tables and approval rules]
```

### Components

All commands execute from [code](code), the unchanged internal execution root.

| Location | Purpose |
|---|---|
| [code/data](code/data) | Fixed-seed, fictional input data |
| [code/fabric](code/fabric) | Notebook, semantic-model, agent and streaming templates |
| [code/tools](code/tools) | Validation, deployment, generation and telemetry helpers |
| [code/tests](code/tests) | Local Python tests; cloud calls mocked |
| [Operations Hub](code/apps/operations-hub/README.md) | React/Vite app, Rayfin functions and table access rules |
| [Setup guide](code/docs/setup.md) | Full deployment, verification and cleanup |
| [AI instructions](code/docs/ai-instructions/README.md) | Runtime semantic-model instruction text, not authoring notes |

Plan writeback, ontology, graph, Foundry agent provisioning and Power Automate flows
are not included. Foundry integration in the app is optional and requires your own setup.
The batch snapshot is dated 2026-10-08; only the telemetry producer is live.

## Prerequisites, permissions and costs

- Python 3.12 and Azure CLI for deployment; Node.js 22.12+ or 24 for the app.
- A disposable workspace on active Fabric capacity, with Contributor or higher access.
- Read/Build on the semantic models; tenant settings allowing Data Agents and Execute
  Queries. The capacity preflight also requires capacity administrator/contributor access.
- Fabric Apps and relevant preview services must be enabled and available in your region.
- Local unit tests and the simulated app preview do not need sign-in or cloud resources.
  Dependency downloads require Internet access. Deployment, Spark, OneLake, streaming,
  apps and optional Foundry/Application Insights resources can incur charges.
  Stopping local scripts does not stop capacity billing.

## Local setup and validation

From the community repository root, enter the execution root once:

```powershell
Set-Location projects\haniftadjik\fabric-iq-samples\code
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe tools\validate_silver_data.py
.\.venv\Scripts\python.exe tools\check_package.py
.\.venv\Scripts\python.exe tools\setup_workshop.py --check-local
```

Use your Python 3.12 executable instead of `py -3.12` if the Windows launcher is absent.
`public-files.txt` scopes the package guard to files inside `code`; it intentionally
does not list this outer README or other community projects.

Optional app validation and simulated preview, starting in `code`:

```powershell
Push-Location apps\operations-hub
npm.cmd ci
npm.cmd run check
npx.cmd vite --host 127.0.0.1
# Open the printed local URL with /preview.html; Ctrl+C stops the preview.
Pop-Location
```

The preview uses in-memory samples and recorded agent answers. It is not evidence that
the deployed agent or telemetry endpoint works.

## Deploy to your own workspace

The following commands create/modify cloud resources; do not run them for local-only
validation. Foundation **overwrites sample tables**. Review the [full guide](code/docs/setup.md)
before opting into deployment. Starting in `code`, using the environment above:

```powershell
az login
$env:WORKSPACE_ID = "YOUR-WORKSPACE-GUID"
.\.venv\Scripts\python.exe tools\setup_workshop.py --workspace-id $env:WORKSPACE_ID --phase foundation --confirm-data-replace
.\.venv\Scripts\python.exe tools\preflight.py --workspace-id $env:WORKSPACE_ID
.\.venv\Scripts\python.exe tools\setup_workshop.py --workspace-id $env:WORKSPACE_ID --phase streaming
.\.venv\Scripts\python.exe tools\verify_streaming.py --workspace-id $env:WORKSPACE_ID --seconds 120
.\.venv\Scripts\python.exe tools\setup_workshop.py --workspace-id $env:WORKSPACE_ID --phase agents
```

These are placeholder-bearing templates: **use the helpers, not direct Fabric Git sync**.
Helpers resolve workspace/item IDs and preserve existing definitions unless `--update`
is explicitly passed. Review sources and publish each agent. Apply the semantic models'
AI instructions manually. Run agent evaluation only after deployment.

Before deploying Operations Hub, replace workspace/model IDs in `rayfin/rayfin.yml`
and `src/lib/fabricIq.ts`, plus agent IDs and telemetry URI in
`rayfin/functions/src/function_app.ts`. Configure approvers in ignored `rayfin/.env`.
From `code\apps\operations-hub`, use `npx.cmd rayfin login` then
`npx.cmd rayfin up --workspace-id $env:WORKSPACE_ID`. Omitting the workspace selects
My Workspace. Load synthetic app rows through **Approvals → Load sample data**.

## Security, troubleshooting and cleanup

- App agent/telemetry functions run as the **app owner**, not the end user. Use an owner
  whose accessible data is safe for every app user. Share the app, not workspace roles:
  even a workspace Viewer can bypass app table rules through direct database access.
- Never commit tokens, live environment files or deployment-generated settings.
  Preserve synthetic-only data. See [sample security guidance](code/SECURITY.md) and
  [community security policy](../../../SECURITY.md).
- Missing Python modules: use the same virtual environment for installation and tests.
  Unsupported Node engine: switch to Node 24 or 22.12+, not Node 20 or 26.
- Windows long-path errors: use a shorter clone path or enable Git long paths for your
  own checkout. Keep long Fabric item paths intact; do not flatten them.
- Refresh authentication failures: sign in under the model's **Gateway and cloud
  connections**, refresh and retry preflight. Schema-enabled lakehouses are rejected;
  use the non-schema lakehouses created by the helper.
- Empty live telemetry: inspect Eventstream endpoint/destination and run only one
  producer for exact-count validation. Stale readings are replayed and labelled.
- Failures do not roll back. Inspect partial items before rerunning; `--update` can
  overwrite UI edits. Stop producers/notebooks and delete only your disposable workspace.
  Ask the capacity owner to manage suspension and cost.

## Provenance and license

### Import validation (2026-12-10)

- Package guard passed: all 303 source files allowlisted; local Markdown links resolve.
- Operations Hub: 29 tests passed, TypeScript check and Vite production build passed.
  The available Node 26 runtime emitted a Rayfin engine warning; use the supported
  Node versions above for deployment. Build warnings also noted large chunks.
- Python suite could not run because required modules were absent; restoring pinned
  dependencies failed with a package-host TLS handshake error, and the offline cache
  lacked the pinned wheels. Python unit/data/template validation remains unverified.
- No cloud deployment, cloud authentication or agent evaluation was performed.

### Sync validation (2026-12-11)

- Dependency updates clear the Dependabot advisories except one: the Rayfin 2.0.1 CLI
  pins `@azure/msal-node` 5, and the fix is only in 7.1.
- An override lifts `tar` to 8.1.7 under the Rayfin CLI. Its GitHub template download
  unpacks the same files on Node 20, 22 and 24; npm warns on Node 20 because `tar` 8
  declares Node 22.
- Operations Hub on Node 20: 29 tests passed, TypeScript check and Vite build passed.
  The Rayfin CLI starts, regenerates identical function types and still packages zips.
- With the pinned Python packages the data generator reproduces every table; the
  synced version changes only three supplier and manufacturer names.

### Sync validation (2026-12-15)

- An override lifts `tedious` to 20.4.1 or later under the Rayfin CLI, which pins 19.2
  and is affected by GHSA-2mw9-3rwf-qwcg. `tedious` 20 and `tar` 8 need Node 22, so the
  app now needs Node 22.12+ or 24; Node 20 has reached end of life.
- Operations Hub: 29 tests passed, TypeScript check and Vite build passed. On Node 22
  the Rayfin CLI runs with `tedious` 20.5.0.
- Python on Linux with a fresh virtual environment: 34 unit tests, the silver data
  validation, the package guard and `setup_workshop.py --check-local` passed, and the
  local Operations Hub preview served its simulated data.

Imported from [Hanifff/fabric-iq-samples](https://github.com/Hanifff/fabric-iq-samples),
commit `79fe1834f9d5d7308057f4902eac556cca8045a1`. Source licenses and internal
structure are preserved. No blogs, articles, slides, personal delivery notes, Office/PDF
documents, Git history or dependency caches are part of the import.

The sample is [BSD 2-Clause](code/LICENSE); the scaffolded Operations Hub retains its
[MIT license](code/apps/operations-hub/LICENSE). Third-party dependencies retain their
own licenses. This import does not relicense upstream code.
Follow the [community contribution guide](../../../CONTRIBUTING.md) for changes.
