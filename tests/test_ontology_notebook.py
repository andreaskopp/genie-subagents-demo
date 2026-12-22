"""Offline checks for the optional Unity Ontology comparison."""

import importlib.util
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pandas as pd
from databricks.sdk.service.sql import StatementState

from ontology.notebook_utils import check_query, run_sql, score_watchlist


class NotebookTests(unittest.TestCase):
    def test_clean_notebook(self):
        notebook = Path(__file__).parents[1] / "ontology" / "ontology_agent_demo.ipynb"
        for cell in json.loads(notebook.read_text())["cells"]:
            if cell["cell_type"] == "code":
                compile("".join(cell["source"]), str(notebook), "exec")
                self.assertEqual(cell["outputs"], [])

    def test_watchlist_counts_unique_sql_rows(self):
        stores = ["Indianapolis", "Orlando", "Sacramento", "Houston Galleria", "Las Vegas"]
        self.assertTrue(score_watchlist(pd.DataFrame({"store_name": stores}))["Exact match"])
        rows = pd.DataFrame({"store_name": stores[:4] + ["Orlando", "Boise"]})
        self.assertEqual(score_watchlist(rows), {
            "Correct": 4, "False positives": 1, "Missed": 1, "Exact match": False,
        })
        self.assertEqual(score_watchlist(rows.head(0))["Missed"], 5)
        with self.assertRaises(ValueError):
            score_watchlist(pd.DataFrame({"region": ["Midwest"]}))

    def test_fetches_all_chunks(self):
        workspace = Mock()
        api = workspace.statement_execution
        api.execute_statement.return_value = SimpleNamespace(
            statement_id="demo",
            status=SimpleNamespace(state=StatementState.SUCCEEDED),
            manifest=SimpleNamespace(truncated=False, schema=SimpleNamespace(columns=[SimpleNamespace(name="store_name")])),
            result=SimpleNamespace(data_array=[["Orlando"]], next_chunk_index=1),
        )
        api.get_statement_result_chunk_n.return_value = SimpleNamespace(
            data_array=[["Boise"]], next_chunk_index=None
        )
        result = run_sql(workspace, "warehouse", "SELECT store_name FROM demo.sales.stores")
        self.assertEqual(result.store_name.tolist(), ["Orlando", "Boise"])
        api.execute_statement.return_value.manifest.truncated = True
        with self.assertRaisesRegex(RuntimeError, "truncated"):
            run_sql(workspace, "warehouse", "SELECT store_name FROM demo.sales.stores")

    @unittest.skipUnless(importlib.util.find_spec("sqlglot"), "install the notebook group")
    def test_generated_query_scope(self):
        tables = {"demo.sales.stores"}
        check_query("WITH s AS (SELECT * FROM `demo`.`sales`.stores) SELECT * FROM s", tables)
        for sql in ("", "SELECT 1; SELECT 2", "DELETE FROM demo.sales.stores",
                    "SELECT * FROM demo.other.stores", "SELECT * FROM demo.sales.mv_store_scorecard"):
            with self.subTest(query=sql), self.assertRaises(ValueError):
                check_query(sql, tables)
