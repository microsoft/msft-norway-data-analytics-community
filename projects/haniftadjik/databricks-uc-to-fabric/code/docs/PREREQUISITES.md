# Prerequisites (manual, one-time)

These are the things you provision **once**, by hand, before running
[`scripts/deploy.sh`](../scripts/deploy.sh). They are intentionally kept out of the
script because they involve networking, identity, and capacity decisions that should
stay under your control. The script only builds the demo data + governance on top.

> **Why the split?** Deploying a private Databricks workspace, Entra groups, a service
> principal, and a Fabric capacity is environment-specific and often governed by your
> platform team. Once they exist, the repeatable part — schema, sample table, and Unity
> Catalog policies — is what the script automates.

---

## 1. Azure Databricks workspace on a private VNet

- An **Azure Databricks Premium** workspace with **Unity Catalog** enabled.
- **VNet injection** with **secure cluster connectivity** (no public IPs).
- **Private endpoints** for the workspace and the Unity Catalog **storage account**
  (ADLS Gen2). Keep the storage account on **"Selected networks"** with `defaultAction =
  Deny` — never fully disabled, or Fabric credential vending returns 403.

### ADLS Gen2 firewall + NCC serverless private endpoints

This is the part the deploy script does **not** touch — provision it by hand once:

- **ADLS Gen2 storage** for Unity Catalog, firewalled to **"Selected networks"** with
  `defaultAction = Deny`, `publicNetworkAccess = Enabled`, and `resourceAccessRules` that
  allow the Databricks **Access Connector** and the **Fabric workspaces** wildcard (so the
  mirror's credential vending is trusted).
- An account-level **Network Connectivity Configuration (NCC)** in the workspace region,
  attached to the workspace, with **serverless private endpoints** to the storage account
  for **both** the `blob` and `dfs` sub-resources.
- **Approve** those private-endpoint connections on the Azure side (they land in a
  Databricks-managed resource group) so the state is `ESTABLISHED`. Without this,
  serverless queries against the firewalled storage fail with `403 AuthorizationFailure`.

You need **metastore admin** (to enable external data access) and **catalog owner**
rights (to grant `EXTERNAL USE SCHEMA`).

## 2. Entra ID groups (the personas)

Create **Entra-backed** security groups and sync them into Databricks (they must have an
`externalId` in Databricks so `is_account_group_member(...)` resolves). You need three:

| Role | Example group | What they see |
|------|---------------|---------------|
| Steward / manager | `grp-data-stewards` | all regions, unmasked |
| Analyst A | `grp-data-analysts-a` | one region only, sensitive column masked |
| Analyst B | `grp-data-analysts-b` | another region only, masked |

You pass these names to the script at its prompts.

## 3. Mirroring service principal

An Entra **service principal** registered as a **Databricks principal**, granted on the
catalog:

```sql
GRANT USE CATALOG        ON CATALOG <catalog> TO `<mirroring-sp>`;
GRANT USE SCHEMA         ON CATALOG <catalog> TO `<mirroring-sp>`;
GRANT EXTERNAL USE SCHEMA ON CATALOG <catalog> TO `<mirroring-sp>`;
GRANT SELECT             ON CATALOG <catalog> TO `<mirroring-sp>`;
```

> `EXTERNAL USE SCHEMA` is **not** part of `ALL PRIVILEGES` and only the **catalog owner**
> can grant it. This SP becomes the credential on the Fabric Azure Databricks connection.

## 4. Microsoft Fabric capacity + workspace

- A **Fabric capacity** (F-SKU or trial) and a **Fabric workspace**.
- A **VNet data gateway** (or **trusted workspace access**) so Fabric can reach the
  private Databricks workspace and firewalled storage.
- **External data access** enabled on the Databricks metastore (credential vending).

## 5. Tooling on your machine

- **Databricks CLI** (v0.2+) configured with a profile that can create schemas/volumes
  and deploy Asset Bundles.
- **Azure CLI** (`az`) if you use Key Vault for Policy-Weaver secrets.
- **Python 3.10+** and the **Policy-Weaver** package for the governance-inheritance step.

> **What `scripts/deploy.sh` does NOT do:** it never provisions networking, the NCC, the
> ADLS firewall, identity, or the Fabric capacity. Those are the manual prerequisites in
> sections 1–4 above — provision them once, then the script builds only the demo data +
> governance on top.

---

## After the script: mirror + inherit governance

1. **Mirror** — In Fabric: *New item → Mirrored Azure Databricks Catalog*, point it at
   the workspace + catalog (via the VNet data gateway, credentialed by the mirroring SP).
2. **Policy-Weaver** — Copy
   [`scripts/policy-weaver-config.example.yaml`](../scripts/policy-weaver-config.example.yaml)
   to `scripts/policy-weaver-config.yaml`, fill in your IDs, and run Policy-Weaver. It
   reads the applied UC grants + row/column policies and creates equivalent **OneLake
   data-access roles** on the mirror.
3. **Detach for the mirror** — Credential vending cannot read a table that *has* a row
   filter or column mask, so after Policy-Weaver has captured them, detach the policies
   from **both** tables (the mirror then reads, while the OneLake roles keep enforcing
   the same rules):
   ```sql
   ALTER TABLE <catalog>.<schema>.operations_flat  DROP ROW FILTER;
   ALTER TABLE <catalog>.<schema>.operations_flat  ALTER COLUMN amount_eur DROP MASK;
   ALTER TABLE <catalog>.<schema>.cost_ledger_flat DROP ROW FILTER;
   ALTER TABLE <catalog>.<schema>.cost_ledger_flat ALTER COLUMN amount_eur DROP MASK;
   ```
   > Do **not** re-run Policy-Weaver after detaching — with no applied policies to
   > discover, it would replace the roles with an empty set. Re-apply first if needed.

## What Policy-Weaver carries (and what it doesn't)

| Unity Catalog construct | Carried to OneLake? |
|-------------------------|---------------------|
| Group `SELECT` grant | Yes |
| Row filter (RLS) | Yes (as a row predicate) |
| Column mask | Yes (column excluded from the role) |
| Group → member mapping | Yes (resolved to Entra object id) |
| Per-user (not group) policies | No — no OneLake equivalent |
| Non-read grants (e.g. `MODIFY`) | No — OneLake roles are read-side only |
| UC tags, lineage, ABAC | No |
