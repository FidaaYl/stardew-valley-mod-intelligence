# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from stardew_mod_intel.runtime.launcher import ControlledGameLauncher
from stardew_mod_intel.runtime.types import StartupStatus, SaveLoadStatus
from stardew_mod_intel.runtime.log_parser import SMAPILogParser
from stardew_mod_intel.runtime.storage import RuntimeResultRepository

class TestRuntimeTesting(unittest.TestCase):
    def setUp(self):
        self.launcher = ControlledGameLauncher()
        self.repo = RuntimeResultRepository()
        self.fixtures_dir = Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods")
        self.candidate_mod = self.fixtures_dir / "mock_smapi_csharp"

    def test_clean_runtime_execution(self):
        """Clean runtime execution reports PASS across all metrics while keeping visual unverified."""
        res = self.launcher.run_controlled_test(self.candidate_mod)
        self.assertEqual(res.game_startup, StartupStatus.PASS)
        self.assertEqual(res.save_loading, SaveLoadStatus.PASS)
        self.assertEqual(res.smapi_error_count, 0)
        self.assertEqual(res.missing_asset_count, 0)
        self.assertFalse(res.runtime_crash)
        self.assertIn("UNVERIFIED", res.visual_verification_status)
        self.assertIn("Visual aesthetics and rendering fidelity remain unverified", res.summary_verdict)

    def test_startup_crash_detection(self):
        """Startup crash is caught, flagged as crash, and exit code is non-zero."""
        res = self.launcher.run_controlled_test(self.candidate_mod, simulated_fault="STARTUP_CRASH")
        self.assertEqual(res.game_startup, StartupStatus.FAIL)
        self.assertTrue(res.runtime_crash)
        self.assertNotEqual(res.exit_code, 0)
        self.assertEqual(res.save_loading, SaveLoadStatus.SKIPPED)

    def test_mod_init_failure_detection(self):
        """Mod initialization exception during Entry() is captured and cataloged."""
        res = self.launcher.run_controlled_test(self.candidate_mod, simulated_fault="INIT_FAILURE")
        self.assertGreater(res.smapi_error_count, 0)
        self.assertTrue(len(res.mod_init_failures) > 0)

    def test_missing_asset_detection(self):
        """Missing content asset (Content Patcher 404) is isolated from crashes."""
        res = self.launcher.run_controlled_test(self.candidate_mod, simulated_fault="MISSING_ASSET")
        self.assertGreater(res.missing_asset_count, 0)
        self.assertFalse(res.runtime_crash, "Missing asset should not be classified as a game crash")

    def test_save_load_failure_detection(self):
        """Save loading failure is isolated from startup failure."""
        res = self.launcher.run_controlled_test(self.candidate_mod, simulated_fault="SAVE_LOAD_FAIL")
        self.assertEqual(res.game_startup, StartupStatus.PASS)
        self.assertEqual(res.save_loading, SaveLoadStatus.FAIL)

    def test_log_parser_extracts_stack_trace(self):
        """SMAPILogParser associates C# stack trace lines with parent error event."""
        sample_log = (
            "[12:00:01 ERROR SMAPI] An error occurred in the mod:\n"
            "System.NullReferenceException: Object reference not set\n"
            "   at StardewValley.Menus.ShopMenu.draw()\n"
            "   at StardewModdingAPI.Framework.SGame.Draw()"
        )
        events = SMAPILogParser.parse_log_text(sample_log)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].level, "ERROR")
        self.assertIsNotNone(events[0].stack_trace)
        self.assertIn("ShopMenu.draw()", events[0].stack_trace)

    def test_dedicated_sqlite_storage_separation(self):
        """Runtime results persist in dedicated runtime_test_results table."""
        res = self.launcher.run_controlled_test(self.candidate_mod)
        record = self.repo.get_result(res.run_id)
        self.assertIsNotNone(record)
        self.assertEqual(record["run_id"], res.run_id)
        self.assertEqual(record["game_startup"], "PASS")
        self.assertEqual(record["visual_verification_status"], res.visual_verification_status)

    def test_format_summary_card_exact_phrasing(self):
        """Summary card contains exact user requested lines."""
        res = self.launcher.run_controlled_test(self.candidate_mod)
        card = res.format_summary_card()
        self.assertIn("Game startup: PASS", card)
        self.assertIn("Save loading: PASS", card)
        self.assertIn("SMAPI errors: 0", card)
        self.assertIn("Missing assets: 0", card)
        self.assertIn("Runtime crash: NO", card)
