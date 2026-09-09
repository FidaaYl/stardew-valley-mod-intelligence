# -*- coding: utf-8 -*-
import unittest
import shutil
from pathlib import Path
from stardew_mod_intel.storage.cas_vault import CASVault

class TestCASVault(unittest.TestCase):
    def setUp(self):
        self.test_vault_dir = Path(r"D:\stardew-valley-mod-intelligence\.backups\vault_test")
        self.vault = CASVault(self.test_vault_dir)
        self.sample_file = self.test_vault_dir / "sample.txt"
        self.sample_file.parent.mkdir(parents=True, exist_ok=True)
        self.sample_file.write_text("Stardew Valley Mod Intelligence Test Data", encoding="utf-8")

    def tearDown(self):
        if self.test_vault_dir.exists():
            shutil.rmtree(self.test_vault_dir, ignore_errors=True)

    def test_store_and_restore_file(self):
        blob = self.vault.store_file(self.sample_file)
        self.assertIsNotNone(blob.sha256)
        self.assertTrue(self.vault.has_blob(blob.sha256))

        # Restore to new location
        restored_file = self.test_vault_dir / "restored.txt"
        self.vault.restore_file(blob.sha256, restored_file)
        self.assertTrue(restored_file.exists())
        self.assertEqual(restored_file.read_text(encoding="utf-8"), "Stardew Valley Mod Intelligence Test Data")
