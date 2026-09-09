# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from stardew_mod_intel.core.config import AppConfig, get_config
from stardew_mod_intel.core.errors import SandboxSecurityError

class TestConfig(unittest.TestCase):
    def test_default_config_is_on_disk_d(self):
        config = get_config()
        self.assertTrue(str(config.base_dir).upper().startswith("D:"))
        self.assertTrue(str(config.database_path).upper().startswith("D:"))
        self.assertTrue(str(config.backup_vault_dir).upper().startswith("D:"))

    def test_disk_c_violation_raises_error(self):
        with self.assertRaises(SandboxSecurityError):
            AppConfig.validate_disk_d_path(Path(r"C:\Users\Test"))

    def test_disk_d_validation_passes(self):
        # Should not raise
        AppConfig.validate_disk_d_path(Path(r"D:\stardew-valley-mod-intelligence\test"))
