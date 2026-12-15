#!/usr/bin/env bash
# Removes everything scripts/deploy.sh created: the five Genie agents, the setup job and the demo schema.
#
# Usage: scripts/destroy.sh [--yes] [settings-file]
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/settings.sh

settings=demo.env
for arg in "$@"; do
  case $arg in
    --yes) AUTO_APPROVE=1 ;;
    -*) echo "Unknown option $arg" >&2; exit 1 ;;
    *) settings=$arg ;;
  esac
done
load_settings "$settings"

echo "Workspace: $WORKSPACE_HOST ($WORKSPACE_USER)"
echo "WARNING: This removes the five Ridgeline agents, the setup job and BOTH schemas if present:"
echo "  $SCHEMA_FQN"
echo "  ${SCHEMA_FQN}_staging"
echo "All contents will be deleted, including anything you added."
existing=$(check_schemas)
confirm "Delete the Ridgeline deployment?" || exit 1

step "Removing the Genie agents"
databricks bundle destroy -t agents --auto-approve
step "Removing the setup job"
databricks bundle destroy -t data --auto-approve
step "Dropping the verified demo schemas"
current=$(check_schemas)
if [[ $current != "$existing" ]]; then
  echo "Schemas changed during teardown. No schemas were deleted." >&2
  exit 1
fi
while IFS= read -r entry; do
  [[ -n $entry ]] || continue
  schema=${entry% *}  # each entry is the verified full name followed by its schema ID
  databricks schemas delete "$schema" --force
  echo "dropped $schema"
done <<< "$existing"
folder=${BUNDLE_VAR_genie_folder:-/Workspace/Users/$WORKSPACE_USER/ridgeline_genie_agents}
# Without --recursive this only removes the folder when it is empty.
databricks workspace delete "$folder" >/dev/null 2>&1 && echo "removed empty folder $folder" || true
step "Done"
