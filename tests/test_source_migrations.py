import unittest
from unittest.mock import MagicMock, PropertyMock, patch

import automation


class NagarikSourceMigrationTests(unittest.TestCase):
    def test_migration_moves_retired_nagarik_feed_to_current_site(self):
        connection = MagicMock()
        applied_cursor = MagicMock()
        applied_cursor.fetchone.return_value = {"applied": False}
        new_source_cursor = MagicMock()
        new_source_cursor.fetchone.return_value = {"source_exists": False}
        connection.execute.side_effect = [
            applied_cursor, new_source_cursor, MagicMock(), MagicMock()
        ]

        automation._migrate_nagarik_source(connection)

        update_call = connection.execute.call_args_list[2]
        self.assertIn("UPDATE sources SET url=%s", update_call.args[0])
        self.assertEqual(
            update_call.args[1],
            ("https://nagariknews.com/",
             "https://nagariknews.nagariknetwork.com/feed")
        )
        migration_call = connection.execute.call_args_list[3]
        self.assertIn("VALUES(10)", migration_call.args[0])


    def test_running_scheduler_allows_database_readiness_probe_when_flag_is_stale(self):
        with patch.object(automation, "DATABASE_INITIALIZED", False), patch.object(
            automation.scheduler.__class__,
            "running",
            new_callable=PropertyMock,
            return_value=True
        ), patch("automation.conn", side_effect=RuntimeError("probe")) as connect, patch.object(
            automation.logger, "exception"
        ):
            result = automation.database_status()

        connect.assert_called_once()
        self.assertFalse(result["ok"])


if __name__ == "__main__":
    unittest.main()
