import unittest
from unittest.mock import MagicMock, patch

import automation


def connection_context(connection):
    context = MagicMock()
    context.__enter__.return_value = connection
    context.__exit__.return_value = False
    return context


class StartupMigrationLockTests(unittest.TestCase):
    def test_completed_schema_skips_advisory_lock(self):
        connection = MagicMock()
        create_cursor = MagicMock()
        version_cursor = MagicMock()
        version_cursor.fetchone.return_value = {"version": 9}
        connection.execute.side_effect = [create_cursor, version_cursor]
        with patch("automation.conn", return_value=connection_context(connection)), patch(
            "automation._migrate_nagarik_source"
        ) as migrate:
            automation.init()
        migrate.assert_called_once_with(connection)
        self.assertFalse(any(
            "pg_advisory_xact_lock" in call.args[0]
            for call in connection.execute.call_args_list
        ))

    def test_completed_research_backfill_skips_advisory_lock(self):
        connection = MagicMock()
        cursor = MagicMock()
        cursor.fetchone.return_value = {"done": True}
        connection.execute.return_value = cursor
        with patch("automation.conn", return_value=connection_context(connection)):
            automation._backfill_research_fields()
        self.assertEqual(connection.execute.call_count, 1)
        self.assertNotIn("pg_advisory_xact_lock", connection.execute.call_args[0][0])

    def test_completed_research_repair_skips_advisory_lock(self):
        connection = MagicMock()
        cursor = MagicMock()
        cursor.fetchone.return_value = {"done": True}
        connection.execute.return_value = cursor
        with patch("automation.conn", return_value=connection_context(connection)):
            automation._repair_research_signals()
        self.assertEqual(connection.execute.call_count, 1)
        self.assertNotIn("pg_advisory_xact_lock", connection.execute.call_args[0][0])


if __name__ == "__main__":
    unittest.main()
