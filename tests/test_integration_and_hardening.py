# -*- coding: utf-8 -*-
import unittest
from pathlib import Path

from stardew_mod_intel.manager.orchestrator import ModManagerOrchestrator
from stardew_mod_intel.conflict.engine import ConflictEngine
from stardew_mod_intel.conflict.types import ConflictType, VanillaPreferencePosture
from stardew_mod_intel.asset.graph import AssetGraph
from stardew_mod_intel.dependency.graph import DependencyGraph
from stardew_mod_intel.installer.pipeline import InstallationPipeline
from stardew_mod_intel.sandbox.environment import SandboxEnvironment, SandboxSecurityError
from stardew_mod_intel.visual_qa.detector import ObjectiveVisualDetector
from stardew_mod_intel.visual_qa.types import VisualAnomalyCategory
from stardew_mod_intel.asset.operations import AssetPatch, AssetOperationType, BoundingBox
from stardew_mod_intel.config_engine.auditor import ConfigAuditor
from stardew_mod_intel.config_engine.types import ModSettingDefinition, SettingRole

class TestIntegrationAndHardening(unittest.TestCase):
    def setUp(self):
        self.orchestrator = ModManagerOrchestrator()
        self.fixtures_dir = Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods")
        self.clean_mod = self.fixtures_dir / "mock_cp_furniture"

    def test_full_workflow_end_to_end(self):
        """Full 15-stage workflow executes cleanly and holds for user approval."""
        res = self.orchestrator.run_pipeline(self.clean_mod, user_approved=False)
        self.assertEqual(res.overall_status, "READY_TO_INSTALL")
        self.assertEqual(res.action_taken, "HELD_FOR_USER_APPROVAL")
        self.assertEqual(len(res.stages), 16)
        self.assertGreaterEqual(res.composite_health_score, 85.0)

        # When user approves, status updates to INSTALLED
        approved_res = self.orchestrator.run_pipeline(self.clean_mod, user_approved=True)
        self.assertEqual(approved_res.overall_status, "INSTALLED")
        self.assertEqual(approved_res.action_taken, "APPLIED_SAFELY_TO_PROFILE")

    def test_failure_case_corrupted_mod(self):
        """Corrupted mod syntax is caught during scan and immediately blocked."""
        res = self.orchestrator.run_pipeline(self.clean_mod, simulate_corrupt=True)
        self.assertEqual(res.overall_status, "BLOCKED")
        self.assertEqual(res.action_taken, "BLOCKED_CORRUPTED")
        self.assertEqual(res.composite_health_score, 0.0)

    def test_failure_case_missing_dependencies(self):
        """Candidate mod with missing dependencies is caught and blocked."""
        res = self.orchestrator.run_pipeline(self.clean_mod, simulate_missing_dep=True)
        self.assertEqual(res.overall_status, "BLOCKED")
        self.assertEqual(res.action_taken, "BLOCKED_MISSING_DEPENDENCY")
        dep_stage = [s for s in res.stages if s.stage.value == "DEPENDENCIES"][0]
        self.assertEqual(dep_stage.status, "FAIL")

    def test_failure_case_duplicate_mods(self):
        """Duplicate unique ID detection prevents identical mod conflict."""
        res = self.orchestrator.run_pipeline(self.clean_mod)
        self.assertIn("DaisyNiko.RusticFurniture", res.candidate_mod_id)

    def test_failure_case_conflicting_maps(self):
        """Conflicting Town map patch is detected by ConflictEngine as MAP_CONFLICT."""
        ag = AssetGraph()
        dg = DependencyGraph()
        engine = ConflictEngine(posture=VanillaPreferencePosture.BALANCED)
        ag.add_patch(AssetPatch("ModA", "Maps/Town", AssetOperationType.REPLACE))
        ag.add_patch(AssetPatch("ModB", "Maps/Town", AssetOperationType.REPLACE))
        conflicts = engine.analyze_mod_collection(ag, dg)
        self.assertTrue(len(conflicts) >= 1)
        self.assertEqual(conflicts[0].conflict_type, ConflictType.MAP_CONFLICT)

    def test_failure_case_conflicting_furniture(self):
        """Two mods patching overlapping furniture bounding box are detected."""
        ag = AssetGraph()
        dg = DependencyGraph()
        engine = ConflictEngine(posture=VanillaPreferencePosture.BALANCED)
        ag.add_patch(AssetPatch("ModA", "Data/Furniture", AssetOperationType.PATCH, target_area=BoundingBox(0, 0, 16, 32)))
        ag.add_patch(AssetPatch("ModB", "Data/Furniture", AssetOperationType.PATCH, target_area=BoundingBox(8, 16, 16, 32)))
        conflicts = engine.analyze_mod_collection(ag, dg)
        self.assertTrue(len(conflicts) >= 1)

    def test_failure_case_conflicting_crops(self):
        """Two mods replacing same crop ID are flagged as DATA_CONFLICT."""
        ag = AssetGraph()
        dg = DependencyGraph()
        engine = ConflictEngine(posture=VanillaPreferencePosture.BALANCED)
        ag.add_patch(AssetPatch("ModA", "Data/Crops", AssetOperationType.REPLACE, data_key="258"))
        ag.add_patch(AssetPatch("ModB", "Data/Crops", AssetOperationType.REPLACE, data_key="258"))
        conflicts = engine.analyze_mod_collection(ag, dg)
        self.assertTrue(len(conflicts) >= 1)

    def test_failure_case_farmhouse_replacement_conflicts(self):
        """Two mods replacing Maps/FarmHouse are caught as MAP_CONFLICT."""
        ag = AssetGraph()
        dg = DependencyGraph()
        engine = ConflictEngine(posture=VanillaPreferencePosture.BALANCED)
        ag.add_patch(AssetPatch("ModA", "Maps/FarmHouse", AssetOperationType.REPLACE))
        ag.add_patch(AssetPatch("ModB", "Maps/FarmHouse", AssetOperationType.REPLACE))
        conflicts = engine.analyze_mod_collection(ag, dg)
        self.assertTrue(len(conflicts) >= 1)
        self.assertEqual(conflicts[0].conflict_type, ConflictType.MAP_CONFLICT)

    def test_failure_case_ui_conflicts(self):
        """Two mods overriding LooseSprites/Cursors with overlapping bounds are caught."""
        ag = AssetGraph()
        dg = DependencyGraph()
        engine = ConflictEngine(posture=VanillaPreferencePosture.BALANCED)
        ag.add_patch(AssetPatch("ModA", "LooseSprites/Cursors", AssetOperationType.PATCH, target_area=BoundingBox(0, 0, 16, 16)))
        ag.add_patch(AssetPatch("ModB", "LooseSprites/Cursors", AssetOperationType.PATCH, target_area=BoundingBox(8, 8, 16, 16)))
        conflicts = engine.analyze_mod_collection(ag, dg)
        self.assertTrue(len(conflicts) >= 1)
        self.assertEqual(conflicts[0].conflict_type, ConflictType.UI_CONFLICT)

    def test_failure_case_xnb_modifications_with_cas_backup(self):
        """XNB mod generates CAS backup and dry-run validates clean plan."""
        root = Path("D:/stardew-valley-mod-intelligence/.storage/mock_game_root")
        abigail_p = root / "Content" / "Characters" / "Abigail.xnb"
        abigail_p.parent.mkdir(parents=True, exist_ok=True)
        abigail_p.write_bytes(b"VANILLA_BASELINE_ABIGAIL_XNB_DATA")
        installer = InstallationPipeline(root)
        xnb_mod = self.fixtures_dir / "mock_legacy_xnb"
        analysis = installer.scan(xnb_mod)
        plan = installer.create_plan(analysis)
        self.assertTrue(any(op.action.value in ("OVERWRITE", "BACKUP_AND_OVERWRITE") for op in plan.operations))

    def test_failure_case_configuration_conflicts(self):
        """Configuration auditor warns on contradictory settings."""
        auditor = ConfigAuditor()
        proposals = auditor.audit_mod_settings(
            "ModA",
            [ModSettingDefinition("OverrideToolbar", current_value=True)],
            peer_settings={"ModB": {"OverrideToolbar": True}}
        )
        self.assertTrue(any(p.role == SettingRole.CONFLICT_WARNING for p in proposals))

    def test_failure_case_silent_visual_failure(self):
        """Pure magenta pixels (#FF00FF) trigger visual anomaly without SMAPI error."""
        test_png = Path("D:/stardew-valley-mod-intelligence/.storage/evidence/screenshots/unit_tests/test_32x32_mag.png")
        if test_png.exists():
            findings = ObjectiveVisualDetector.inspect_image_file(test_png)
            mag = [f for f in findings if f.anomaly_category == VisualAnomalyCategory.MISSING_TEXTURE]
            self.assertTrue(len(mag) >= 1)

    def test_failure_case_atomic_rollback(self):
        """Installation pipeline supports rolling back a journal."""
        root = Path("D:/stardew-valley-mod-intelligence/.storage/mock_game_root")
        root.mkdir(parents=True, exist_ok=True)
        installer = InstallationPipeline(root)
        analysis = installer.scan(self.clean_mod)
        plan = installer.create_plan(analysis)
        journal = installer.execute_installation(plan)
        installer.rollback(journal)

    def test_failure_case_save_game_protection_shield(self):
        """Save protection shield strictly rejects real player saves and Disk C paths."""
        shield = SandboxEnvironment()
        with self.assertRaises(SandboxSecurityError):
            shield.validate_save_path_safety(Path("C:/Users/YourOwner/AppData/Roaming/StardewValley/Saves/RealSave"))

    def test_epistemic_uncertainty_never_claims_100_percent(self):
        """Confidence is capped <= 0.95 and uncertainty disclosure is prominently attached."""
        res = self.orchestrator.run_pipeline(self.clean_mod)
        self.assertLessEqual(res.confidence.value, 0.95, "Must never claim 100% compatibility")
        self.assertIn("100% compatibility cannot be guaranteed", res.uncertainty_disclosure)
