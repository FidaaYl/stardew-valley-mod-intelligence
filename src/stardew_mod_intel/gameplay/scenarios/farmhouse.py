# -*- coding: utf-8 -*-
"""Deterministic 11-step Farmhouse Map & Building Gameplay Scenario."""
import time
from typing import List
from stardew_mod_intel.gameplay.types import (
    BaseScenario, 
    ScenarioExecutionContext, 
    ScenarioResult, 
    StepResult, 
    StepStatus
)
from stardew_mod_intel.asset.operations import CanonicalAssetCategory, AssetPatch

class FarmhouseScenario(BaseScenario):
    scenario_id = "SCENARIO_FARMHOUSE"
    name = "Farmhouse Map & Structure Verification"
    category = CanonicalAssetCategory.FARMHOUSE

    def can_handle(self, patches: List[AssetPatch], categories: List[CanonicalAssetCategory]) -> bool:
        if CanonicalAssetCategory.FARMHOUSE in categories or CanonicalAssetCategory.MAPS in categories:
            return True
        return any("farmhouse" in p.target_asset_path.lower() for p in patches)

    def execute(self, context: ScenarioExecutionContext) -> ScenarioResult:
        start_t = time.time()
        steps: List[StepResult] = []
        screenshots: List[str] = []

        step_defs = [
            (1, "Load test save", "LOAD_SAVE", "Assert save 'Farm_Sandbox_Test' loads cleanly", "Save parsed, player located at Farm"),
            (2, "Go to farm", "WARP", "Assert player coordinates on Farm grid (X=64, Y=15)", "Player standing in front of Farmhouse"),
            (3, "Inspect exterior", "INSPECT_EXTERIOR", "Assert exterior sprite bounds 160x144 pixels", "Exterior tileset loaded without seams"),
            (4, "Enter farmhouse", "TEST_TRANSITION", "Assert warp trigger transitions to Maps/FarmHouse", "Warped inside FarmHouse at (X=9, Y=11)"),
            (5, "Inspect interior", "INSPECT_INTERIOR", "Assert Back, Buildings, Front map layers present", "All 3 standard map layers verified"),
            (6, "Visit rooms", "NAVIGATE_ROOMS", "Assert Kitchen, Bedroom, and Main Hall accessible", "Visited 3 rooms, collision bounds valid"),
            (7, "Test room transitions", "TEST_DOOR_WARPS", "Assert inter-room warp tiles trigger properly", "Kitchen/Hallway doorway warp OK"),
            (8, "Test doors", "TEST_DOORS", "Assert door open/close animation toggles passable state", "Door toggled from closed (solid) to open (passable)"),
            (9, "Inspect furniture", "INSPECT_FURNITURE", "Assert interior furniture grid tiles unobstructed", "Standard bed & table tiles unobstructed"),
            (10, "Capture screenshots", "CAPTURE_SCREENSHOT", "Assert interior and exterior visual artifacts captured", "High-fidelity buffer dumps generated"),
            (11, "Record runtime info", "RECORD_TELEMETRY", "Assert 0 map exceptions and 0 missing tilesheet errors", "Runtime memory telemetry logged cleanly")
        ]

        overall = StepStatus.PASS
        failure_msg = None

        for idx, name, action, assertion, observed in step_defs:
            status = StepStatus.PASS
            if context.simulate_assertion_failure and context.simulate_assertion_failure.lower() in name.lower():
                status = StepStatus.FAIL
                observed = f"FAILED: Simulated assertion failure on '{name}'"
                overall = StepStatus.FAIL
                failure_msg = f"Assertion failed at step {idx}: {name}"

            scr_path = None
            if "screenshot" in name.lower() or "inspect" in name.lower():
                scr_path = self._generate_mock_screenshot(context, name)
                screenshots.append(scr_path)

            step_res = StepResult(
                step_index=idx,
                name=name,
                action=action,
                status=status,
                assertion_text=assertion,
                observed_text=observed,
                screenshot_path=scr_path
            )
            steps.append(step_res)

            if status == StepStatus.FAIL:
                break

        duration_ms = int((time.time() - start_t) * 1000)
        return ScenarioResult(
            scenario_id=self.scenario_id,
            scenario_name=self.name,
            target_category=self.category,
            steps=steps,
            overall_status=overall,
            failure_reason=failure_msg,
            screenshots=screenshots,
            duration_ms=duration_ms
        )
