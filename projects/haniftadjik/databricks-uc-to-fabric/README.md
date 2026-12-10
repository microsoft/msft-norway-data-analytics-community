# Databricks Unity Catalog to Microsoft Fabric

> **Demo only, provided as-is, not production-ready or a supported Microsoft product.** Use synthetic data and dedicated resources. Policy translation and every consumer's effective access must be verified before exposing real data.

## Overview and architecture

Create synthetic silver tables in Azure Databricks, apply Unity Catalog table/row/column policies, and make the data available through a Fabric mirrored catalog. An external Policy-Weaver installation translates supported policies into OneLake roles; a Fabric notebook materializes a gold aggregate.

```mermaid
flowchart LR
    CSV[Synthetic CSVs] --> Volume[Unity Catalog volume]
    Volume --> Bundle[Databricks bundle notebooks]
    Bundle --> Silver[Governed silver Delta tables]
    Silver -->|Credential vending / zero-copy read| Mirror[Fabric mirrored catalog]
    UC[Unity Catalog policies] --> PW[External Policy-Weaver] --> Roles[OneLake roles]
    Roles --> Mirror
    Mirror --> Gold[Fabric notebook / gold table]
```

### Components

- [`code/scripts/deploy.sh`](code/scripts/deploy.sh): interactive schema/volume creation, upload, bundle deploy and run.
- [`code/src/adb`](code/src/adb): bundle and two notebooks for silver tables and governance.
- [`code/src/fabric/notebooks`](code/src/fabric/notebooks): gold aggregation notebook.
- [`code/samples`](code/samples): two synthetic CSV datasets.
- [`code/docs/PREREQUISITES.md`](code/docs/PREREQUISITES.md): technical networking, identity and mirror configuration.
- [`code/scripts/policy-weaver-config.example.yaml`](code/scripts/policy-weaver-config.example.yaml): placeholder configuration, not a bundled Policy-Weaver implementation.

## Prerequisites and permissions

Follow the [technical prerequisites](code/docs/PREREQUISITES.md) before deployment: Azure Databricks Premium with Unity Catalog, private networking, ADLS Gen2, approved NCC serverless private endpoints, synced Entra groups, mirroring service principal, Fabric capacity/workspace, and a suitable gateway/access path. Enabling external data access requires metastore administration; `EXTERNAL USE SCHEMA` requires the catalog owner.

The deploying identity needs schema/volume creation, data upload, table/function/grant management and job/bundle deployment permissions. The Fabric operator needs permission to create the mirror and lakehouse/notebook and manage the applicable OneLake roles. Use distinct test users for persona checks.

Install Bash (Git Bash or WSL on Windows) and a current Databricks CLI that supports Asset Bundles; authenticate a profile for the target workspace. Bundle tasks omit explicit clusters and require workspace serverless notebook-job support. Policy-Weaver is a **separate prerequisite**, requiring Python 3.10+ and installation/authentication according to the chosen upstream package/version. Its implementation and executable invocation are not supplied by this source, so no unverified installation command is claimed here.

## Setup and deployment

From the community repository root in PowerShell:

```powershell
Set-Location projects\haniftadjik\databricks-uc-to-fabric\code
databricks auth login --host "https://<workspace>.azuredatabricks.net" --profile DEMO
bash scripts/deploy.sh
```

Answer the prompts with `DEMO`, workspace URL, existing catalog, a **dedicated** silver schema/volume and three synced groups plus regions. The script uploads both CSVs and executes `databricks bundle deploy -t dev` followed by `databricks bundle run uc_to_fabric_demo -t dev`, passing your answers as bundle variables. It does not create networking, identities or capacities.

Then:

1. In Fabric, create a **Mirrored Azure Databricks Catalog** using the prepared service principal and gateway.
2. Copy the example locally with `Copy-Item scripts\policy-weaver-config.example.yaml scripts\policy-weaver-config.yaml`; fill in your identifiers and obtain secrets securely. This file is ignored; never commit it.
3. Run your separately installed Policy-Weaver while UC policies are still attached. Confirm generated roles and effective access for each test persona, including that no broad/default reader or elevated workspace role bypasses the intended restrictions.
4. Credential vending cannot read these policy-bearing tables. The [technical guide](code/docs/PREREQUISITES.md#after-the-script-mirror--inherit-governance) shows the explicit SQL to detach policies after capture. **Detaching removes enforcement for direct UC readers**; OneLake rules protect the Fabric route only. Isolate this demo and restrict direct UC access before detaching.
5. Import `code/src/fabric/notebooks/01-gold-from-mirror.Notebook`, attach the target lakehouse, and edit `mirrored_catalog` and `silver_schema`. Run as a steward allowed to read `amount_eur`; restricted roles may exclude that column entirely. Apply separate access controls to the materialized gold table.

## Validation and troubleshooting

- Local, non-cloud syntax check from `code`: `bash -n scripts/deploy.sh`. No cloud deployment is performed by that check.
- Check Databricks job task results and the two silver tables, then test steward and analyst identities separately in Fabric.
- Storage 403: verify firewall settings, trusted access configuration, and approved **both blob and dfs** private endpoints. Do not solve this by opening public access indiscriminately.
- Group resolution failures: ensure groups are account-level, Entra-backed and synced with an external ID.
- The script treats any schema/volume creation error as “exists”; if uploads fail, inspect permissions and existence rather than assuming provisioning succeeded.
- Policy-Weaver is external and its translation/version compatibility must be verified. Do not rerun it after policies are detached without first reapplying them; the source warns that otherwise roles can be replaced with an empty set.
- This is not universal governance inheritance: per-user rules, write grants, tags, lineage and ABAC are not carried. Column exclusion is not equivalent to a masked numeric value.

## Cost and cleanup

Expect Databricks/serverless job, ADLS storage, private endpoint, gateway and Fabric capacity/Spark charges. There is no automated teardown. Stop jobs, remove the demo bundle's deployed resources using your recorded profile/target/variables, and delete only the dedicated sample schema/volume/tables/functions. Remove the Fabric mirror, notebook, gold table/lakehouse and demo-only roles/connections. Revoke temporary grants and secrets. Suspend/delete dedicated capacities and delete dedicated networking/storage only after checking dependencies; do not remove shared platform resources. Deleting a bundle job alone does not delete its data.

## Ownership, provenance and license

- **Owner:** Hanif Tadjik — haniftadjik@microsoft.com
- **Last updated:** 2026-12-10
- **Source:** https://github.com/Hanifff/databricks-uc-to-fabric
- **Source commit:** `f2df6d31319ce65609209d6f68ca062614e335d5`
- **Import correction:** split two accidentally concatenated `spark.sql` calls in the governance notebook so its grant cell parses and executes; the intended grants are unchanged.
- **License:** original [BSD 2-Clause license](code/LICENSE) retained unchanged.
- The Word article is excluded; its links are replaced by runnable setup/prerequisite guidance.
- Follow [community contribution guidelines](../../../CONTRIBUTING.md).
