# -*- coding: utf-8 -*-
import unittest
from stardew_mod_intel.ecosystem.analyzer import EcosystemAnalyzer
from stardew_mod_intel.ecosystem.types import ExpansionSubsystem, EcosystemRiskTier
from stardew_mod_intel.asset.operations import AssetPatch, AssetOperationType

class TestEcosystemAnalysis(unittest.TestCase):
    def setUp(self):
        self.exp_id = "FlashShifter.StardewValleyExpandedCP"
        self.exp_name = "Stardew Valley Expanded"
        self.exp_patches = [
            AssetPatch(self.exp_id, "Maps/Town", AssetOperationType.PATCH),
            AssetPatch(self.exp_id, "Maps/Forest", AssetOperationType.PATCH),
            AssetPatch(self.exp_id, "Characters/Dialogue/Sophia", AssetOperationType.ADD),
            AssetPatch(self.exp_id, "Data/Events/Town", AssetOperationType.PATCH),
            AssetPatch(self.exp_id, "Data/Crops", AssetOperationType.PATCH),
            AssetPatch(self.exp_id, "Data/Shops", AssetOperationType.PATCH),
        ]

    def test_expansion_subsystem_classification(self):
        """Patches are classified accurately across the 12 expansion subsystem dimensions."""
        report = EcosystemAnalyzer.analyze_ecosystem(
            expansion_id=self.exp_id,
            expansion_name=self.exp_name,
            expansion_patches=self.exp_patches,
            expansion_dependencies=["SpaceCore", "Pathoschild.ContentPatcher"],
            loadout_peer_mods=[]
        )
        subs = report.affected_subsystems
        self.assertEqual(subs.get(ExpansionSubsystem.MAPS.value), 2)
        self.assertEqual(subs.get(ExpansionSubsystem.DIALOGUE.value), 1)
        self.assertEqual(subs.get(ExpansionSubsystem.EVENTS.value), 1)
        self.assertEqual(subs.get(ExpansionSubsystem.CROPS.value), 1)
        self.assertEqual(subs.get(ExpansionSubsystem.SHOPS.value), 1)

    def test_harmless_coexisting_mods_not_flagged_as_conflicts(self):
        """Independent additions in a 287-mod setup are recognized as harmlessly coexisting."""
        # 270 independent standalone mods + 17 overlapping mods = 287 mods
        peers = []
        for i in range(1, 271):
            peers.append({
                "mod_id": f"StandaloneMod_{i:03d}",
                "patches": [AssetPatch(f"StandaloneMod_{i:03d}", f"Data/StandaloneItem_{i}", AssetOperationType.ADD)]
            })
        for i in range(1, 18):
            peers.append({
                "mod_id": f"TownMod_{i:03d}",
                "patches": [AssetPatch(f"TownMod_{i:03d}", "Maps/Town", AssetOperationType.PATCH)]
            })

        report = EcosystemAnalyzer.analyze_ecosystem(
            expansion_id=self.exp_id,
            expansion_name=self.exp_name,
            expansion_patches=self.exp_patches,
            expansion_dependencies=["SpaceCore"],
            loadout_peer_mods=peers
        )
        self.assertEqual(report.loadout_mod_count, 287)
        self.assertEqual(report.coexisting_mods_count, 270, "Must not flag harmless standalone mods as conflicts")
        self.assertEqual(report.overlapping_mods_count, 17)

    def test_overlapping_systems_identification(self):
        """Mods modifying shared vanilla maps are flagged with high risk tier."""
        peers = [{
            "mod_id": "TownOverhaul",
            "patches": [AssetPatch("TownOverhaul", "Maps/Town", AssetOperationType.PATCH)]
        }]
        report = EcosystemAnalyzer.analyze_ecosystem(
            expansion_id=self.exp_id,
            expansion_name=self.exp_name,
            expansion_patches=self.exp_patches,
            expansion_dependencies=["SpaceCore"],
            loadout_peer_mods=peers
        )
        self.assertEqual(len(report.overlaps), 1)
        ov = report.overlaps[0]
        self.assertEqual(ov.subsystem, ExpansionSubsystem.MAPS)
        self.assertEqual(ov.risk_tier, EcosystemRiskTier.HIGH)
        self.assertEqual(ov.peer_mod_id, "TownOverhaul")

    def test_obsolete_framework_detection(self):
        """Obsolete framework dependencies (PyTK, TMXLoader) are detected and flagged."""
        report = EcosystemAnalyzer.analyze_ecosystem(
            expansion_id=self.exp_id,
            expansion_name=self.exp_name,
            expansion_patches=self.exp_patches,
            expansion_dependencies=["SpaceCore", "Platonymous.PyTK"],
            loadout_peer_mods=[{"mod_id": "LegacyTMXMod", "patches": []}]
        )
        self.assertTrue(len(report.known_incompatibilities) >= 1)
        incompat_str = " ".join(report.known_incompatibilities)
        self.assertIn("Platonymous.PyTK", incompat_str)

    def test_risk_based_sandbox_test_plan(self):
        """Prioritized test plan maps high-risk map overlaps to test scenarios."""
        peers = [{
            "mod_id": "TownOverhaul",
            "patches": [AssetPatch("TownOverhaul", "Maps/Town", AssetOperationType.PATCH)]
        }]
        report = EcosystemAnalyzer.analyze_ecosystem(
            expansion_id=self.exp_id,
            expansion_name=self.exp_name,
            expansion_patches=self.exp_patches,
            expansion_dependencies=["SpaceCore"],
            loadout_peer_mods=peers
        )
        self.assertIsNotNone(report.risk_test_plan)
        self.assertEqual(len(report.risk_test_plan.high_risk_scenarios), 1)
        self.assertIn("maps/town", report.risk_test_plan.high_risk_scenarios[0].lower())

    def test_compatibility_index_calculation_and_report(self):
        """Compatibility index is mathematically computed and executive dossier renders cleanly."""
        report = EcosystemAnalyzer.analyze_ecosystem(
            expansion_id=self.exp_id,
            expansion_name=self.exp_name,
            expansion_patches=self.exp_patches,
            expansion_dependencies=["SpaceCore"],
            loadout_peer_mods=[]
        )
        self.assertGreaterEqual(report.compatibility_index, 0.0)
        self.assertLessEqual(report.compatibility_index, 100.0)

        card = report.format_executive_report()
        self.assertIn("ECOSYSTEM COMPATIBILITY DOSSIER", card)
        self.assertIn("Harmless Coexisting Mods:", card)
        self.assertIn("Compatibility Index:", card)
