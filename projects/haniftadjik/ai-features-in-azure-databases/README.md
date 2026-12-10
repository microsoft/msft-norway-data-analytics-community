# AI features in Azure databases

Compare keyword, vector, hybrid and graph retrieval over the same 1,000 synthetic
operations tickets. The Flask application and executable notebook demonstrate how
retrieval quality changes grounded answers without changing the question.

**Demo only, not production-ready.** Deployment creates billable Azure resources
and data loaders recreate demo stores. Use an isolated subscription/resource group
and synthetic data; do not point the loaders at existing business databases.

## Architecture and components

```text
Synthetic tickets.csv -> loaders -> Cosmos DB for NoSQL (keyword/vector/hybrid)
                               \-> PostgreSQL 16 (pgvector + DiskANN + Apache AGE)
Browser -> local Flask application -> both databases -> retrieved evidence
                               \-> Microsoft Foundry -> grounded answer
PostgreSQL azure_ai extension ----> Foundry using server managed identity
```

- [`code/app/`](code/app/): Flask routes, runnable HTML templates, JavaScript,
  database queries, graph visualization and citation checking.
- [`code/tools/`](code/tools/): deterministic data generator, three data loaders,
  live-service preflight and smoke checks.
- [`code/data/tickets.csv`](code/data/tickets.csv): synthetic maritime, energy,
  payments and retail incidents; no customer dataset is required.
- [`code/infra/terraform/`](code/infra/terraform/): database resources, Foundry model
  deployments, Entra administrators, managed identities, firewall and role assignments.
- [`code/src/ai-db-demos.ipynb`](code/src/ai-db-demos.ipynb): executable notebook
  using the same functions, with retained sample outputs for offline inspection.
  Executing it still requires the live services.
- [`code/.env.example`](code/.env.example) and
  [`terraform.tfvars.example`](code/infra/terraform/terraform.tfvars.example):
  technical configuration templates, not credentials.

## Prerequisites, permissions and costs

- Bash on Linux/macOS or WSL on Windows, Python **3.12** with `venv` and pip,
  Azure CLI, Terraform **1.9+**, `curl`, and internet access to package registries.
  Use the Linux versions of these tools inside WSL.
- An Azure subscription permitting resource creation and role assignments:
  Owner, or Contributor plus an appropriate role-assignment administrator.
  The deploying identity becomes PostgreSQL Entra administrator and receives
  database/inference data-plane roles. Subscription access alone does not grant
  Cosmos DB data-plane access.
- A region and subscription with quota for the model deployments in
  [`variables.tf`](code/infra/terraform/variables.tf), including the configured
  embedding and chat model versions. Availability is not guaranteed.
- PostgreSQL defaults to `GP_Standard_D4ds_v5`, 32 GiB; Cosmos DB uses autoscale
  with a 5,000 RU/s ceiling, and Foundry inference is metered. Database compute,
  storage, autoscale minimums and inference incur charges even for a small demo.
  Review the Terraform plan and Azure pricing before deployment.

## Setup and deployment

Start at **this project directory**, then enter `code`. Keep all following commands
in that directory; `scripts/setup.sh` resolves its Terraform paths from its own
location and changes back to the code root before loading data.

```bash
cd code
az login
az account set --subscription "<your-subscription-id>"
bash scripts/setup.sh --location swedencentral --prefix aidb --no-run
```

The script writes local `infra/terraform/terraform.tfvars`, initializes Terraform,
asks for approval of the apply, writes `.env`, creates `.venv`, installs
`requirements.txt`, and loads all three stores. Review the plan before confirming.
Use a unique lowercase prefix (2–12 letters/digits) and supported region.
`--infra-only` stops after provisioning; `--yes` explicitly skips apply approval.
Re-running the full setup invokes all loaders with `--recreate`.

The subprocess cannot activate your parent shell. Activate the environment
explicitly before starting the application or running checks:

```bash
source .venv/bin/activate
python -m tools.preflight
python -m app.app
```

Open <http://127.0.0.1:5000>, compare exact code `ERR-5012` with a paraphrased
symptom such as `equipment shaking when running hard`, then inspect the
PostgreSQL and graph pages. To execute the notebook, select this virtual
environment as its Jupyter/VS Code kernel.

For an existing environment, use `.env.example` as a starting point and supply
your own endpoints/model deployment names. The Terraform-generated `.env` is the
recommended complete configuration. Never commit `.env`, Terraform state,
access tokens, or real tenant-specific configuration.

## Validation

From `code`, these local checks do not contact Azure:

```bash
bash -n scripts/setup.sh
python -m compileall -q app tools
```

The generator is also runnable with `python -m tools.generate_tickets`; it
**overwrites** `data/tickets.csv` deterministically.

After deliberate deployment, run the existing live checks:

```bash
source .venv/bin/activate
python -m tools.preflight
python -m tools.smoke
```

These call Azure and may incur inference charges. Setup currently tolerates a
failed preflight, so run it explicitly and resolve failures before the demo.
No Azure deployment, inference calls or destructive tests were run for this import.
Import checks passed for Bash/JavaScript syntax, Python compilation (using the
available Python 3.14 interpreter), all 18 notebook code cells, README links and
an exact comparison of the 1,000 CSV rows with the deterministic generator.
Terraform was unavailable locally, so Terraform validation and the full Python
3.12 dependency/runtime path remain unverified.

## Cleanup

From `code`, review the target state and run this **only when ready to delete
the demo resources and data**:

```bash
terraform -chdir=infra/terraform destroy
```

For a pause rather than deletion, obtain `resource_group_name` and `postgres_host`
from Terraform outputs and stop the corresponding PostgreSQL server with
`az postgres flexible-server stop -g "<resource-group>" -n "<server-name>"`.
Storage and other services still incur costs; stopping PostgreSQL is temporary
and does not replace full cleanup. Retain the local Terraform state until
cleanup is complete.

## Troubleshooting and limitations

- **403 or token failure:** verify `az login`, selected tenant/subscription,
  separate Cosmos/Foundry data-plane roles and role propagation. PostgreSQL uses
  an Entra token, not a stored database password.
- **Model deployment fails:** check region/model versions and quota against
  `variables.tf`. Do not assume every subscription offers the defaults.
- **Connection timeout:** confirm your current IP matches the firewall rules.
  Public endpoints and the default Azure-services allowance are demo
  compromises. Avoid `--open-firewall`, which permits every source address.
- **SQL generation rejects temperature:** the in-database path needs a model
  compatible with `azure_ai.generate()`; its chat deployment differs from the
  application chat model.
- **Missing modules/configuration:** run in `code` with `.venv` activated; use
  Terraform outputs rather than copying sample endpoints verbatim.
- The notebook's saved output is historical, not proof of a current deployment.
  Dependencies are not fully pinned. Preview/region-specific database extensions,
  model APIs and hosted services may change. Harden networking, authorization,
  observability and dependency management before reuse.

## Provenance, license and contribution

- Owner: **Hanif Tadjik** — **haniftadjik@microsoft.com**
- Last updated: **2026-12-10**
- Original public source: <https://github.com/Hanifff/ai-features-in-azure-databases>
- Imported commit: `10418fa244481f061e508959938911b7eba3f993`
- All 39 tracked source files are retained beneath `code`, including hidden
  templates, runnable UI, notebook, synthetic data and technical documentation.
  No blogs, presentations, Office/PDF documents, dependencies or caches were imported.
- BSD 2-Clause: retain the original copyright, conditions and disclaimer in
  [`code/LICENSE`](code/LICENSE). The source license is not replaced by the
  community repository's license.
- Local adaptation: enable interactive Terraform apply confirmation, correct
  the authentication hint in `.env.example`, and provide this community guide.
- See the [original technical guide](code/README.md) and the community
  [contribution guidelines](../../../CONTRIBUTING.md).
