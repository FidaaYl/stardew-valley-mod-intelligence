# -*- coding: utf-8 -*-
import unittest
from stardew_mod_intel.conflict.engine import ConflictEngine
from stardew_mod_intel.conflict.types import (
    ConflictType, 
    ConflictSeverity, 
    VanillaPreferencePosture
)
from stardew_mod_intel.asset.graph import AssetGraph
from stardew_mod_intel.asset.operations import AssetPatch, AssetOperationType
from stardew_mod_intel.dependency.graph import DependencyGraph
from stardew_mod_intel.models.mod import ModManifest, InstallationType
from stardew_mod_intel.models.common import Semver, BoundingBox
from stardew_mod_intel.models.dependency import DependencyRequirement

class TestConflictEngine(unittest.TestCase):
    def setUp(self):
        self.asset_graph = AssetGraph()
        self.dep_graph = DependencyGraph()
        self.engine = ConflictEngine(posture=VanillaPreferencePosture.BALANCED)

    def test_category_isolation_no_false_positive(self):
        """Two mods in the CROPS category adding distinct items must NOT conflict."""
        self.asset_graph.add_patch(AssetPatch("ModA", "Data/Crops", AssetOperationType.ADD, data_key="MysticMelon"))
        self.asset_graph.add_patch(AssetPatch("ModB", "Data/Crops", AssetOperationType.ADD, data_key="Starberry"))

        conflicts = self.engine.analyze_mod_collection(self.asset_graph, self.dep_graph)
        self.assertEqual(len(conflicts), 0, "Disjoint additions in the same category must NOT conflict")

    def test_hard_conflict_exclusive_replacement(self):
        """Two mods attempting destructive replacement of a non-map asset triggers HARD_CONFLICT."""
        self.asset_graph.add_patch(AssetPatch("ModA", "Characters/Abigail", AssetOperationType.REPLACE))
        self.asset_graph.add_patch(AssetPatch("ModB", "Characters/Abigail", AssetOperationType.REPLACE))

        conflicts = self.engine.analyze_mod_collection(self.asset_graph, self.dep_graph)
        self.assertTrue(any(c.conflict_type == ConflictType.HARD_CONFLICT for c in conflicts))
        hard_c = [c for c in conflicts if c.conflict_type == ConflictType.HARD_CONFLICT][0]
        self.assertEqual(hard_c.severity, ConflictSeverity.BLOCKING)
        self.assertIn("ModA", hard_c.involved_mods)
        self.assertIn("ModB", hard_c.involved_mods)
        self.assertTrue(len(hard_c.possible_solutions) > 0)

    def test_map_conflict_on_farmhouse(self):
        """Two mods modifying Maps/FarmHouse trigger MAP_CONFLICT."""
        self.asset_graph.add_patch(AssetPatch("ModA", "Maps/FarmHouse", AssetOperationType.REPLACE))
        self.asset_graph.add_patch(AssetPatch("ModB", "Maps/FarmHouse", AssetOperationType.REPLACE))

        conflicts = self.engine.analyze_mod_collection(self.asset_graph, self.dep_graph)
        self.assertTrue(any(c.conflict_type == ConflictType.MAP_CONFLICT for c in conflicts))
        map_c = [c for c in conflicts if c.conflict_type == ConflictType.MAP_CONFLICT][0]
        self.assertEqual(map_c.affected_asset_or_system, "Maps/FarmHouse")

    def test_visual_conflict_sprite_overlap(self):
        """Two mods with intersecting bounding boxes trigger VISUAL_CONFLICT."""
        self.asset_graph.add_patch(AssetPatch("ModA", "Data/Furniture", AssetOperationType.OVERLAY, target_area=BoundingBox(0, 0, 32, 32)))
        self.asset_graph.add_patch(AssetPatch("ModB", "Data/Furniture", AssetOperationType.OVERLAY, target_area=BoundingBox(16, 16, 32, 32)))

        conflicts = self.engine.analyze_mod_collection(self.asset_graph, self.dep_graph)
        self.assertTrue(any(c.conflict_type == ConflictType.VISUAL_CONFLICT for c in conflicts))
        vis_c = [c for c in conflicts if c.conflict_type == ConflictType.VISUAL_CONFLICT][0]
        self.assertEqual(vis_c.severity, ConflictSeverity.VISUAL_GLITCH)
        self.assertIn("overlap", vis_c.explanation.lower())

    def test_ui_conflict_on_cursors(self):
        """Overlapping bounding boxes on LooseSprites/Cursors triggers UI_CONFLICT."""
        self.asset_graph.add_patch(AssetPatch("ModA", "LooseSprites/Cursors", AssetOperationType.OVERLAY, target_area=BoundingBox(0, 0, 16, 16)))
        self.asset_graph.add_patch(AssetPatch("ModB", "LooseSprites/Cursors", AssetOperationType.OVERLAY, target_area=BoundingBox(8, 8, 16, 16)))

        conflicts = self.engine.analyze_mod_collection(self.asset_graph, self.dep_graph)
        self.assertTrue(any(c.conflict_type == ConflictType.UI_CONFLICT for c in conflicts))

    def test_data_conflict_on_identical_keys(self):
        """Two mods editing Parsnip key 472 trigger DATA_CONFLICT."""
        self.asset_graph.add_patch(AssetPatch("ModA", "Data/Crops", AssetOperationType.PATCH, data_key="472"))
        self.asset_graph.add_patch(AssetPatch("ModB", "Data/Crops", AssetOperationType.PATCH, data_key="472"))

        conflicts = self.engine.analyze_mod_collection(self.asset_graph, self.dep_graph)
        self.assertTrue(any(c.conflict_type == ConflictType.DATA_CONFLICT for c in conflicts))

    def test_dependency_conflict_missing_prerequisite(self):
        """Mod requiring missing dependency triggers DEPENDENCY_CONFLICT."""
        manifest = ModManifest(
            unique_id="ModA", name="A", author="X", version=Semver(1,0,0),
            installation_type=InstallationType.SMAPI_STANDARD
        )
        self.dep_graph.add_mod(manifest)
        self.dep_graph.add_dependency(DependencyRequirement("ModA", "MissingLib", is_required=True))

        conflicts = self.engine.analyze_mod_collection(self.asset_graph, self.dep_graph)
        self.assertTrue(any(c.conflict_type == ConflictType.DEPENDENCY_CONFLICT for c in conflicts))
        dep_c = [c for c in conflicts if c.conflict_type == ConflictType.DEPENDENCY_CONFLICT][0]
        self.assertEqual(dep_c.affected_asset_or_system, "MissingLib")
        self.assertEqual(dep_c.severity, ConflictSeverity.BLOCKING)

    def test_user_posture_strict_vanilla_vs_intentional(self):
        """Strict vanilla preservation flags replacement, intentional override allows it."""
        self.asset_graph.add_patch(AssetPatch("RetextureMod", "Data/Furniture", AssetOperationType.REPLACE))

        # 1. Under STRICT_VANILLA posture
        strict_engine = ConflictEngine(posture=VanillaPreferencePosture.STRICT_VANILLA)
        strict_conflicts = strict_engine.analyze_mod_collection(self.asset_graph, self.dep_graph)
        self.assertTrue(any(c.is_vanilla_violation for c in strict_conflicts))

        # 2. Under INTENTIONAL_OVERRIDE posture
        intent_engine = ConflictEngine(posture=VanillaPreferencePosture.INTENTIONAL_OVERRIDE)
        intent_conflicts = intent_engine.analyze_mod_collection(self.asset_graph, self.dep_graph)
        self.assertFalse(any(c.is_vanilla_violation for c in intent_conflicts))

    def test_potential_conflict_on_unknown_operation(self):
        """Ambiguous patch triggers POTENTIAL_CONFLICT without claiming false certainty."""
        self.asset_graph.add_patch(AssetPatch("AmbiguousMod", "Maps/UncertainMap", AssetOperationType.UNKNOWN, is_resolved=False))

        conflicts = self.engine.analyze_mod_collection(self.asset_graph, self.dep_graph)
        self.assertTrue(any(c.conflict_type == ConflictType.POTENTIAL_CONFLICT for c in conflicts))
        pot_c = [c for c in conflicts if c.conflict_type == ConflictType.POTENTIAL_CONFLICT][0]
        self.assertLessEqual(pot_c.confidence.value, 0.50)

    def test_configuration_conflict(self):
        """Contradictory config options in config.json trigger CONFIGURATION_CONFLICT."""
        cfg_settings = {
            "ModA": {"OverrideToolbar": True},
            "ModB": {"OverrideToolbar": True}
        }
        conflicts = self.engine.analyze_mod_collection(self.asset_graph, self.dep_graph, config_settings=cfg_settings)
        self.assertTrue(any(c.conflict_type == ConflictType.CONFIGURATION_CONFLICT for c in conflicts))
        cfg_c = [c for c in conflicts if c.conflict_type == ConflictType.CONFIGURATION_CONFLICT][0]
        self.assertIn("ModA", cfg_c.involved_mods)
        self.assertIn("ModB", cfg_c.involved_mods)
