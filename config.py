"""Shared settings. Local runs read demo.env, the settings file of scripts/deploy.sh. The setup job has no demo.env:
jobs/run_step.py sets the same variables from its task arguments."""

import os
from datetime import date
from pathlib import Path


def on_databricks() -> bool:
    """True inside a Databricks job or notebook, where auth and Spark come from the runtime instead of a profile."""
    return "DATABRICKS_RUNTIME_VERSION" in os.environ


def _settings() -> dict:
    f = Path(__file__).with_name("demo.env")
    lines = f.read_text().splitlines() if f.exists() and not on_databricks() else []
    pairs = (ln.split("=", 1) for ln in lines if "=" in ln and not ln.lstrip().startswith("#"))
    # demo.env wins over the shell, as in scripts/deploy.sh.
    return dict(os.environ) | {k.strip(): v.strip() for k, v in pairs}


SETTINGS = _settings()
PROFILE = SETTINGS.get("DATABRICKS_CONFIG_PROFILE")
CATALOG = SETTINGS.get("BUNDLE_VAR_catalog", "")
SCHEMA = SETTINGS.get("BUNDLE_VAR_schema") or "ridgeline_outdoor"
STAGING_SCHEMA = f"{SCHEMA}_staging"
VOLUME = SETTINGS.get("BUNDLE_VAR_volume") or "cx_knowledge_docs"
WAREHOUSE_ID = SETTINGS.get("BUNDLE_VAR_warehouse_id", "")

START_DATE = date(2025, 1, 1)
END_DATE = date(2026, 12, 10)
# Inventory snapshots are taken every Sunday.
FIRST_SNAPSHOT = date(2025, 1, 5)

SEED = 20261211


def fqn(table: str, schema: str | None = None) -> str:
    return f"{CATALOG}.{schema or SCHEMA}.{table}"


def workspace_client():
    from databricks.sdk import WorkspaceClient

    return WorkspaceClient() if on_databricks() else WorkspaceClient(profile=PROFILE)


def spark_session():
    if on_databricks():
        from pyspark.sql import SparkSession

        return SparkSession.builder.getOrCreate()
    from databricks.connect import DatabricksSession

    return DatabricksSession.builder.profile(PROFILE).serverless(True).getOrCreate()
