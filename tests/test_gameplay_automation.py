# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from stardew_mod_intel.gameplay.runner import GameplayTestRunner
from stardew_mod_intel.gameplay.selector import ScenarioSelector
from stardew_mod_intel.gameplay.types import StepStatus, ScenarioExecutionContext
from stardew_mod_intel.gameplay.scenarios.farmhouse import FarmhouseScenario
from stardew_mod_intel.gameplay.scenarios.furniture import FurnitureScenario
from stardew_mod_intel.gameplay.scenarios.crops import CropScenario
from stardew_mod_intel.gameplay.scenarios.ui import UIScenario
from stardew_mod_intel.asset.operations import CanonicalAssetCategory, AssetPatch, AssetOperationType

class TestGameplayAutomation(unittest.TestCase):
    def setUp(self):
        self.runner = GameplayTestRunner()
        self.selector = ScenarioSelector()
        self.fixtures_dir = Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods")
        self.scratch_dir = Path("D:/stardew-valley-mod-intelligence/.storage/evidence/screenshots/unit_tests")
        self.scratch_dir.mkdir(parents=True, exist_ok=True)

    def test_scenario_selector_relevant_matching(self):
        """Selector only matches scenarios relevant to what the mod touches."""
        furniture_patches = [
            AssetPatch("ModA", "Data/Furniture", AssetOperationType.PATCH)
        ]
        matched = self.selector.select_relevant_scenarios(furniture_patches, [CanonicalAssetCategory.FURNITURE])
        matched_ids = [s.scenario_id for s in matched]
        self.assertIn("SCENARIO_FURNITURE", matched_ids)
        self.assertNotIn("SCENARIO_CROPS", matched_ids)
        self.assertNotIn("SCENARIO_FARMHOUSE", matched_ids)

    def test_farmhouse_scenario_execution_11_steps(self):
        """FarmhouseScenario executes 11 deterministic steps with assertions & screenshots."""
        ctx = ScenarioExecutionContext(
            sandbox_dir=Path("D:/stardew-valley-mod-intelligence/.sandbox"),
            screenshots_dir=self.scratch_dir,
            candidate_mod_id="TestFarmhouseMod"
        )
        scenario = FarmhouseScenario()
        res = scenario.execute(ctx)

        self.assertEqual(len(res.steps), 11)
        self.assertEqual(res.overall_status, StepStatus.PASS)
        self.assertTrue(len(res.screenshots) >= 1)
        step_names = [s.name for s in res.steps]
        self.assertIn("Enter farmhouse", step_names)
        self.assertIn("Test room transitions", step_names)
        self.assertIn("Inspect furniture", step_names)

    def test_furniture_scenario_execution_5_steps(self):
        """FurnitureScenario executes 5 deterministic steps: obtain, place, inspect, interact, remove."""
        ctx = ScenarioExecutionContext(
            sandbox_dir=Path("D:/stardew-valley-mod-intelligence/.sandbox"),
            screenshots_dir=self.scratch_dir,
            candidate_mod_id="TestFurnitureMod"
        )
        scenario = FurnitureScenario()
        res = scenario.execute(ctx)

        self.assertEqual(len(res.steps), 5)
        self.assertEqual(res.overall_status, StepStatus.PASS)
        step_names = [s.name for s in res.steps]
        self.assertEqual(step_names, ["Obtain furniture", "Place it", "Inspect sprite", "Interact if supported", "Remove it"])

    def test_crops_scenario_execution_7_steps(self):
        """CropScenario executes 7 deterministic steps: seed, plant, advance, growth, harvest, item, icon."""
        ctx = ScenarioExecutionContext(
            sandbox_dir=Path("D:/stardew-valley-mod-intelligence/.sandbox"),
            screenshots_dir=self.scratch_dir,
            candidate_mod_id="TestCropMod"
        )
        scenario = CropScenario()
        res = scenario.execute(ctx)

        self.assertEqual(len(res.steps), 7)
        self.assertEqual(res.overall_status, StepStatus.PASS)
        step_names = [s.name for s in res.steps]
        self.assertIn("Advance test time", step_names)
        self.assertIn("Check resulting item", step_names)
        self.assertIn("Check icon", step_names)

    def test_ui_scenario_execution_5_steps(self):
        """UIScenario executes 5 deterministic steps: inventory, menus, icons, tooltips, screens."""
        ctx = ScenarioExecutionContext(
            sandbox_dir=Path("D:/stardew-valley-mod-intelligence/.sandbox"),
            screenshots_dir=self.scratch_dir,
            candidate_mod_id="TestUIMod"
        )
        scenario = UIScenario()
        res = scenario.execute(ctx)

        self.assertEqual(len(res.steps), 5)
        self.assertEqual(res.overall_status, StepStatus.PASS)
        step_names = [s.name for s in res.steps]
        self.assertIn("Inspect tooltips", step_names)
        self.assertIn("Test relevant UI screens", step_names)

    def test_assertion_failure_prevents_false_success(self):
        """A failed assertion at any step immediately fails the scenario; does not claim false success."""
        ctx = ScenarioExecutionContext(
            sandbox_dir=Path("D:/stardew-valley-mod-intelligence/.sandbox"),
            screenshots_dir=self.scratch_dir,
            candidate_mod_id="FailingMod",
            simulate_assertion_failure="Inspect sprite"
        )
        scenario = FurnitureScenario()
        res = scenario.execute(ctx)

        self.assertEqual(res.overall_status, StepStatus.FAIL)
        self.assertIsNotNone(res.failure_reason)
        self.assertIn("Inspect sprite", res.failure_reason)

    def test_evidence_and_screenshots_stored_on_disk_d(self):
        """Screenshots and test audit tables persist strictly on Disk D."""
        mod_p = self.fixtures_dir / "mock_cp_furniture"
        results = self.runner.run_gameplay_tests(mod_p)

        self.assertTrue(len(results) >= 1)
        res = results[0]
        self.assertEqual(res.overall_status, StepStatus.PASS)
        self.assertTrue(len(res.screenshots) >= 1)
        for scr in res.screenshots:
            self.assertTrue(scr.startswith("D:"), "Screenshots must be on Disk D")
            self.assertTrue(Path(scr).exists(), "Screenshot file must exist")
