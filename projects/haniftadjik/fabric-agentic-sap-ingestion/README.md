# Agentic SAP ingestion into Microsoft Fabric

> **Demo only, not production-ready or a supported Microsoft product.** All SAP extracts are synthetic. This imported demo is licensed under MIT with the author's approval.

## Overview and architecture

Build a metadata-driven bronze ingestion framework using GitHub Copilot, the Fabric MCP server, Fabric Data Factory and a control warehouse. No SAP instance is required: ten simulated SAP tables have seven dated CSV extracts.

```mermaid
flowchart LR
    CSV[Synthetic SAP CSVs] --> Landing[OneLake landing files]
    Master[Master pipeline] --> Control[wh_control: config, logs, watermarks]
    Master --> Child[Child pipeline per object]
    Landing --> Child --> Bronze[lh_bronze: Delta tables]
    Child --> Control
    Agent[Copilot + guarded Fabric MCP] --> Master
```

### Components

- [`code/scripts`](code/scripts): Python standard-library provisioning, SQL, deployment and data generator.
- [`code/sql/wh_control`](code/sql/wh_control) and [`code/metadata`](code/metadata): append-only control state and configuration.
- [`code/reference-pipelines`](code/reference-pipelines): actual child/master definitions with environment tokens; deployable without Git or a fallback branch.
- [`code/.mcp.json`](code/.mcp.json), [instructions](code/.github/copilot-instructions.md) and [skills](code/.github/skills): read-only discovery and restricted DEV write tooling.
- [`code/docs/design/ingestion-framework.md`](code/docs/design/ingestion-framework.md): pipeline contracts and verification queries.

## Prerequisites and permissions

Use Python 3.9+, Azure CLI, **go-sqlcmd**, and an active Fabric capacity (upstream used F8). The operator needs permission to create a workspace and assign it to the capacity, then Contributor access for demo items. Workspace role grants require an administrator. Azure resume/suspend operations and optional Logic App deployment require corresponding Azure permissions; role assignment requires an authorized role administrator.

For the agent workflow, install VS Code with Copilot agent mode and .NET 10 SDK (`dnx`); Node.js 22+ is an alternative described in the [technical README](code/README.md). Open **this project's `code` folder** as the VS Code workspace to load nested skills/configuration. Use an identity restricted to a dedicated DEV workspace: the MCP server does not enforce a workspace allow-list.

## Setup and deployment

From the community repository root, run these PowerShell commands, replacing placeholders before execution:

```powershell
Set-Location projects\haniftadjik\fabric-agentic-sap-ingestion\code
az login --tenant "<tenant-id>"
python scripts\fabric_env.py provision --capacity "<capacity-name-or-id>" --workspace-name "Agentic SAP Demo - DEV"
python scripts\fabric_env.py upload-data
python scripts\fabric_env.py control-db
python scripts\fabric_env.py status
python scripts\fabric_env.py deploy-reference --no-run
python scripts\fabric_env.py run pl_bronze_sap_master -p p_load_date=2026-11-12
python scripts\fabric_env.py sql "SELECT * FROM ctl.v_run_status ORDER BY started_at DESC"
python scripts\fabric_env.py sql --target lakehouse "SELECT _LOAD_DATE, COUNT(*) FROM dbo.sap_s4_ekpo GROUP BY _LOAD_DATE"
```

`provision` writes ignored `environment/fabric-environment.json`; do not copy someone else's identifiers. `deploy-reference` without `--no-run` deploys and runs once. It reads local assets relative to the script, deploys the child first, and resolves the master's child ID through the existing deployment helper. `--load-date` selects another sample date; `--reference-dir` optionally chooses another local folder, replacing the upstream Git `--ref` option.

Alternatively follow the [agent setup](code/README.md#run-the-demo-from-vs-code), build into `fabric`, then deploy with `python scripts\fabric_env.py deploy fabric\<name>.DataPipeline`. Review agent changes before approving writes or job runs.

## Verification, limitations and troubleshooting

- Offline validation: from `code`, run `python -m unittest discover -s tests -v`. Tests mock cloud operations; this import was not deployed to Azure/Fabric.
- Use dates **2026-11-12 through 2026-11-18**. The pipeline's default of yesterday will not match this fixed sample.
- FULL tables overwrite; INCREMENTAL tables append and skip completed dates using watermarks. There is no CDC merge, automatic catch-up, schema evolution or production scheduling. Run missing dates in chronological order.
- Authentication failures: check `az account show`, sign in to the intended tenant and restart MCP servers.
- No job starts: approve the run in a normal agent session (Autopilot can cancel approval), or use the CLI.
- Missing SQL tooling: install go-sqlcmd or query the warehouse in Fabric. The lakehouse SQL helper refreshes endpoint metadata before querying.
- Missing reference files: restore `code/reference-pipelines`; no `git fetch` or source remote is needed.

## Cost, security and cleanup

Fabric capacity, storage and optional Logic App runs can incur charges. Use an isolated non-production workspace and small capacity; do not grant the demo identity access to production. Keep generated environment/configuration files local.

```powershell
# Inspect destructive reset scope before opting in:
python scripts\fabric_env.py reset
# Only on your dedicated demo workspace:
python scripts\fabric_env.py reset --yes
```

Reset removes eligible items, **all bronze table directories**, and reseeds control tables; it retains landing files, lakehouse and warehouse. It does **not** stop billing. Remove temporary workspace access, delete demo-only resources when no longer needed, and suspend a dedicated capacity using the [resume/suspend commands and optional auto-pause deployment](code/README.md#cost-control-optional). Never pause a shared capacity without its owner's approval.

## Ownership, provenance and contribution

- **Owner:** Hanif Tadjik — haniftadjik@microsoft.com
- **Last updated:** 2026-12-10
- **Source:** https://github.com/Hanifff/fabric-agentic-sap-ingestion
- **Source commit:** `c65e5df82676264231c577fc54220df63a088fb5`
- **Reference pipeline source:** same repository, fallback commit `c5a957ec391d23e110cb19fa7798058ee7a69202`; the four `.platform`/pipeline JSON files are preserved byte-for-byte.
- **License:** [MIT](code/LICENSE), approved by Hanif Tadjik on 2026-12-10 for this import. The source commit did not include a license; the public source repository was not changed.
- The timed personal session runbook is excluded; technical deployment, reference fallback and cost guidance remain in the READMEs.
- Follow [community contribution guidelines](../../../CONTRIBUTING.md).
