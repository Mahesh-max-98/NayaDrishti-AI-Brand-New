import unittest
from unittest.mock import MagicMock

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
            ("https://nagariknews.com/", "Nagarik News",
             "https://nagariknews.nagariknetwork.com/feed")
        )
        migration_call = connection.execute.call_args_list[3]
        self.assertIn("VALUES(10)", migration_call.args[0])


if __name__ == "__main__":
    unittest.main()
