# databricks-uc-to-fabric

Bring **governed Databricks Unity Catalog silver data into Microsoft Fabric** when the
Databricks workspace and its storage sit behind private endpoints and a VNet — without
copying the data and without weakening security.

This runnable sample includes technical prerequisites, a provisioning script, notebooks,
and synthetic data. The original article and Word document are intentionally not included.
See the [project overview](../README.md) for provenance, limitations and cleanup.

> **Starting point — the silver layer.** For demonstration this repo starts from the
> **silver** layer (flattened, query-ready tables) and governs it. That is a deliberate,
> simple choice: in a real build the starting point depends on your situation and each
> use case — you might begin at bronze, gold, or a curated mart. Swap the sample tables
> for your own and the same flow applies.

---

## What you get

- **Manual prerequisites** you provision once (see [docs/PREREQUISITES.md](docs/PREREQUISITES.md)):
  an Azure Databricks workspace on a **private VNet**, the **firewalled ADLS Gen2 storage
  with an NCC + serverless private endpoints**, **Entra ID groups** for the personas, a
  **service principal** for the mirror, and a **Fabric capacity**. The deploy script does
  **not** touch any of this — it only builds the demo data + governance on top.
- **One script** — [scripts/deploy.sh](scripts/deploy.sh) — that prompts you for your
  names in the terminal, uploads the sample data, and deploys + runs a **Databricks Asset
  Bundle** (two notebooks) that build the silver tables and apply Unity Catalog governance.
- **Databricks notebooks + a bundle** in [src/adb](src/adb) — the same medallion pattern
  you'd use in production (`databricks.yml` wiring notebooks into a job).
- **A Fabric notebook** in [src/fabric](src/fabric) — reads the mirrored silver and builds
  a small gold aggregate for the semantic model / Power BI.
- **Generic, non-sensitive sample data** in [samples/](samples) — two synthetic datasets
  (`operations`, `cost_ledger`) with `region` and `amount_eur` columns so the demo can
  show all three governance dimensions.

### Three governance dimensions demonstrated

| Group | `operations_flat` | `cost_ledger_flat` | Rows | `amount_eur` |
|-------|:---:|:---:|------|------|
| steward | ✅ | ✅ | all regions | visible |
| analyst A | ✅ | ❌ | region A only | masked |
| analyst B | ✅ | ✅ | region B only | masked |

**Table-level access** (who sees which table), **row-level security** (region-scoped
rows), and a **column mask** (the sensitive `amount_eur`) — all authored once in Unity
Catalog and inherited into Fabric via Policy-Weaver.

---

## Quick start

1. **Provision the prerequisites** once — follow [docs/PREREQUISITES.md](docs/PREREQUISITES.md).
2. **Open this `code` directory** locally.
3. **Run the script and answer the prompts** (profile, workspace URL, catalog, schema,
   group names):
   ```bash
   bash scripts/deploy.sh
   ```
   Nothing is hard-coded — every name comes from your answers. The script uploads the
   sample data and deploys + runs the bundle.
4. **Mirror the catalog in Fabric**, **run Policy-Weaver** to inherit the governance as
   OneLake roles, then **build gold** with the Fabric notebook. Steps are in
   [docs/PREREQUISITES.md](docs/PREREQUISITES.md).

The script only creates the silver schema/volume, loads the sample data, and runs the
governance notebooks. It never touches your networking, identity, or capacity — those
stay under your control as manual prerequisites.

---

## Repository layout

```
databricks-uc-to-fabric/
├── docs/
│   └── PREREQUISITES.md                 # manual, one-time setup (VNet, groups, SPN, Fabric)
├── samples/
│   ├── operations_2026-06.csv           # generic operations sample
│   └── cost_ledger_2026-06.csv          # restricted cost-ledger sample
├── src/
│   ├── adb/                             # Databricks Asset Bundle
│   │   ├── databricks.yml               # bundle: notebooks wired into a job
│   │   └── notebooks/
│   │       ├── 01-raw-to-silver.ipynb   # load samples into flat silver tables
│   │       └── 02-governance.ipynb      # table access + row filter + column mask
│   └── fabric/
│       └── notebooks/
│           └── 01-gold-from-mirror.Notebook/   # gold aggregate over the mirror
├── scripts/
│   ├── deploy.sh                        # name-prompted: upload + bundle deploy/run
│   └── policy-weaver-config.example.yaml
├── LICENSE
└── README.md
```

---

## The four options at a glance

There are several ways to land governed silver data in Fabric. This sample
automates the Databricks portion of **Option 1 (Mirror Unity Catalog from Fabric)** — zero copy, UC
stays the source of truth — and the governance-inheritance step with Policy-Weaver.

| # | Option | Copies data? | Read / Write |
|---|--------|--------------|--------------|
| 1 | Mirror Unity Catalog from Fabric | No (shortcuts to storage) | Read only |
| 2 | Store in OneLake, then surface it | No (single copy in OneLake) | Read/write |
| 3 | Store in OneLake + publish metadata + Policy-Weaver | No (single copy) | Read/write |
| 4 | Shortcut to storage, or copy/ingest | Shortcut no, copy yes | RO / RW |

See [technical prerequisites](docs/PREREQUISITES.md) for networking and the manual
mirror/governance steps. Mirroring is read-only and requires credential vending; gold
tables are separately materialized in a Fabric lakehouse. Policy-Weaver is external,
not bundled or installed by `deploy.sh`.

---

## License

BSD 2-Clause — see [LICENSE](LICENSE).
