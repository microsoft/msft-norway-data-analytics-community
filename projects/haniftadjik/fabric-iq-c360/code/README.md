# Fabric IQ — Customer 360 Data Agent Demo

> ⚠️ **Proof of concept — not production ready.** This is a demo/PoC setup intended to
> illustrate the Fabric Data Agent + ontology pattern. It is **not** hardened, secured,
> performance-tuned, or supported for production use. Review and adapt before any real deployment.

A self-contained Microsoft Fabric demo that shows how a **Data Agent** reasons over a
clean, business-friendly Customer 360 model — and how **adding an ontology** improves
that reasoning on the *same* data.

All items are Fabric git-integration source, so the whole workspace can be deployed
from this repo (see [Deploy to Fabric](#deploy-to-fabric)).

> This is a **generic demo** using the placeholder name `Contoso` — no customer,
> tenant, or personal data is included. Synthetic **sample data is included** in
> [`data/silver/`](data/silver) so the pipeline runs end to end (see [Sample data](#sample-data)).

## What's in the demo

The scenario: an operations Customer 360 (alarm events, false-alarm rates, support
cases, service effort, and a composite risk score) rolled up across customers, sites,
and regions. Two Data Agents answer the same questions — one **without** an ontology
and one **with** — so you can compare reasoning quality live.

| Layer | Items |
|-------|-------|
| **Notebooks** | `01-c360-agent-silver-prep-dev`, `01-c360-transform-gold-dev`, `01-c360-gold-agent-prep-dev`, `01-c360-data-agent-config-dev`, `01-c360-data-agent-evaluate-dev` |
| **Lakehouses** | `lh_c360_dev_wus_silver_01`, `lh_c360_dev_wus_gold_01`, `lh_c360_data_agent_evaluation_result_01` |
| **Data Agents** | `da-c360-no-ontology-dev-wus-001`, `da-c360-ontology-dev-wus-001`, `da-c360-shortcut-dev-wus-001` |
| **Semantic / Ontology** | `sm-c360-ai-dev-wus001`, `ont_c360_dev_wus_01` |
| **Report / Reflex / Environment** | `Customer_360_Report`, `False_Alarm_Rate_Activiator`, `data-agent-demo` |

### Repository layout

```
src/fabric/
  Notebooks/        # Silver->Gold transform, metadata prep, agent config & evaluation
  Data-Sources/     # Lakehouses (silver, gold, evaluation results)
  Semantic-Layer/   # Semantic model, ontology, report, reflex
  Agents/           # Data Agent definitions (with / without ontology)
agent-instructions/ # Agent + data-source instruction text (fetched by the config notebook)
data/silver/        # Synthetic CSV seed data for the Silver tables
```

## Deploy to Fabric — step by step

This repo is structured for **Fabric Git integration**, so deployment is a sync rather
than a custom script.

- **Prerequisites**
  - A Microsoft Fabric workspace assigned to an active **Fabric capacity**.
  - Permission to configure **Git integration** on that workspace.
  - **Your own Git repository** (see next step) — you connect Fabric to a repo *you* own,
    not to this source repo.
- **Create your own copy of the community repo**
  - This repository is the maintainer's source; you don't connect your workspace to it
    directly. Instead, copy its contents into a **new repository in your own GitHub
    account/org** (use **Use this template**, fork, or clone-and-push).
  - Fabric then syncs against *your* repo, so you have write access and an isolated history.
  - In `01-c360-data-agent-config-dev`, set `GITHUB_OWNER` / `GITHUB_REPO` /
    `GITHUB_BRANCH` to your own copy. Keep `GITHUB_PATH` set to
    `projects/haniftadjik/fabric-iq-c360/code`. If private, provide `GITHUB_TOKEN`
    through the runtime environment or an approved secret store, never saved source.
    The seed notebook reads uploaded CSVs from OneLake, not GitHub.
- **Connect the repo**
  - Open **Workspace settings → Git integration**.
  - Select **your** repository and the branch containing this import.
  - Set the source folder to **`projects/haniftadjik/fabric-iq-c360/code/src/fabric`**.
  - Click **Connect**, then **Update all** to import every item.
- **Load the sample data**
  - In the **`lh_c360_dev_wus_silver_01`** Lakehouse → **Files**, create a `seed` folder and
    upload the four CSVs from [`data/silver/`](data/silver) into `Files/seed/`.
  - Run **`00-c360-load-sample-data-dev`** — it reads `Files/seed/*.csv` and writes them as
    Delta tables into the Silver Lakehouse.
- **Run the notebooks in order** (top to bottom in each)
  - `01-c360-agent-silver-prep-dev` — prepare & describe Silver tables.
  - `01-c360-transform-gold-dev` — build the Gold star schema + KPI tables.
  - `01-c360-gold-agent-prep-dev` — apply Gold table/column descriptions.
  - `01-c360-data-agent-config-dev` — wire data sources, few-shots, instructions.
    (Runs standalone — it fetches its instruction text from [`agent-instructions/`](agent-instructions);
    configure its repository settings and runtime authentication if your copy is private.)
  - `01-c360-data-agent-evaluate-dev` — evaluate agent answers.
- **Repoint the Direct Lake semantic model** (needed on a new workspace)
  - `sm-c360-ai-dev-wus001` is Direct Lake and points at the *original* gold lakehouse by
    OneLake path, so on a fresh workspace it must be repointed to the new one.
  - Open the semantic model → **Edit tables / manage Direct Lake source** → select this
    workspace's **`lh_c360_dev_wus_gold_01`** → save and refresh.
  - The report and the agent's semantic-model data source then read local data.
- **Publish the Data Agent**
  - Open the Data Agent → **Publish**.
  - Copy the **published endpoint URL** (needed by the frontend below).
- **Optional**
  - Item names use a `-dev-wus-001` convention — rename to match your environment/region
    before syncing if desired.

## Add a frontend: use the Rayfin app on top

This repo intentionally ships **no frontend app** — only the Fabric assets. To show the
demo "in action" with a chat experience, put **any** frontend on top of the published
Data Agent. The **Rayfin app** is a good fit and drives this end to end; the same
contract works for a custom Streamlit/React/Next.js UI. A frontend needs just two things:
**authentication** and the **chatbot call flow**.

### Configure the frontend — step by step

- **Choose an authentication method** (token for scope `https://api.fabric.microsoft.com/.default`)
  - **User sign-in** (device code / interactive) — best for workshops and live demos.
  - **Azure CLI** (`az login`) — convenient for local development.
  - **Service Principal** (app registration client ID + secret) — best for automated/production hosting.
- **Set the configuration values** in the frontend
  - `AZURE_TENANT_ID` — Entra ID tenant used for sign-in.
  - `AZURE_CLIENT_ID` / `AZURE_CLIENT_SECRET` — Service Principal auth (only if using SPN).
  - `DATA_AGENT_PUBLISHED_URL` — the published Data Agent endpoint from the Publish step.
  - `DATA_AGENT_WORKSPACE_ID` — the workspace hosting the agent.
- **Wire up the call flow**
  - Acquire the Entra ID token using the chosen method.
  - Send the user's question with the token as a **Bearer** credential to `DATA_AGENT_PUBLISHED_URL`.
  - Use either connection style: **Direct** (OpenAI-compatible SDK → published URL) or
    **Foundry** (AI Project client → Foundry Responses API).
  - Render the grounded answer returned by the agent.
- **Verify**
  - Sign in, ask one of the example questions below, and confirm an answer is returned.
  - Switch between the **ontology** and **no-ontology** agents to compare reasoning.

### Chatbot flow (reference)

```
User question
   |
Frontend (Rayfin app / any UI)
   |  acquire Entra ID token (User / Azure CLI / Service Principal)
   v
Published Data Agent endpoint
   |- Direct:  OpenAI-compatible SDK -> published Data Agent URL
   |- Foundry: AI Project client -> Foundry Responses API
   v
Data Agent routes to Ontology / Semantic model / Lakehouse
   v
Grounded answer with insights -> rendered in the frontend
```

### Example questions to try in the UI

- "Which sites have the highest average risk scores?"
- "Which customers have the worst false-alarm rates this month?"
- "Show me total alarm events by customer for the last 30 days."
- "Which customers had an increase in risk score this month vs. last?"
- Run the same prompts against the **ontology** and **no-ontology** agents to compare
  reasoning quality.

## Sample data

Synthetic, deterministic seed data lives in [`data/silver/`](data/silver) and feeds the
four Silver tables the demo builds on:

- `dim_customer.csv` — 60 customers (`customer_id` `001`–`060`), segment, region, active flag.
- `dim_site.csv` — 120 sites (2 per customer) with region-derived `country_code`.
- `dim_date.csv` — daily calendar, 2025-08-01 → 2026-05-31 (304 days).
- `fact_customer_site_daily.csv` — 36,480 rows at customer-site-date grain: alarm events,
  false alarms, support cases, service minutes, and a composite `risk_score` (0–1) spread
  across all bands (Low / Medium / High / Critical).

The data is entirely fictional (placeholder `Contoso`, generic `Region North/South/East/West`)
and contains no real customer, tenant, or personal data. Load it with the
`00-c360-load-sample-data-dev` notebook (see [Deploy to Fabric](#deploy-to-fabric--step-by-step)).

## License

See [LICENSE](LICENSE).
