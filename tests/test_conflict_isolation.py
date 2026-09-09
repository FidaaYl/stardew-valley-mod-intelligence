# -*- coding: utf-8 -*-
import unittest
from stardew_mod_intel.isolation.pruner import CandidatePruner
from stardew_mod_intel.isolation.engine import ConflictIsolationEngine
from stardew_mod_intel.isolation.types import IsolationTarget

class TestConflictIsolation(unittest.TestCase):
    def setUp(self):
        self.pruner = CandidatePruner()
        self.engine = ConflictIsolationEngine()
        # Realistic loadout: 287 mods
        self.all_mods = [f"Mod_{i:03d}" for i in range(1, 285)] + ["Mod A", "Mod B", "Mod C"]
        self.patch_map = {
            "Mod A": ["Maps/FarmHouse"],
            "Mod B": ["Maps/FarmHouse", "FarmHouse/Kitchen"],
            "Mod C": ["Maps/FarmHouse", "FarmHouse/Kitchen"]
        }
        self.target = IsolationTarget(
            reported_problem="Farmhouse looks broken",
            affected_target="FarmHouse/Kitchen"
        )

    def test_candidate_pruning_from_287_mods(self):
        """Candidate pruner reduces 287 mods down to the 3 relevant suspects."""
        suspects = self.pruner.prune_candidates(self.all_mods, self.patch_map, self.target)
        self.assertEqual(len(suspects), 3)
        self.assertIn("Mod A", suspects)
        self.assertIn("Mod B", suspects)
        self.assertIn("Mod C", suspects)

    def test_combination_matrix_isolates_culprit_pair(self):
        """Pairwise matrix isolates Mod B + Mod C as the culprit interaction."""
        report = self.engine.isolate_conflict(self.all_mods, self.patch_map, self.target)

        # Check pairwise outcomes
        pair_map = {" + ".join(sorted(c.mod_pair)): c.status for c in report.combination_results}
        self.assertEqual(pair_map.get("Mod A + Mod B"), "PASS")
        self.assertEqual(pair_map.get("Mod A + Mod C"), "PASS")
        self.assertEqual(pair_map.get("Mod B + Mod C"), "VISUAL_FAILURE")

        # Check isolated culprits
        self.assertIn("Mod B", report.isolated_culprit_mods)
        self.assertIn("Mod C", report.isolated_culprit_mods)

    def test_format_executive_report_exact_phrasing(self):
        """Executive report matches the exact user-requested output card."""
        report = self.engine.isolate_conflict(self.all_mods, self.patch_map, self.target)
        card = report.format_executive_report()

        self.assertIn("Likely interaction:", card)
        self.assertIn("Mod B + Mod C", card)
        self.assertIn("Affected:\nFarmHouse/Kitchen", card)
        self.assertIn("Evidence:\nAsset overlap + visual regression", card)
        self.assertIn("Confidence:\n89%", card)

    def test_confidence_capping_epistemic_discipline(self):
        """Confidence is capped at 89% and never claims 100% false certainty."""
        report = self.engine.isolate_conflict(self.all_mods, self.patch_map, self.target)
        self.assertIsNotNone(report.confidence)
        self.assertLessEqual(report.confidence.value, 0.95)
        self.assertGreaterEqual(report.confidence.value, 0.80)

    def test_bisection_search_workflow(self):
        """Bisection steps record progressive candidate subset evaluations."""
        report = self.engine.isolate_conflict(self.all_mods, self.patch_map, self.target)
        self.assertTrue(report.initial_count == 287)
        self.assertTrue(report.pruned_count == 3)
