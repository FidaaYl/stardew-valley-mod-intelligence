# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from stardew_mod_intel.storage.database import DatabaseManager
from stardew_mod_intel.core.errors import StorageError

class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.test_db_path = Path(r"D:\stardew-valley-mod-intelligence\.storage\test_temp.db")
        self.db = DatabaseManager(self.test_db_path)

    def tearDown(self):
        if self.test_db_path.exists():
            self.test_db_path.unlink(missing_ok=True)

    def test_wal_mode_enabled(self):
        conn = self.db.get_connection()
        cur = conn.cursor()
        cur.execute("PRAGMA journal_mode;")
        mode = cur.fetchone()[0]
        conn.close()
        self.assertEqual(mode.lower(), "wal")

    def test_transaction_rollback_on_exception(self):
        with self.assertRaises(StorageError):
            with self.db.transaction() as conn:
                conn.execute("INSERT INTO mods (unique_id, name, author, version, installation_type, installed_path) VALUES ('mod1', 'Mod 1', 'Author', '1.0.0', 'SMAPI_STANDARD', 'path');")
                raise RuntimeError("Forced simulation error")
        
        # Verify rollback
        conn = self.db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM mods WHERE unique_id = 'mod1';")
        count = cur.fetchone()[0]
        conn.close()
        self.assertEqual(count, 0)
