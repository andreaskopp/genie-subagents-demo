"""Verify the two dedicated demo schemas before writing or deleting anything."""

import json
import subprocess
import sys

DEMO = "Ridgeline Outdoor Co. synthetic demo data for Genie Agents subagents (sales, supply chain, customer experience, people)."
STAGING = "Staging tables for the Ridgeline data generator. Not for analysis."


def check(name, info, user, marker):
    if not user or info.get("owner") != user or info.get("comment") != marker or not info.get("schema_id"):
        raise ValueError(f"Refusing to modify {name}: not a Ridgeline schema owned by {user}. "
                         "Choose a BUNDLE_VAR_schema where both it and its _staging name are unused.")
    return info["schema_id"]


def prepare_schemas(w, catalog, schema):
    """Check both names before creating either. A concurrent create must fail, not silently reuse a schema."""
    from databricks.sdk.errors import NotFound

    user = w.current_user.me().user_name
    missing = {}
    ids = {}
    for name, marker in ((schema, DEMO), (f"{schema}_staging", STAGING)):
        full_name = f"{catalog}.{name}"
        try:
            info = w.schemas.get(full_name)
        except NotFound as e:
            if e.error_code != "SCHEMA_DOES_NOT_EXIST":
                raise
            missing[name] = marker
        else:
            ids[name] = check(full_name, info.as_dict(), user, marker)
    for name, marker in missing.items():
        info = w.schemas.create(name=name, catalog_name=catalog, comment=marker)
        ids[name] = check(f"{catalog}.{name}", info.as_dict(), user, marker)
    return ids[f"{schema}_staging"]


def require_schema(w, name, marker=DEMO):
    return check(name, w.schemas.get(name).as_dict(), w.current_user.me().user_name, marker)


def cli_schemas(main, user):
    """Keep the local fast track independent of the Python SDK. Only an explicit not-found means absent."""
    for name, marker in ((main, DEMO), (f"{main}_staging", STAGING)):
        result = subprocess.run(["databricks", "schemas", "get", name, "-o", "json"], capture_output=True, text=True)
        if result.returncode:
            if result.stderr.strip() == f"Error: Schema '{name}' does not exist.":
                continue
            sys.exit(result.stderr.strip() or f"Cannot verify {name}.")
        schema_id = check(name, json.loads(result.stdout), user, marker)
        print(name, schema_id)


if __name__ == "__main__":
    try:
        cli_schemas(*sys.argv[1:])
    except ValueError as e:
        sys.exit(str(e))
