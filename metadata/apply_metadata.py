"""Applies table/column comments, primary and foreign keys, and tags from uc_metadata.yaml. Safe to rerun.

Usage: uv run python -m metadata.apply_metadata
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml
from databricks.sdk.service.sql import StatementState

import config
import schema_guard

META = yaml.safe_load(open(Path(__file__).with_name("uc_metadata.yaml")))["tables"]
w = config.workspace_client()
# Some accounts have a governed tag policy on 'domain' with values like these. apply_tags skips it where it fails.
GOVERNED_DOMAIN = {"sales": "sales", "supply_chain": "supply_chain", "customer_experience": "quality",
                   "people": "hr", "shared": "operations"}


def run(sql: str):
    r = w.statement_execution.execute_statement(statement=sql, warehouse_id=config.WAREHOUSE_ID, wait_timeout="50s")
    while r.status.state in (StatementState.PENDING, StatementState.RUNNING):
        r = w.statement_execution.get_statement(r.statement_id)
    if r.status.state != StatementState.SUCCEEDED:
        raise RuntimeError(f"{r.status.error.message}\n{sql}")


def lit(s: str) -> str:
    return "'" + " ".join(s.split()).replace("\\", "\\\\").replace("'", "\\'") + "'"


def table_statements(table: str, m: dict) -> list[str]:
    t = config.fqn(table)
    out = [f"COMMENT ON TABLE {t} IS {lit(m['comment'])}"]
    out += [f"ALTER TABLE {t} ALTER COLUMN {c['name']} COMMENT {lit(c['comment'])}" for c in m["columns"]]
    return out


def apply_tags(table: str, m: dict) -> bool:
    """Tags are optional for Genie. Tag policies differ per account, so fall back to fewer tags instead of failing."""
    t = config.fqn(table)
    own = (f"'ridgeline_domain' = '{m['domain']}', 'ridgeline_demo' = 'genie_subagents', "
           "'company' = 'ridgeline_outdoor', 'ridgeline_data' = 'synthetic'")
    for tags in (f"'domain' = '{GOVERNED_DOMAIN[m['domain']]}', {own}", own):
        try:
            run(f"ALTER TABLE {t} SET TAGS ({tags})")
            return True
        except RuntimeError:
            continue
    return False


def main():
    schema_guard.require_schema(w, f"{config.CATALOG}.{config.SCHEMA}")
    # 1. Comments and tags (parallel per table).
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda kv: [run(s) for s in table_statements(*kv)], META.items()))
        tagged = sum(ex.map(lambda kv: apply_tags(*kv), META.items()))
    print(f"comments applied to {len(META)} tables, tags to {tagged}")
    # 2. Drop FKs, then PKs, so the script can rerun.
    for table, m in META.items():
        for fk in m.get("foreign_keys", []):
            run(f"ALTER TABLE {config.fqn(table)} DROP CONSTRAINT IF EXISTS fk_{table}_{'_'.join(fk['columns'])}")
    for table in META:
        run(f"ALTER TABLE {config.fqn(table)} DROP PRIMARY KEY IF EXISTS CASCADE")
    # 3. Primary keys (columns must be NOT NULL), then foreign keys.
    def add_pk(kv):
        table, m = kv
        for c in m["primary_key"]:
            run(f"ALTER TABLE {config.fqn(table)} ALTER COLUMN {c} SET NOT NULL")
        run(f"ALTER TABLE {config.fqn(table)} ADD CONSTRAINT pk_{table} PRIMARY KEY ({', '.join(m['primary_key'])})")
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(add_pk, META.items()))
    n_fk = 0
    for table, m in META.items():
        for fk in m.get("foreign_keys", []):
            run(f"ALTER TABLE {config.fqn(table)} ADD CONSTRAINT fk_{table}_{'_'.join(fk['columns'])} "
                f"FOREIGN KEY ({', '.join(fk['columns'])}) REFERENCES {config.fqn(fk['references'])} ({', '.join(fk['ref_columns'])})")
            n_fk += 1
    print(f"primary keys on {len(META)} tables, {n_fk} foreign keys")


if __name__ == "__main__":
    main()
