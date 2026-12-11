# Azure SQL row-level security with Microsoft Entra groups

Demonstrate database-enforced read/write authorization for project documents.
Rows reference a project, projects reference Entra read/write groups, and a
synced membership table determines access. REST and GraphQL APIs pass the
caller's Azure SQL token through rather than asserting their own user identity.

**Demonstration code, not a production-ready authorization service.** Run only
against disposable resources and synthetic data. Provisioning changes Azure and
Entra resources; demo commands reset data, toggle policies and modify membership.

## Architecture and components

```text
User's SQL-audience Entra token
  -> optional API Management -> REST / GraphQL Azure Functions -> Azure SQL
                                                                |
                   ProjectAccess -> FILTER / BLOCK predicates <-+
                                        |
                              Security.GroupMembership
                                        ^
                       sync-membership.sh <- Microsoft Graph
```

- [`code/setup.sh`](code/setup.sh): interactive subscription, region and user
  configuration; writes ignored `infra/.env`.
- [`code/infra/`](code/infra/): deployment, shared configuration, teardown,
  membership synchronization and runnable database demonstrations.
- [`code/infra/sql/`](code/infra/sql/): schema, RLS policy, stored procedures,
  synthetic seed generator, verification, enforcement and benchmark scripts.
  Default scale is 2,000 extra projects and 100,000 extra document lines plus
  two worked-example projects/lines. No external dataset is needed.
- [`code/infra/sqlrunner/`](code/infra/sqlrunner/): .NET SQL script runner;
  no `sqlcmd` dependency.
- [`code/rest-api/`](code/rest-api/) and
  [`code/graphql-server/`](code/graphql-server/): .NET 8 Azure Functions APIs.
- [`code/api-test-ui/index.html`](code/api-test-ui/index.html): runnable API test
  UI, not a presentation. Enter your own gateway and short-lived SQL token.
- [`code/infra/apim-policy.xml`](code/infra/apim-policy.xml): gateway policy.

## Prerequisites, permissions and costs

- Bash on Linux or WSL on Windows, Azure CLI, **.NET 8 SDK** (not just a runtime),
  `zip`, `curl` and GNU utilities including `sed`, `md5sum`, `mktemp` and `uuidgen`.
  Use the Linux tools within WSL for the provided deployment scripts.
- Azure permissions to create the resource group, SQL server/database and,
  optionally, Function Apps, storage, App Service plan, Application Insights
  and API Management. The deploying account becomes SQL Entra administrator.
- Directory rights to read users and create/manage security groups and their
  memberships. Setup probes these rights by creating and deleting a probe group.
  Real end-to-end testing also requires two ordinary, non-admin Entra users.
  Directory policy/Graph permissions can restrict membership queries; delegated
  login does not guarantee access in every tenant.
- Without group-creation permission, the scripts attempt a synthetic-ID demo;
  this does not prove real Entra membership synchronization. Leave demo user
  UPNs blank for a database-only trial rather than treating it as end-to-end.
- SQL defaults to Basic; the optional plan is B1 and APIM is Developer tier.
  SQL, hosting, storage, telemetry and APIM are billable. APIM is the largest
  optional cost and may take 30–45 minutes to provision. Start with `--sql-only`.

## Setup and deployment

Start at **this project directory**. Setup belongs at the `code` root;
deployment and demos belong under `code/infra`, **not** alongside setup.
Review scripts first: deployment starts creating resources without an additional
confirmation prompt. Choose unique component/environment names so existing
groups or resources are not reused accidentally.

```bash
cd code
az login
az account set --subscription "<your-subscription-id>"
bash setup.sh
cd infra
bash deploy.sh --sql-only
bash demo.sh
```

`setup.sh` persists the selected configuration in `infra/.env`. `deploy.sh`
sources `config.sh`, builds `sqlrunner`, creates the database/groups, applies
schema and seed data, and runs its verification and enforcement SQL scripts.
It also permits your current IP and Azure services through the SQL firewall.

Read filtering is **off by default**: ordinary SELECT permissions allow all rows,
while BLOCK predicates enforce project writes. From the same `code/infra` directory:

```bash
bash demo.sh readwrite
bash demo.sh compare
bash demo.sh access
```

The walkthrough uses database test identities to demonstrate behavior. The
deployer connects as `dbo` and bypasses RLS; use a real non-admin user token to
test filtering through the APIs.

### Optional API deployment and usage

Still in `code/infra`:

```bash
bash deploy.sh --skip-apim   # add Function Apps, without APIM
# OR:
bash deploy.sh               # full deployment, including APIM
```

For the full gateway deployment:

```bash
source ./config.sh
GATEWAY="https://${APIM_NAME}.azure-api.net"
TOKEN=$(az account get-access-token \
  --resource https://database.windows.net --query accessToken -o tsv)
curl -s "$GATEWAY/rest/my-access" -H "Authorization: Bearer $TOKEN"
curl -s "$GATEWAY/graphql" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"query":"{ myAccess { databaseUser groupMembershipCount visibleDocumentCount } }"}'
unset TOKEN
```

Tokens must belong to the intended SQL user; your admin token demonstrates token
flow but not restricted access. The UI can be opened locally in a browser;
configure the REST gateway URL and approved CORS origin if the browser blocks it.
Do not persist/share tokens or screenshots containing them; clear the UI's saved
state after use. `/rest/health` is intentionally unauthenticated.

To refresh real memberships deliberately, run `bash sync-membership.sh --all`
from `code/infra`. This writes SQL membership state and can revoke access.
The sample is an on-demand script, not a deployed periodic synchronization job.

## Local validation and live tests

From `code` (use `cd ..` first if still in `infra`):

```bash
bash -n setup.sh
for script in infra/*.sh; do bash -n "$script" || exit 1; done
dotnet build infra/sqlrunner/sqlrunner.csproj -c Release
dotnet build rest-api/RestApiServer.csproj -c Release
dotnet build graphql-server/GraphqlServer.csproj -c Release
```

Builds restore NuGet dependencies but do not deploy resources. The SQL files
`05_verify.sql`, `06_test.sql` and `07_benchmark.sql` require a deployed database;
deployment runs the first two automatically. Do not execute SQL demo/benchmark
scripts against production. The import was checked locally; no deployment,
directory writes, live SQL tests or destruction were performed.
All six Bash scripts, the UI's inline JavaScript and README links passed local
syntax/link checks. All three projects build in Release without warnings, and
`dotnet list package --vulnerable --include-transitive` reports no vulnerable packages.

## Cleanup

When finished, from `code/infra`, inspect the displayed resources and confirm
their deletion:

```bash
bash destroy.sh --wait
```

This removes the **entire configured resource group and the named demo Entra
groups**, not only the database. Groups are directory objects and are not removed
by resource-group deletion alone. Do not use shared names or run teardown against
an existing environment. Verify both resource and directory cleanup in Azure;
the script can warn rather than fail on group-deletion errors.

## Troubleshooting and limitations

- **Setup/deploy not found:** run `bash setup.sh` from `code`, then `cd infra`
  and `bash deploy.sh --sql-only`. Do not run `./deploy.sh` from `code`.
- **Missing SDK:** install the .NET 8 SDK; a runtime-only installation cannot
  build the runner or Function Apps.
- **Region unavailable/name collision:** rerun setup with a supported region
  and isolated component/environment names.
- **SQL connection fails:** check login, tenant, IP firewall rules, Entra admin
  and token audience. `demo.sh` can add your current IP and re-enable SQL public
  access; this is a demonstration convenience, not a hardened network design.
- **Everything visible:** admin/`dbo` bypass is intentional, and read filtering
  is initially disabled. Use `readwrite` and a non-admin identity appropriately.
- **Membership changes seem stale:** authorization reflects the synced table,
  not a live Graph lookup per query. Run/monitor synchronization; Graph failures
  can leave prior memberships intact, and the script is not a fail-closed
  production revocation pipeline.
- No production scheduler, private network topology or operational hardening is
  supplied. Group fallback, public endpoints, gateway/CORS configuration, token
  handling and dependency versions need review for any non-demo reuse.

## Provenance, license and contribution

- Owner: **Hanif Tadjik** — **haniftadjik@microsoft.com**
- Last updated: **2026-12-11**
- Original public source: <https://github.com/Hanifff/azure-sql-rls-entra-groups>
- Imported commit: `c47ebc0f52b59b0895de1c1688eed9c30f020e14`
- All 45 tracked source files are retained beneath `code`, including source
  license, synthetic SQL data generation, hidden configuration and runnable HTML.
  No blogs, presentations, Office/PDF documents, dependencies or caches were imported.
- BSD 2-Clause: preserve [`code/LICENSE`](code/LICENSE), including Hanif Tadjik's
  copyright, conditions and disclaimer. The source license remains applicable.
- Local adaptation: correct the original deployment confirmation description
  and add this guide with explicit working directories and operational warnings.
- See the [original technical guide](code/README.md) and community
  [contribution guidelines](../../../CONTRIBUTING.md).
