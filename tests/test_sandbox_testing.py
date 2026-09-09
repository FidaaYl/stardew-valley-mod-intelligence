# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from stardew_mod_intel.profile.manager import ProfileManager
from stardew_mod_intel.sandbox.environment import SandboxEnvironment
from stardew_mod_intel.models.testing import TestStatus
from stardew_mod_intel.core.errors import SandboxSecurityError

class TestSandboxTesting(unittest.TestCase):
    def setUp(self):
        self.profile_mgr = ProfileManager()
        self.sandbox = SandboxEnvironment()
        self.fixtures_dir = Path(r"D:\stardew-valley-mod-intelligence\fixtures\mock_mods")

    def test_profile_creation_and_cloning(self):
        """Verify profile creation, database persistence, and cloning."""
        p = self.profile_mgr.create_profile(
            name="Mega Loadout 287",
            description="Production modpack with 287 mods",
            mod_ids=[f"Mod_{i:03d}" for i in range(1, 288)]
        )
        self.assertEqual(len(p.mods), 287)

        # Retrieve
        fetched = self.profile_mgr.get_profile(p.profile_id)
        self.assertIsNotNone(fetched)
        self.assertEqual(len(fetched.mods), 287)

        # Clone
        cloned = self.profile_mgr.clone_profile(p.profile_id, "Mega Loadout 287 - Clone")
        self.assertEqual(cloned.name, "Mega Loadout 287 - Clone")
        self.assertEqual(len(cloned.mods), 287)

        # Clean up
        self.profile_mgr.delete_profile(p.profile_id)
        self.profile_mgr.delete_profile(cloned.profile_id)

    def test_branch_test_profile_with_candidate(self):
        """Branch a test profile: 287 mods + 1 candidate mod = 288 mods."""
        base = self.profile_mgr.create_profile(
            name="Base For Branch",
            mod_ids=["ModA", "ModB"]
        )
        test_p = self.profile_mgr.branch_test_profile(base.profile_id, "NewCandidateMod")
        self.assertIn("NewCandidateMod", [m.unique_id for m in test_p.mods])
        self.assertEqual(len(test_p.mods), 3)

        self.profile_mgr.delete_profile(base.profile_id)
        self.profile_mgr.delete_profile(test_p.profile_id)

    def test_save_game_protection_shield_blocks_real_saves(self):
        """Save game protection shield must reject real saves and Disk C paths."""
        # 1. Disk C path
        with self.assertRaises(SandboxSecurityError):
            self.sandbox.validate_save_path_safety(Path("C:/Users/User/AppData/Roaming/StardewValley/Saves/RealSave"))

        # 2. Path outside sandbox
        with self.assertRaises(SandboxSecurityError):
            self.sandbox.validate_save_path_safety(Path("D:/stardew-valley-mod-intelligence/.storage/Saves"))

        # 3. Path strictly inside sandbox passes
        valid_p = self.sandbox.sandbox_root / "test_123" / "Saves"
        self.sandbox.validate_save_path_safety(valid_p)

    def test_sandbox_provisioning_and_test_plan(self):
        """Provisioning sandbox creates isolated directories and synthetic save."""
        p = self.profile_mgr.create_profile("Temp Test Profile", mod_ids=["DummyMod"])
        candidate_mod = self.fixtures_dir / "mock_smapi_csharp"

        instance_dir, plan = self.sandbox.provision_sandbox(p, candidate_mod)
        try:
            self.assertTrue(instance_dir.exists())
            self.assertTrue((instance_dir / "Mods").exists())
            self.assertTrue((instance_dir / "Saves" / "Farm_Sandbox_Test").exists())
            self.assertTrue((instance_dir / "Saves" / "Farm_Sandbox_Test" / "Farm_Sandbox_Test.xml").exists())
            self.assertEqual(plan.test_save_name, "Farm_Sandbox_Test")
            self.assertTrue(len(plan.expected_checks) >= 4)
        finally:
            self.sandbox.cleanup(instance_dir)
            self.profile_mgr.delete_profile(p.profile_id)

    def test_successful_sandbox_execution_and_storage(self):
        """Clean candidate mod execution produces SUCCESS, logs, and DB record."""
        p = self.profile_mgr.create_profile("Clean Exec Profile")
        candidate_mod = self.fixtures_dir / "mock_smapi_csharp"

        instance_dir, plan = self.sandbox.provision_sandbox(p, candidate_mod)
        try:
            result = self.sandbox.execute_sandbox_test(plan, instance_dir)
            self.assertEqual(result.status, TestStatus.SUCCESS)
            self.assertEqual(result.exit_code, 0)

            # Check log file
            log_f = instance_dir / "logs" / "SMAPI-latest.txt"
            self.assertTrue(log_f.exists())
            log_content = log_f.read_text(encoding="utf-8")
            self.assertIn("Loaded 1 mods successfully", log_content)
        finally:
            self.sandbox.cleanup(instance_dir)
            self.profile_mgr.delete_profile(p.profile_id)

    def test_candidate_mod_failure_detection(self):
        """Candidate mod with missing dependencies fails sandbox test."""
        p = self.profile_mgr.create_profile("Failing Exec Profile")
        # RetroBeds requires AlternativeTextures which is not in the sandbox
        candidate_mod = self.fixtures_dir / "mock_at_pack"

        instance_dir, plan = self.sandbox.provision_sandbox(p, candidate_mod)
        try:
            result = self.sandbox.execute_sandbox_test(plan, instance_dir)
            self.assertEqual(result.status, TestStatus.FAILED)
            self.assertEqual(result.exit_code, 1)

            log_f = instance_dir / "logs" / "SMAPI-latest.txt"
            log_content = log_f.read_text(encoding="utf-8")
            self.assertIn("requires 'PeacefulEnd.AlternativeTextures'", log_content)
        finally:
            self.sandbox.cleanup(instance_dir)
            self.profile_mgr.delete_profile(p.profile_id)

    def test_failure_recovery_and_cleanup(self):
        """Cleanup removes temporary sandbox instance completely."""
        p = self.profile_mgr.create_profile("Cleanup Profile")
        candidate_mod = self.fixtures_dir / "mock_smapi_csharp"

        instance_dir, _ = self.sandbox.provision_sandbox(p, candidate_mod)
        self.assertTrue(instance_dir.exists())

        self.sandbox.cleanup(instance_dir)
        self.assertFalse(instance_dir.exists(), "Instance directory must be completely purged")
        self.profile_mgr.delete_profile(p.profile_id)

