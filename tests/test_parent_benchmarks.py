import re
import unittest
from collections import Counter
from unittest.mock import patch

import yaml

from docs_volume.content import DOCS
from genie import build


class ParentBenchmarkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = build.load("parent")
        cls.suite = cls.parent["benchmarks"]

    def test_coverage_and_distinct_questions(self):
        leaves = {key: build.load(key) for key in build.LEAVES}
        used = set(self.parent["sample_questions"])
        for agent in leaves.values():
            used.update(agent["sample_questions"])
            for section in ("examples", "benchmarks"):
                used.update(b["question"] for b in agent[section])
        def normalize(text):
            return re.sub(r"\W+", "", text.casefold())

        questions = {normalize(b["question"]) for b in self.suite}
        self.assertEqual(len(questions), 15)
        self.assertTrue(questions.isdisjoint(map(normalize, used)))
        self.assertEqual(Counter(len(set(b["domains"])) for b in self.suite), {1: 5, 2: 5, 3: 4, 4: 1})
        self.assertEqual(sum("documents" in b for b in self.suite), 3)

        # Each claimed domain must contribute a fact that no other agent can supply, or the CX volume.
        owners = {}
        for key, agent in leaves.items():
            for table in agent["tables"]:
                owners.setdefault(table["name"], set()).add(key)
        files = {doc[0] for doc in DOCS} | {"Customer_Care_FAQ.md"}
        for b in self.suite:
            with self.subTest(question=b["question"]):
                required = set()
                for table in re.findall(r"\{catalog\}\.\{schema\}\.(\w+)", b.get("sql", "")):
                    if len(owners[table]) == 1:
                        required.update(owners[table])
                if b.get("documents"):
                    self.assertTrue(set(b["documents"]) <= files)
                    required.add("customer_experience")
                self.assertEqual(required, set(b["domains"]))

    def test_rendered_parent_has_grading_references_but_no_attached_tables(self):
        bundle = yaml.safe_load(build.BUNDLE_RESOURCES.read_text())
        spaces = bundle["targets"]["agents"]["resources"]["genie_spaces"]
        parent = spaces["parent"]["serialized_space"]
        self.assertEqual(set(parent["data_sources"]), {"sub_agents"})
        questions = parent["benchmarks"]["questions"]
        self.assertEqual(len(questions), 15)
        self.assertEqual([q["id"] for q in questions], sorted({q["id"] for q in questions}))
        expected = build.fill(build.build(self.parent), "${var.catalog}", "${var.schema}", "${var.volume}")
        self.assertEqual(questions, expected["benchmarks"]["questions"])
        for q in questions:
            self.assertEqual(set(q), {"id", "question", "answer", "evaluation_note"})
            self.assertTrue("".join(q["evaluation_note"]).strip())
            self.assertEqual(q["answer"][0]["format"], "SQL")
        no_sql = [q for q in questions if q["answer"][0]["content"] == []]
        self.assertEqual(len(no_sql), 1)
        self.assertIn("e-bike", no_sql[0]["question"][0])

    def test_validation_executes_only_sql_backed_benchmarks(self):
        with (
            patch.object(build.config, "workspace_client"),
            patch.object(build, "LEAVES", []),
            patch.object(build, "run_sql", return_value=[["ok"]]) as run,
            patch("builtins.print"),
        ):
            self.assertTrue(build.validate())
        self.assertEqual(run.call_count, 14)
        self.assertTrue(all(call.args[1].startswith(("SELECT", "WITH")) for call in run.call_args_list))

    def test_missing_grading_criteria_rejected(self):
        with self.assertRaisesRegex(ValueError, "SQL or an evaluation note"):
            build.benchmark("parent", {"question": "Ungradable?", "sql": " ", "evaluation_note": ""})
