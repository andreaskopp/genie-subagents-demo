"""Entry point for the tasks of the bundle job `ridgeline_setup` (resources/setup.job.yml).

Usage: python jobs/run_step.py <generate|metadata|docs|validate_data|validate_agent_sql>
         --catalog C --schema S --volume V --warehouse-id W
"""

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

STEPS = ["generate", "metadata", "docs", "validate_data", "validate_agent_sql"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=STEPS)
    ap.add_argument("--catalog", required=True)
    ap.add_argument("--schema", required=True)
    ap.add_argument("--volume", required=True)
    ap.add_argument("--warehouse-id", required=True)
    args = ap.parse_args()
    # config.py reads these (the names of demo.env) at import time, so set them before importing any project module.
    os.environ.update(BUNDLE_VAR_catalog=args.catalog, BUNDLE_VAR_schema=args.schema, BUNDLE_VAR_volume=args.volume,
                      BUNDLE_VAR_warehouse_id=args.warehouse_id)
    script = globals().get("__file__") or sys.argv[0]  # some task runners do not set __file__
    sys.path.insert(0, str(Path(script).resolve().parents[1]))

    try:
        if args.step == "generate":
            from datagen import generate

            sys.argv = ["generate", "--drop-staging"]
            generate.main()
        elif args.step == "metadata":
            from metadata import apply_metadata

            apply_metadata.main()
        elif args.step == "docs":
            upload_docs(args.catalog, args.schema, args.volume)
        elif args.step == "validate_data":
            from validation import run_validation

            run_validation.main(write=False)
        elif args.step == "validate_agent_sql":
            from genie import build

            sys.exit(0 if build.validate() else 1)
    except SystemExit as ex:
        # A bare sys.exit(0) can still mark a Python task as failed, so only propagate real failures.
        if ex.code not in (0, None):
            raise RuntimeError(f"step {args.step} failed (exit code {ex.code})") from None


def upload_docs(catalog: str, schema: str, volume: str):
    import config
    import schema_guard
    from docs_volume import build_docs

    schema_guard.require_schema(config.workspace_client(), f"{catalog}.{schema}")
    spark = config.spark_session()
    spark.sql(f"CREATE VOLUME IF NOT EXISTS {catalog}.{schema}.{volume} COMMENT "
              "'Ridgeline Outdoor Co. customer experience knowledge base (policies, playbooks, quality reports) "
              "for the Customer Experience Genie agent.'")
    target = Path(f"/Volumes/{catalog}/{schema}/{volume}")
    with tempfile.TemporaryDirectory() as tmp:
        build_docs.main(Path(tmp))
        for f in sorted(Path(tmp).iterdir()):
            shutil.copyfile(f, target / f.name)
    print(f"uploaded {len(list(target.iterdir()))} files to {target}")


if __name__ == "__main__":
    main()
