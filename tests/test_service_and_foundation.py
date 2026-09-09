# -*- coding: utf-8 -*-
import unittest
import os
import time
import threading
from pathlib import Path

from stardew_mod_intel.models.mechanism import ModRole, CanonicalMechanism, InstallationType
from stardew_mod_intel.installer.deployment import VirtualDeploymentEngine
from stardew_mod_intel.storage.database import DatabaseManager
from stardew_mod_intel.service.jobs import JobManager, JobStatus
from stardew_mod_intel.service.engine import ModIntelligenceEngine
from stardew_mod_intel.service.types import ExecutionPurity, StructuredAppError

class TestServiceAndFoundation(unittest.TestCase):
    def setUp(self):
        self.fixtures_dir = Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods")
        self.clean_mod = self.fixtures_dir / "mock_cp_furniture"
        self.test_root = Path("D:/stardew-valley-mod-intelligence/.storage/test_foundation")
        self.test_root.mkdir(parents=True, exist_ok=True)

    def test_canonical_mechanism_model(self):
        """Canonical mechanism model cleanly separates Mod Loaders, Frameworks, and Packs."""
        cp_pack = CanonicalMechanism.CONTENT_PATCHER_PACK
        self.assertEqual(cp_pack.role, ModRole.CONTENT_PACK)
        self.assertEqual(cp_pack.parent_framework_id, "Pathoschild.ContentPatcher")
        self.assertTrue(cp_pack.requires_smapi)

        smapi = CanonicalMechanism.SMAPI_CSHARP
        self.assertEqual(smapi.role, ModRole.STANDALONE_PLUGIN)
        self.assertTrue(smapi.requires_smapi)

        xnb = CanonicalMechanism.XNB
        self.assertEqual(xnb.role, ModRole.DIRECT_ASSET_OVERWRITE)
        self.assertFalse(xnb.requires_smapi)

        # Backwards compatibility check
        self.assertEqual(InstallationType.CONTENT_PATCHER_PACK, CanonicalMechanism.CONTENT_PATCHER_PACK)

    def test_virtual_deployment_engine_hardlinks_and_isolation(self):
        """Virtual deployment hardlinks immutable files while isolating mutable config files."""
        mods_root = self.test_root / "virtual_mods"
        staging_root = self.test_root / "staging"
        mods_root.mkdir(parents=True, exist_ok=True)
        staging_root.mkdir(parents=True, exist_ok=True)

        engine = VirtualDeploymentEngine(mods_root=mods_root, staging_root=staging_root)

        # Deploy mock mod
        deployed = engine.deploy_mod(self.clean_mod, destination_folder_name="[CP] RusticFurniture")
        self.assertTrue(len(deployed) >= 1)

        manifest_dst = mods_root / "[CP] RusticFurniture" / "manifest.json"
        self.assertTrue(manifest_dst.exists())

        # Test profile switch
        state = engine.switch_profile("Profile_Cozy", [self.clean_mod])
        self.assertEqual(state["active_profile_id"], "Profile_Cozy")
        self.assertEqual(state["deployed_mods_count"], 1)
        self.assertLess(state["elapsed_ms"], 500, "Profile switch must execute in sub-second time")

        # Test undeploy
        removed = engine.undeploy_mod("mock_cp_furniture")
        self.assertTrue(removed >= 1)
        self.assertFalse((mods_root / "mock_cp_furniture").exists())
        # Staged source file must remain untouched!
        self.assertTrue((self.clean_mod / "manifest.json").exists())

    def test_sqlite_wal_mode_and_concurrency(self):
        """SQLite connects with WAL mode, normal sync, and handles concurrent worker threads."""
        db_mgr = DatabaseManager()
        conn = db_mgr.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("PRAGMA journal_mode;")
            journal_mode = cursor.fetchone()[0].lower()
            self.assertEqual(journal_mode, "wal", "Database must be in WAL mode")

            cursor.execute("PRAGMA synchronous;")
            sync_mode = cursor.fetchone()[0]
            self.assertEqual(sync_mode, 1, "Synchronous pragma must be NORMAL (1)")
        finally:
            conn.close()

        # Concurrency test: 4 threads writing simultaneously
        errors = []
        def worker(w_id):
            try:
                with db_mgr.transaction() as c:
                    c.execute("INSERT OR REPLACE INTO profiles (profile_id, name, description, is_active) VALUES (?, ?, ?, ?)",
                              (f"WAL_TEST_{w_id}", f"Profile {w_id}", "WAL Concurrency Test", 0))
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0, f"WAL mode must prevent lock contention errors: {errors}")

    def test_background_job_manager_lifecycle(self):
        """Background job executes asynchronously, updates progress, and completes."""
        mgr = JobManager(max_workers=2)
        progress_events = []

        def sample_task(update_progress, is_cancelled):
            for i in range(1, 6):
                if is_cancelled():
                    return "Cancelled"
                update_progress(i, 5, f"Processing step {i}/5")
                time.sleep(0.02)
            return "Done"

        job_id = mgr.submit_job("SampleTask", sample_task, total_steps=5)
        mgr.subscribe(job_id, lambda prog: progress_events.append(prog.progress_ratio))

        # Wait for completion
        for _ in range(50):
            p = mgr.get_progress(job_id)
            if p and p.status in (JobStatus.COMPLETED, JobStatus.FAILED):
                break
            time.sleep(0.02)

        prog = mgr.get_progress(job_id)
        self.assertIsNotNone(prog)
        self.assertEqual(prog.status, JobStatus.COMPLETED)
        self.assertEqual(prog.result, "Done")
        self.assertEqual(prog.progress_ratio, 1.0)
        self.assertTrue(len(progress_events) >= 1)
        mgr.shutdown()

    def test_background_job_manager_cancellation(self):
        """JobManager gracefully cancels running background jobs upon user request."""
        mgr = JobManager(max_workers=2)

        def infinite_task(update_progress, is_cancelled):
            for i in range(1, 1000):
                if is_cancelled():
                    return "Stopped"
                update_progress(i, 1000, f"Step {i}")
                time.sleep(0.01)
            return "Finished"

        job_id = mgr.submit_job("InfiniteTask", infinite_task, total_steps=1000)
        time.sleep(0.03)

        cancelled = mgr.cancel_job(job_id)
        self.assertTrue(cancelled)

        time.sleep(0.05)
        prog = mgr.get_progress(job_id)
        self.assertEqual(prog.status, JobStatus.CANCELLED)
        mgr.shutdown()

    def test_headless_service_operations(self):
        """ModIntelligenceEngine provides typed, non-terminal operations."""
        engine = ModIntelligenceEngine()

        # 1. Scan
        scan_res = engine.scan_mod(self.clean_mod)
        self.assertEqual(scan_res.mod_id, "DaisyNiko.RusticFurniture")
        self.assertEqual(scan_res.purity, ExecutionPurity.NATIVE_VERIFIED)

        # 2. Assets
        assets_res = engine.analyze_assets(self.clean_mod)
        self.assertEqual(assets_res.patch_count, 1)

        # 3. Conflicts
        conflict_res = engine.analyze_conflicts(self.clean_mod)
        self.assertIsNotNone(conflict_res)

        # 4. Installation preview
        plan_res = engine.create_installation_plan(self.clean_mod)
        self.assertEqual(plan_res.status, "PREVIEW")
        self.assertTrue(plan_res.requires_confirmation)

    def test_explicit_simulated_labeling(self):
        """Offline test runs are explicitly tagged as SIMULATED, never NATIVE_VERIFIED."""
        engine = ModIntelligenceEngine()
        test_res = engine.run_test(self.clean_mod)
        self.assertEqual(test_res.purity, ExecutionPurity.SIMULATED)
        self.assertIn("SIMULATED", test_res.summary_card)

    def test_structured_error_handling(self):
        """Scanning a non-existent path raises StructuredAppError with user message."""
        engine = ModIntelligenceEngine()
        fake_path = Path("D:/stardew-valley-mod-intelligence/non_existent_folder_xyz")
        with self.assertRaises(StructuredAppError) as cm:
            engine.scan_mod(fake_path)

        err = cm.exception
        self.assertEqual(err.error_code, "MOD_NOT_FOUND")
        self.assertTrue(err.recoverable)
        self.assertIn("not found", err.user_message)
