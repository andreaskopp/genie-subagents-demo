"""Warehouse access and watchlist evaluation for the local Unity Ontology notebook."""

import time

import pandas as pd
from databricks.sdk.service.sql import StatementState


def run_sql(workspace, warehouse_id, statement):
    """Fetch the entire result, including empty results with a schema."""
    api = workspace.statement_execution
    response = api.execute_statement(warehouse_id=warehouse_id, statement=statement, wait_timeout="50s")
    while response.status.state in (StatementState.PENDING, StatementState.RUNNING):
        time.sleep(1)
        response = api.get_statement(response.statement_id)
    if response.status.state != StatementState.SUCCEEDED:
        error = response.status.error
        raise RuntimeError(error.message if error else str(response.status.state))
    if response.manifest.truncated:
        raise RuntimeError("Warehouse result was truncated. Return only the rows needed for the question.")
    columns = [c.name for c in response.manifest.schema.columns]
    chunk = response.result
    rows = list(chunk.data_array or []) if chunk else []
    while chunk and chunk.next_chunk_index is not None:
        chunk = api.get_statement_result_chunk_n(response.statement_id, chunk.next_chunk_index)
        rows.extend(chunk.data_array or [])
    return pd.DataFrame(rows, columns=columns)


def check_query(query, allowed_tables):
    """Catch accidental writes and references outside the selected demo before running generated SQL."""
    import sqlglot
    from sqlglot import exp
    from sqlglot.errors import SqlglotError

    try:
        statements = [s for s in sqlglot.parse(query, read="databricks") if s is not None]
    except SqlglotError as exc:
        raise ValueError(f"Invalid SQL: {exc}") from exc
    if len(statements) != 1 or not isinstance(statements[0], (exp.Select, exp.Union)):
        raise ValueError("Return a single SELECT query, optionally with CTEs.")
    tree = statements[0]
    if tree.find(exp.DDL, exp.DML, exp.Into, exp.Command):
        raise ValueError("Only read-only queries are allowed.")
    ctes = {cte.alias.casefold() for cte in tree.find_all(exp.CTE)}
    allowed = {name.casefold() for name in allowed_tables}
    for table in tree.find_all(exp.Table):
        if not table.db and not table.catalog and table.name.casefold() in ctes:
            continue
        name = ".".join([table.catalog, table.db, table.name])
        if name.casefold() not in allowed:
            raise ValueError(f"Use fully qualified names from the supplied demo context. Check {table.sql()}.")


def score_watchlist(result):
    """Compare the set of stores returned by SQL with the demo's five reference stores."""
    expected = {"Indianapolis", "Orlando", "Sacramento", "Houston Galleria", "Las Vegas"}
    names = [col for col in result.columns if col.lower() in {"store_name", "store"}]
    if len(names) != 1 or result[names[0]].isna().any():
        raise ValueError("Expected one non-null store_name column in the SQL result.")
    selected = set(result[names[0]])
    return {
        "Correct": len(selected & expected),
        "False positives": len(selected - expected),
        "Missed": len(expected - selected),
        "Exact match": selected == expected,
    }
