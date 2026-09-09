# -*- coding: utf-8 -*-
import unittest
import shutil
from pathlib import Path
from stardew_mod_intel.installer.pipeline import InstallationPipeline
from stardew_mod_intel.installer.uninstaller import UninstallManager
from stardew_mod_intel.installer.ownership import FileOwnershipTracker
from stardew_mod_intel.models.installation import FileAction, FileOperation, InstallationPlan
from stardew_mod_intel.core.errors import StorageError, ValidationError

VANILLA_ABIGAIL_BYTES = b"XNBw\x05\x01\x00VANILLA_ABIGAIL_BASELINE_SPRITE_DATA\x00" * 10

class TestSafeInstallation(unittest.TestCase):
    def setUp(self):
        self.game_root = Path(r"D:\stardew-valley-mod-intelligence\fixtures\fake_game_install")
        self.fixtures_dir = Path(r"D:\stardew-valley-mod-intelligence\fixtures\mock_mods")
        self.pipeline = InstallationPipeline(self.game_root)
        self.uninstaller = UninstallManager(self.game_root)

        # Ensure Abigail.xnb has pure vanilla baseline
        self.pipeline.ownership.remove_ownership("Content/Characters/Abigail.xnb")
        self.abigail_p = self.game_root / "Content" / "Characters" / "Abigail.xnb"
        self.abigail_p.parent.mkdir(parents=True, exist_ok=True)
        self.abigail_p.write_bytes(VANILLA_ABIGAIL_BYTES)

        self.vanilla_abigail_hash = FileOwnershipTracker.compute_sha256(self.abigail_p)
        self.pipeline.ownership.register_vanilla_baseline(
            "Content/Characters/Abigail.xnb",
            self.vanilla_abigail_hash,
            self.abigail_p.stat().st_size
        )

    def tearDown(self):
        # Restore Abigail baseline
        if hasattr(self, "abigail_p") and self.abigail_p.exists():
            self.abigail_p.write_bytes(VANILLA_ABIGAIL_BYTES)

        # Clean up installed mods in fake game Mods/
        mods_dir = self.game_root / "Mods"
        if mods_dir.exists():
            for item in mods_dir.iterdir():
                if item.is_dir():
                    shutil.rmtree(item, ignore_errors=True)

    def test_install_smapi_mod_into_mods_folder(self):
        """SMAPI mod routes into Mods/<ModName>/ with verify and commit."""
        smapi_mod_p = self.fixtures_dir / "mock_smapi_csharp"
        analysis = self.pipeline.scan(smapi_mod_p)
        plan = self.pipeline.create_plan(analysis)

        self.assertIn("Mods", plan.operations[0].destination_path)
        
        # Dry run
        clean, issues = self.pipeline.dry_run(plan)
        self.assertTrue(clean)

        # Apply
        journal = self.pipeline.execute_installation(plan)
        self.assertTrue(journal.is_committed)

        # Verify physical files
        installed_dll = self.game_root / "Mods" / "Automation Core" / "AutomationCore.dll"
        self.assertTrue(installed_dll.exists(), "DLL should be installed into Mods/Automation Core/")

        # Test uninstall
        uninst_res = self.uninstaller.uninstall_mod("Coder.AutomationCore")
        self.assertEqual(uninst_res["deleted_files"], len(plan.operations))
        self.assertFalse(installed_dll.exists(), "DLL should be deleted on uninstall")

    def test_install_content_patcher_routes_with_cp_prefix(self):
        """Content Patcher pack routes into Mods/[CP] <Name>/."""
        cp_mod_p = self.fixtures_dir / "mock_cp_furniture"
        analysis = self.pipeline.scan(cp_mod_p)
        plan = self.pipeline.create_plan(analysis)

        self.assertTrue(all("[CP]" in op.destination_path for op in plan.operations))

        journal = self.pipeline.execute_installation(plan)
        self.assertTrue(journal.is_committed)

        # Clean uninstall
        self.uninstaller.uninstall_mod("DaisyNiko.RusticFurniture")

    def test_install_xnb_with_cas_backup_and_restoration(self):
        """XNB mod overwrites Content/ but creates CAS backup; uninstall restores original."""
        xnb_mod_p = self.fixtures_dir / "mock_legacy_xnb"
        analysis = self.pipeline.scan(xnb_mod_p)
        plan = self.pipeline.create_plan(analysis)

        # One operation should be an OVERWRITE of Abigail.xnb
        overwrites = [op for op in plan.operations if op.action == FileAction.OVERWRITE]
        self.assertEqual(len(overwrites), 1)
        self.assertIn("Abigail.xnb", overwrites[0].destination_path)

        # Execute installation
        journal = self.pipeline.execute_installation(plan)
        self.assertTrue(journal.is_committed)

        # Verify overwritten content
        target_p = Path(overwrites[0].destination_path)
        new_hash = FileOwnershipTracker.compute_sha256(target_p)
        self.assertNotEqual(new_hash, self.vanilla_abigail_hash, "File should have modded content now")

        # Uninstall and verify byte-for-byte restoration of original vanilla file!
        uninst_res = self.uninstaller.uninstall_mod("mock_legacy_xnb")
        self.assertEqual(uninst_res["restored_files"], 1)

        restored_hash = FileOwnershipTracker.compute_sha256(target_p)
        self.assertEqual(restored_hash, self.vanilla_abigail_hash, "Original vanilla file must be restored byte-for-byte!")

    def test_unknown_modification_shield_blocks_silent_overwrite(self):
        """If an untracked party modified Abigail.xnb, the dry run must block silent overwrite."""
        # Simulate unknown manual user modification
        self.abigail_p.write_bytes(b"UNKNOWN_MANUAL_USER_MODIFICATION_BYTES_12345")

        xnb_mod_p = self.fixtures_dir / "mock_legacy_xnb"
        analysis = self.pipeline.scan(xnb_mod_p)
        plan = self.pipeline.create_plan(analysis)

        clean, issues = self.pipeline.dry_run(plan)
        self.assertFalse(clean, "Dry run must fail when unknown modification detected")
        self.assertTrue(any("UNKNOWN MODIFICATION SHIELD" in iss for iss in issues))

    def test_simulated_failure_triggers_clean_rollback(self):
        """Simulated disk failure during apply must roll back all changes completely."""
        smapi_mod_p = self.fixtures_dir / "mock_smapi_csharp"
        analysis = self.pipeline.scan(smapi_mod_p)
        plan = self.pipeline.create_plan(analysis)

        # Inject an invalid destination in the middle of the plan
        bad_op = FileOperation(
            source_path=plan.operations[0].source_path,
            destination_path="Z:\\NonExistentDrive\\BadPath\\File.bin",
            action=FileAction.CREATE,
            written_sha256="fake"
        )
        plan.operations.append(bad_op)

        with self.assertRaises(StorageError):
            self.pipeline.execute_installation(plan)

        # Verify that any files created before the failure were rolled back and deleted!
        installed_folder = self.game_root / "Mods" / "Automation Core"
        self.assertFalse(installed_folder.exists(), "Rollback must remove all partially created files")
