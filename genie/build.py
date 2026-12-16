"""Builds the Ridgeline Genie agents from genie/agents/*.yaml.

Usage:
  uv run python -m genie.build validate   # check SQL references; use Genie for actual benchmark scoring
  uv run python -m genie.build render     # write the bundle resources to resources/agents.genie_spaces.yml
SQL and paths in agents/*.yaml use {catalog}, {schema} and {volume} placeholders. validate fills them from config.py,
render with the bundle variables ${var.catalog}, ${var.schema} and ${var.volume}.
"""

import hashlib
import json
import sys
from pathlib import Path

import yaml
from databricks.sdk.service.sql import StatementState

import config

HERE = Path(__file__).parent
BUNDLE_RESOURCES = HERE.parent / "resources" / "agents.genie_spaces.yml"
LEAVES = ["sales", "supply_chain", "customer_experience", "people"]


def load(key):
    return yaml.safe_load((HERE / "agents" / f"{key}.yaml").read_text(encoding="utf-8"))


def hid(*parts):
    return hashlib.md5("|".join(parts).encode()).hexdigest()


def lines(text):
    out = text.strip("\n").split("\n")
    return [ln + "\n" for ln in out[:-1]] + [out[-1]]


def benchmark_sql(item):
    sql = item.get("sql", "").strip()
    if not sql and not item.get("evaluation_note", "").strip():
        raise ValueError(f"Benchmark needs SQL or an evaluation note: {item['question']}")
    return sql


def benchmark(key, item):
    question = item["question"]
    sql = benchmark_sql(item)
    note = item.get("evaluation_note", "").strip()
    # Genie requires an answer object even for a document-only question.
    result = {"id": hid(key, "bm", question), "question": [question],
              "answer": [{"format": "SQL", "content": lines(sql) if sql else []}]}
    if note:
        result["evaluation_note"] = lines(note)
    return result


def fill(obj, catalog=None, schema=None, volume=None):
    """Replaces the {catalog}/{schema}/{volume} placeholders in any string, list or dict."""
    s = json.dumps(obj)
    for token, value in (("{catalog}", catalog or config.CATALOG), ("{schema}", schema or config.SCHEMA),
                         ("{volume}", volume or config.VOLUME)):
        s = s.replace(token, value)
    return json.loads(s)


# ------------------------------------------------------------------------------------------------
def build(a: dict) -> dict:
    k = a["key"]
    tables = []
    for t in a.get("tables", []):
        cc = []
        for col, cfg in (t.get("columns") or {}).items():
            e = {"column_name": col}
            if cfg.get("exclude"):
                e["exclude"] = True
            if cfg.get("match"):
                e["enable_format_assistance"] = True
                e["enable_entity_matching"] = True
            if cfg.get("synonyms"):
                e["synonyms"] = cfg["synonyms"]
            cc.append(e)
        entry = {"identifier": f"{{catalog}}.{{schema}}.{t['name']}"}
        if cc:
            entry["column_configs"] = sorted(cc, key=lambda c: c["column_name"])
        tables.append(entry)
    ds = {}
    if tables:
        ds["tables"] = sorted(tables, key=lambda t: t["identifier"])
    if a.get("volume"):
        ds["volumes"] = [{"path": a["volume"]["path"], "description": [" ".join(a["volume"]["description"].split())]}]
    payload = {"version": 2, "data_sources": ds}
    if a.get("sample_questions"):
        # The API wants items sorted by id; an index prefix in the id keeps the order of the YAML file.
        payload["config"] = {"sample_questions": [{"id": f"{i:02x}{hid(k, 'sq', q)[2:]}", "question": [q]}
                                                  for i, q in enumerate(a["sample_questions"])]}
    ins = {}
    if a.get("instructions"):
        ins["text_instructions"] = [{"id": hid(k, "ti"), "content": lines(a["instructions"])}]
    if a.get("examples"):
        ins["example_question_sqls"] = sorted(
            [{"id": hid(k, "ex", e["question"]), "question": [e["question"]], "sql": lines(e["sql"])} for e in a["examples"]],
            key=lambda x: x["id"])
    snippets = {}
    if a.get("measures"):
        snippets["measures"] = sorted([{"id": hid(k, "m", m["alias"]), "alias": m["alias"], "display_name": m["name"],
                                        "sql": [m["sql"]], "synonyms": m.get("synonyms", [])} for m in a["measures"]],
                                      key=lambda x: x["id"])
    if a.get("filters"):
        snippets["filters"] = sorted([{"id": hid(k, "f", f["name"]), "display_name": f["name"], "sql": [f["sql"]],
                                       "synonyms": f.get("synonyms", [])} for f in a["filters"]], key=lambda x: x["id"])
    if a.get("expressions"):
        snippets["expressions"] = sorted([{"id": hid(k, "x", x["alias"]), "alias": x["alias"], "display_name": x["name"],
                                           "sql": [x["sql"]]} for x in a["expressions"]], key=lambda x: x["id"])
    if snippets:
        ins["sql_snippets"] = snippets
    if ins:
        payload["instructions"] = ins
    if a.get("benchmarks"):
        questions = [benchmark(k, b) for b in a["benchmarks"]]
        payload["benchmarks"] = {"questions": sorted(questions, key=lambda x: x["id"])}
    return payload


# ------------------------------------------------------------------------------------------------
def run_sql(w, sql):
    r = w.statement_execution.execute_statement(statement=sql, warehouse_id=config.WAREHOUSE_ID, wait_timeout="50s")
    while r.status.state in (StatementState.PENDING, StatementState.RUNNING):
        r = w.statement_execution.get_statement(r.statement_id)
    if r.status.state != StatementState.SUCCEEDED:
        raise RuntimeError(r.status.error.message)
    return r.result.data_array or []


def validate():
    w = config.workspace_client()
    ok = True
    for key in [*LEAVES, "parent"]:
        a = load(key)
        print(f"[{key}]")
        checks = [(f"example: {e['question']}", f"SELECT * FROM ({fill(e['sql'])}) LIMIT 3") for e in a.get("examples", [])]
        for b in a.get("benchmarks", []):
            sql = benchmark_sql(b)
            if sql:
                checks.append((f"benchmark: {b['question']}", fill(sql)))
            else:
                print(f"  SKIP SQL (evaluation note only): {b['question']}")
        for m in a.get("measures", []):
            t = next(tb["name"] for tb in a["tables"] if tb["name"] + "." in m["sql"])
            checks.append((f"measure: {m['alias']}", f"SELECT {m['sql']} FROM {config.fqn(t)} AS {t}"))
        for f in a.get("filters", []):
            t = next(tb["name"] for tb in a["tables"] if tb["name"] + "." in f["sql"])
            checks.append((f"filter: {f['name']}", f"SELECT COUNT(*) FROM {config.fqn(t)} AS {t} WHERE {f['sql']}"))
        for x in a.get("expressions", []):
            t = next(tb["name"] for tb in a["tables"] if tb["name"] + "." in x["sql"])
            checks.append((f"expression: {x['alias']}", f"SELECT {x['sql']} FROM {config.fqn(t)} AS {t} LIMIT 1"))
        for name, sql in checks:
            try:
                rows = run_sql(w, sql)
                print(f"  PASS {name} -> {rows[:1]}")
                if not rows:
                    ok = False
                    print("       (no rows)")
            except Exception as ex:  # noqa: BLE001
                ok = False
                print(f"  FAIL {name}: {str(ex)[:300]}")
    return ok


def bundle_resource(a: dict, payload: dict) -> dict:
    return {"title": a["title"], "description": " ".join(a["description"].split()),
            "warehouse_id": "${var.warehouse_id}", "parent_path": "${var.genie_folder}", "serialized_space": payload}


def render():
    """Writes the five agents as bundle genie_spaces resources. The parent references its subagents by resource,
    so the bundle creates the four domain agents first and fills in their new IDs."""
    bundle_vars = {"catalog": "${var.catalog}", "schema": "${var.schema}", "volume": "${var.volume}"}
    spaces = {}
    for key in LEAVES:
        a = load(key)
        spaces[key] = bundle_resource(a, fill(build(a), **bundle_vars))
    a = load("parent")
    payload = fill(build(a), **bundle_vars)
    payload["data_sources"]["sub_agents"] = [
        {"id": f"${{resources.genie_spaces.{s['key']}.id}}", "description": [" ".join(s["guidance"].split())]}
        for s in a["subagents"]]
    spaces["parent"] = bundle_resource(a, payload)
    header = "# Generated by `uv run python -m genie.build render` from genie/agents/*.yaml. Do not edit by hand.\n"
    body = yaml.safe_dump({"targets": {"agents": {"resources": {"genie_spaces": spaces}}}},
                          sort_keys=False, allow_unicode=True, width=120)
    BUNDLE_RESOURCES.parent.mkdir(exist_ok=True)
    BUNDLE_RESOURCES.write_text(header + body)
    print(f"  wrote {len(spaces)} agents to {BUNDLE_RESOURCES}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "validate"
    if cmd == "validate":
        sys.exit(0 if validate() else 1)
    {"render": render}[cmd]()
