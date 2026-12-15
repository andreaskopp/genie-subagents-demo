#!/usr/bin/env bash
# Deploys the Ridgeline Outdoor demo: setup job, data in Unity Catalog, then the five Genie agents.
#
# Usage: scripts/deploy.sh [--agents-only] [--yes] [settings-file]
#   --agents-only  only redeploy the agents, for example after editing genie/agents/*.yaml and running render
#   --yes          skip confirmation, never the schema checks (same as AUTO_APPROVE=1)
#   settings-file  defaults to demo.env in the repo root
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/settings.sh

agents_only=0
settings=demo.env
for arg in "$@"; do
  case $arg in
    --agents-only) agents_only=1 ;;
    --yes) AUTO_APPROVE=1 ;;
    -*) echo "Unknown option $arg" >&2; exit 1 ;;
    *) settings=$arg ;;
  esac
done
load_settings "$settings"

echo "Workspace: $WORKSPACE_HOST ($WORKSPACE_USER)"
echo "Schema:    $SCHEMA_FQN"
echo "Warehouse: $BUNDLE_VAR_warehouse_id"

if [[ $agents_only == 0 ]]; then
  echo "WARNING: Setup overwrites the 18 demo tables and matching documents in $SCHEMA_FQN."
  echo "It deletes the entire staging schema ${SCHEMA_FQN}_staging, including any other contents."
  existing=$(check_schemas)
  if [[ -n $existing ]]; then
    confirm "Rebuild the existing Ridgeline demo?" || exit 1
  fi
fi

step "Validating the bundle"
databricks bundle validate -t data >/dev/null
databricks bundle validate -t agents >/dev/null
echo "OK"

if [[ $agents_only == 0 ]]; then
  step "Deploying the setup job (target data)"
  databricks bundle deploy -t data
  step "Running the setup job: tables, metadata, documents, validation (about 7 minutes)"
  databricks bundle run ridgeline_setup -t data
fi

step "Deploying the Genie agents (target agents)"
databricks bundle deploy -t agents

step "Done"
databricks bundle summary -t agents
cat <<MSG

Open "Ridgeline Executive Insights" and switch to Agent mode. Document questions work once Genie has indexed the
volume, which takes 7 to 30 minutes after the first deploy. Demo questions: README.md > Demo script.
MSG
