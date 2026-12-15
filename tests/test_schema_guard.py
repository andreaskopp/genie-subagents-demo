import subprocess
import unittest
from unittest.mock import Mock, patch

from databricks.sdk.errors import NotFound

import schema_guard as guard


class SchemaGuardTest(unittest.TestCase):
    def test_existing_schema_requires_owner_and_correct_role(self):
        info = {"schema_id": "123", "owner": "alice", "comment": guard.DEMO}
        self.assertEqual(guard.check("c.demo", info, "alice", guard.DEMO), "123")
        for user, marker in [("bob", guard.DEMO), ("alice", guard.STAGING)]:
            with self.assertRaises(ValueError):
                guard.check("c.demo", info, user, marker)

    def test_staging_collision_stops_setup_before_creating_main(self):
        w = Mock()
        w.current_user.me.return_value.user_name = "alice"
        unrelated = Mock()
        unrelated.as_dict.return_value = {"schema_id": "123", "owner": "alice", "comment": "Existing data"}
        w.schemas.get.side_effect = [NotFound(error_code="SCHEMA_DOES_NOT_EXIST"), unrelated]
        with self.assertRaisesRegex(ValueError, "c.demo_staging"):
            guard.prepare_schemas(w, "c", "demo")
        w.schemas.create.assert_not_called()

    @patch("schema_guard.subprocess.run")
    def test_cli_only_treats_missing_schemas_as_absent(self, run):
        run.side_effect = [
            subprocess.CompletedProcess([], 1, stderr="Error: Schema 'c.demo' does not exist.\n"),
            subprocess.CompletedProcess([], 1, stderr="Error: Permission denied"),
        ]
        with self.assertRaisesRegex(SystemExit, "Permission denied"):
            guard.cli_schemas("c.demo", "alice")
