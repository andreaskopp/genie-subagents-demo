# Shared by deploy.sh and destroy.sh: loads the settings file and checks the CLI and the login.

load_settings() {
  local file=$1
  if [[ ! -f $file ]]; then
    echo "Settings file '$file' not found. Copy demo.env.example to demo.env and fill it in." >&2
    exit 1
  fi
  set -a
  # shellcheck disable=SC1090
  source "$file"
  set +a
  local name
  for name in DATABRICKS_CONFIG_PROFILE BUNDLE_VAR_catalog BUNDLE_VAR_warehouse_id; do
    if [[ -z ${!name:-} ]]; then
      echo "$name is empty in $file." >&2
      exit 1
    fi
  done
  export BUNDLE_VAR_schema=${BUNDLE_VAR_schema:-ridgeline_outdoor}
  SCHEMA_FQN="$BUNDLE_VAR_catalog.$BUNDLE_VAR_schema"

  # Genie agents as bundle resources need a recent CLI.
  local version
  version=$(databricks -v | sed -E 's/.*v([0-9]+\.[0-9]+\.[0-9]+).*/\1/')
  if ! awk -F. -v v="$version" 'BEGIN { split(v, p, "."); exit !(p[1] > 1 || (p[1] == 1 && p[2] >= 21)) }'; then
    echo "Databricks CLI $version is too old, 1.21.0 or later is required." >&2
    exit 1
  fi

  # auth describe exits 0 even for an unknown profile, so check that it printed a host and a user.
  local auth
  auth=$(databricks auth describe 2>&1 || true)
  WORKSPACE_HOST=$(sed -n 's/^Host: //p' <<<"$auth" | head -1)
  WORKSPACE_USER=$(sed -n 's/^User: //p' <<<"$auth" | head -1)
  if [[ -z $WORKSPACE_HOST || -z $WORKSPACE_USER ]]; then
    echo "Cannot log in with profile '$DATABRICKS_CONFIG_PROFILE'. Profiles in ~/.databrickscfg:" >&2
    grep -o '^\[[^]]*\]' ~/.databrickscfg 2>/dev/null | tr -d '[]' | grep -v __settings__ | sed 's/^/  /' >&2 || true
    echo "Create or refresh it with: databricks auth login --host <workspace-url> --profile <name>" >&2
    exit 1
  fi
  if ! databricks warehouses get "$BUNDLE_VAR_warehouse_id" >/dev/null 2>&1; then
    echo "SQL warehouse '$BUNDLE_VAR_warehouse_id' not found in $WORKSPACE_HOST. Available warehouses:" >&2
    databricks warehouses list >&2 || true
    exit 1
  fi
}

check_schemas() {
  local python=python3
  if [[ -x .venv/bin/python ]]; then python=.venv/bin/python; fi
  "$python" schema_guard.py "$SCHEMA_FQN" "$WORKSPACE_USER"
}

confirm() {
  [[ ${AUTO_APPROVE:-0} == 1 ]] && return 0
  local answer=""
  printf '%s [y/N] ' "$1" >&2
  read -r answer || true
  [[ $answer == [yY] || $answer == [yY][eE][sS] ]] && return 0
  echo "Stopped, nothing was changed. Use --yes to skip this question." >&2
  return 1
}

step() {
  printf '\n==> %s\n' "$1"
}
