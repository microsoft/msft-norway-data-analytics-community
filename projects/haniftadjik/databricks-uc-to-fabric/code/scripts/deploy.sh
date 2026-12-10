#!/usr/bin/env bash
#
# deploy.sh — provision the UC->Fabric governance demo on top of your prerequisites.
#
# This script does NOT create networking, identity, or a Fabric capacity — those are
# manual, one-time prerequisites (see docs/PREREQUISITES.md). Given the names you type
# at the prompts, it:
#   1. creates the silver schema + a UC Volume,
#   2. uploads the generic sample CSVs to the Volume,
#   3. deploys and runs the Databricks Asset Bundle (src/adb) — two notebooks that build
#      the flat silver tables and apply Unity Catalog governance
#      (table-level access + row filter + column mask).
#
# After it finishes, mirror the catalog in Fabric, run Policy-Weaver, and build gold with
# the Fabric notebook (src/fabric). Steps are printed at the end and in docs/PREREQUISITES.md.
#
# Requirements: bash and the Databricks CLI (v0.2+) configured with a profile that can
# create schemas/volumes and deploy bundles.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUNDLE_DIR="$REPO_ROOT/src/adb"
SAMPLES_DIR="$REPO_ROOT/samples"

ask() { # ask "Prompt" "default" -> echoes the answer
  local prompt="$1" default="${2:-}" reply
  if [[ -n "$default" ]]; then
    read -r -p "$prompt [$default]: " reply
    echo "${reply:-$default}"
  else
    read -r -p "$prompt: " reply
    echo "$reply"
  fi
}

echo "=== databricks-uc-to-fabric :: demo provisioning ==="
echo "Answer the prompts. Nothing is hard-coded — every name comes from you."
echo

DBX_PROFILE=$(ask "Databricks CLI profile" "DEFAULT")
WORKSPACE_HOST=$(ask "Databricks workspace URL (https://adb-....azuredatabricks.net)")
CATALOG=$(ask "Target Unity Catalog catalog name")
SCHEMA=$(ask "Silver schema to create" "demo_silver")
VOLUME=$(ask "UC Volume name for the sample upload" "landing")

GROUP_STEWARD=$(ask "Steward group (all tables, all regions, unmasked)")
GROUP_ANALYST_A=$(ask "Analyst group A (operations only, region-scoped, masked)")
REGION_A=$(ask "Region visible to analyst group A" "Benelux")
GROUP_ANALYST_B=$(ask "Analyst group B (operations + cost ledger, region-scoped)")
REGION_B=$(ask "Region visible to analyst group B" "DACH")

VOLUME_DIR="/Volumes/$CATALOG/$SCHEMA/$VOLUME"

echo
echo "About to provision:"
echo "  catalog.schema : $CATALOG.$SCHEMA"
echo "  volume         : $VOLUME_DIR"
echo "  steward        : $GROUP_STEWARD (all tables, all regions, unmasked)"
echo "  analyst A      : $GROUP_ANALYST_A -> $REGION_A (operations only)"
echo "  analyst B      : $GROUP_ANALYST_B -> $REGION_B (operations + cost ledger)"
read -r -p "Proceed? [y/N]: " confirm
[[ "$confirm" =~ ^[Yy]$ ]] || { echo "Aborted."; exit 0; }

DBX=(databricks -p "$DBX_PROFILE")

# Bundle variables (reused for deploy + run).
BUNDLE_VARS=(
  --var="workspace_host=$WORKSPACE_HOST"
  --var="catalog=$CATALOG"
  --var="silver_schema=$SCHEMA"
  --var="volume_dir=$VOLUME_DIR"
  --var="group_steward=$GROUP_STEWARD"
  --var="group_analyst_a=$GROUP_ANALYST_A"
  --var="region_a=$REGION_A"
  --var="group_analyst_b=$GROUP_ANALYST_B"
  --var="region_b=$REGION_B"
)

# --- 1. schema + volume ----------------------------------------------------
echo "-> Creating schema and volume..."
"${DBX[@]}" schemas create "$SCHEMA" "$CATALOG" 2>/dev/null || echo "   schema exists, continuing"
"${DBX[@]}" volumes create "$CATALOG" "$SCHEMA" "$VOLUME" MANAGED 2>/dev/null || echo "   volume exists, continuing"

# --- 2. upload sample CSVs -------------------------------------------------
echo "-> Uploading sample data to $VOLUME_DIR..."
for f in operations_2026-06.csv cost_ledger_2026-06.csv; do
  "${DBX[@]}" fs cp "$SAMPLES_DIR/$f" "dbfs:$VOLUME_DIR/$f" --overwrite
done

# --- 3. deploy + run the bundle -------------------------------------------
echo "-> Deploying the Databricks Asset Bundle..."
cd "$BUNDLE_DIR"
"${DBX[@]}" bundle deploy -t dev "${BUNDLE_VARS[@]}"

echo "-> Running the silver + governance job..."
"${DBX[@]}" bundle run uc_to_fabric_demo -t dev "${BUNDLE_VARS[@]}"

cat <<EOF

Done. Silver tables operations_flat + cost_ledger_flat are loaded and governed in
$CATALOG.$SCHEMA (table-level access + row filter + column mask).

Next steps (manual, in Fabric):
  1. New item -> "Mirrored Azure Databricks Catalog", pointed at this workspace + catalog
     "$CATALOG" (uses your VNet data gateway and the mirroring service principal).
  2. Credential vending cannot read a table that HAS a row filter/mask, so:
     keep the policies applied, run Policy-Weaver so it captures them, THEN detach them
     (see the last cell of src/adb/notebooks/02-governance.ipynb) so the mirror stays
     readable while OneLake roles enforce the same access.
  3. Configure Policy-Weaver: copy scripts/policy-weaver-config.example.yaml to
     scripts/policy-weaver-config.yaml, fill in your IDs, then run it.
  4. Build gold in Fabric: import src/fabric/notebooks/01-gold-from-mirror.Notebook,
     attach a Lakehouse, set the mirrored catalog name, and run.

EOF
