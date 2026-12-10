# Fabric IQ Customer 360: compare agents with and without ontology

**Owner:** Hanif Tadjik — haniftadjik@microsoft.com  
**Last updated:** 2026-12-10  
**Status:** Demo/proof of concept only; not production-ready or supported.

## Overview and architecture

This Fabric-only demo models fictional customers, sites, alarm events, false alarms,
support effort and risk. Two Data Agents answer the same business questions over the
same Gold model, with and without an ontology, to explore differences in grounding.
No frontend is included and neither accurate answers nor production controls are guaranteed.

```mermaid
flowchart LR
  CSV[4 synthetic Silver CSVs] --> Seed[Seed notebook / Files seed]
  Seed --> Silver[Silver Lakehouse]
  Silver --> Transform[Gold transform and metadata notebooks]
  Transform --> Gold[Gold Lakehouse]
  Gold --> Model[Direct Lake semantic model]
  Gold --> Ontology[Customer 360 ontology]
  Model --> Plain[Agent without ontology]
  Gold --> Plain
  Model --> Enhanced[Agent with ontology]
  Gold --> Enhanced
  Ontology --> Enhanced
  Plain --> Eval[Evaluation notebook / result Lakehouse]
  Enhanced --> Eval
  Model --> Report[Report / Reflex sample]
```

### Components and execution root

| Location under `code` | Role |
|---|---|
| [data/silver](code/data/silver) | 60 customers, 120 sites, 304 dates and 36,480 daily fact rows |
| [src/fabric/Notebooks](code/src/fabric/Notebooks) | Six Fabric notebooks: load, Silver metadata, Gold transform, Gold metadata, agent configuration and evaluation |
| [src/fabric/Data-Sources](code/src/fabric/Data-Sources) | Silver, Gold and evaluation Lakehouse definitions/shortcuts |
| [src/fabric/Semantic-Layer](code/src/fabric/Semantic-Layer) | Semantic model, ontology, report and Reflex assets |
| [src/fabric/Agents](code/src/fabric/Agents) | With/without-ontology agents and a shortcut agent |
| [agent-instructions](code/agent-instructions) | Runtime instructions fetched by the agent configuration notebook |

The upstream directory spelling `Transoform` is deliberately preserved. `code` is
the execution root, not the community repository root. See also the
[imported technical README](code/README.md).

## Prerequisites, permissions and costs

- Fabric workspace assigned to active capacity; workspace admin permissions to connect
  Git, repository access and the relevant tenant Git integration settings enabled.
- Contributor or higher for authoring/running notebooks and agents; access to all data
  sources, Read/Build on the semantic model, and tenant/region availability for Data
  Agents, ontology and evaluation preview features.
- Fabric Spark runtime and the supplied `data-agent-demo` environment. Review and
  publish its library settings before notebook execution.
- A repository/branch you control for your deployment. Do not connect a workspace
  with write-back access to the shared community repository without maintainer approval.
- Spark, storage, capacity, agents and evaluation consume paid resources. Git import
  alone does not populate tables. Local static inspection below needs no Azure sign-in
  and does not create resources. Never use real customer data for this demo.

## Local inspection (no cloud execution)

From the community repository root:

```powershell
Set-Location projects\haniftadjik\fabric-iq-c360\code
Get-ChildItem data\silver\*.csv | ForEach-Object {
    "{0}: {1} rows" -f $_.Name, @(Import-Csv -LiteralPath $_.FullName).Count
}
Get-ChildItem src\fabric\Notebooks -Recurse -Filter notebook-content.py |
    Select-Object FullName
```

Expected CSV row counts: `dim_customer` 60, `dim_site` 120, `dim_date` 304,
`fact_customer_site_daily` 36,480. Dates are fixed to 2025-08-01 through 2026-05-31:
questions about "this month" or "last 30 days" can be empty later; use explicit dates.
There is no upstream local unit-test suite. Do **not** run the notebook `.py` files
with local Python as a substitute for Fabric: they require Spark/Fabric services.

## Deploy in Fabric

1. Copy/fork the community repository into a repository you control, retaining this
   project's path. Select the branch that actually contains the import, not blindly `main`.
2. In **Workspace settings → Git integration**, select your repository and branch.
   Set the Git source folder to exactly:
   **`projects/haniftadjik/fabric-iq-c360/code/src/fabric`**.
   Connect and **Update all**. `agent-instructions` and CSV contents are outside that
   folder and are intentionally not synchronized as Fabric items.
3. Before any run, rebind the imported items as described below. Publish the imported
   environment and attach it to the agent notebooks.
4. Upload the four files from local `code\data\silver` into the Silver Lakehouse's
   **Files/seed/** folder. Attach Silver as the seed notebook's default Lakehouse.
5. Run the following Fabric notebooks top-to-bottom, one at a time:
   - `00-c360-load-sample-data-dev` — overwrites the four Silver Delta tables.
   - `01-c360-agent-silver-prep-dev` — sets Silver descriptions.
   - `01-c360-transform-gold-dev` — builds Gold tables.
   - `01-c360-gold-agent-prep-dev` — sets Gold descriptions.
6. Repoint and refresh the Direct Lake model; review ontology entity/table mappings.
7. Configure `01-c360-data-agent-config-dev`:
   - Set `GITHUB_OWNER`, `GITHUB_REPO`, `GITHUB_BRANCH` to your deployed copy/branch.
   - Keep `GITHUB_PATH = "projects/haniftadjik/fabric-iq-c360/code"`.
   - Public instruction downloads need no token. For private repositories, supply a
     narrowly scoped `GITHUB_TOKEN` in the runtime environment or approved secret store;
     do not paste it into saved notebook code or outputs.
   - Run once with `DATA_AGENT_NAME = "da-c360-no-ontology-dev-wus-001"` and again with
     `"da-c360-ontology-dev-wus-001"` to configure both comparisons.
8. Open both agents, verify their sources and publish them. Run
   `01-c360-data-agent-evaluate-dev` only after reviewing its target agent and result
   Lakehouse. Compare answers and generated queries on explicitly dated sample questions.

### Rebinding checklist — mandatory on a new workspace

Serialized upstream workspace/item IDs are preserved, **not deployment defaults**.
No IDs were mass-replaced: item identity and relationship references are not interchangeable.

- Notebook `# META` default/known Lakehouse, workspace and environment bindings:
  attach local Silver/Gold/result Lakehouses and environment in the Fabric UI.
- Semantic model `expressions.tmdl`: repoint **Edit tables / manage Direct Lake source**
  to your new Gold Lakehouse; configure credentials and refresh.
- Lakehouse shortcuts: inspect `shortcuts.metadata.json` for original workspace/item
  targets and recreate/repoint shortcuts before use.
- Ontology bindings, report semantic-model links, Reflex source/action settings and
  agent draft/published data-source configurations: verify each refers to local items.
  Review Reflex actions before enabling; do not send notifications to upstream recipients.
- Agent configuration resolves source names: keep expected Lakehouse/model/ontology names
  or update the configuration consistently. Git source names alone do not prove binding.

## Troubleshooting, security and cleanup

- Missing seed data: confirm `Files/seed` belongs to the attached **Silver** Lakehouse,
  that four CSVs were uploaded, and rerun the load notebook only in your demo workspace.
- Instruction HTTP 404: check owner/repository/branch plus the monorepo `GITHUB_PATH`.
  HTTP 401/403: review private-repo authentication and permissions, without exposing tokens.
- Import succeeds but tables/agents fail: check the binding checklist, published environment,
  tenant preview availability and underlying item permissions.
- Wrong/empty answers: refresh the model, inspect generated queries, verify date coverage
  and confirm whether you are testing the intended published agent.
- GUIDs and public sample endpoints in source are identifiers, not credentials. They
  still require review/repointing. Use synthetic data only and least privilege; optional
  frontends must implement authentication/authorization rather than exposing owner tokens.
- Stop notebook/evaluation jobs and delete only your disposable workspace/resources.
  Capacity billing continues until managed by its owner. No automated teardown is supplied.

## Provenance, license and contribution

Local import validation on 2026-12-10 verified all 114 source files were present,
83 JSON/platform files parsed, all local Markdown links resolved and the four CSV
row counts matched those above. No upstream local test suite exists; Fabric import,
Spark execution, model refresh and agent evaluation were not run.

Imported from [Hanifff/fabric-iq-c360](https://github.com/Hanifff/fabric-iq-c360),
commit `5b328e10b69f098c89f626905d919a3d66b94b0f`.
The original [BSD 2-Clause license](code/LICENSE) is retained; no relicensing is implied.
The fictional Contoso datasets and runtime agent instructions are included. Blogs,
articles, presentations, personal notes, Office/PDF documents, Git history and caches
are not included. Local changes adapt deployment/instruction paths to this monorepo;
serialized Fabric identifiers remain intact.

Follow [CONTRIBUTING.md](../../../CONTRIBUTING.md) and the
[community security policy](../../../SECURITY.md).
