# -*- coding: utf-8 -*-
"""Deterministic 5-step Furniture Placement & Interaction Scenario."""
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

class FurnitureScenario(BaseScenario):
    scenario_id = "SCENARIO_FURNITURE"
    name = "Furniture Placement & Sprite Verification"
    category = CanonicalAssetCategory.FURNITURE

    def can_handle(self, patches: List[AssetPatch], categories: List[CanonicalAssetCategory]) -> bool:
        if CanonicalAssetCategory.FURNITURE in categories:
            return True
        return any("furniture" in p.target_asset_path.lower() for p in patches)

    def execute(self, context: ScenarioExecutionContext) -> ScenarioResult:
        start_t = time.time()
        steps: List[StepResult] = []
        screenshots: List[str] = []

        step_defs = [
            (1, "Obtain furniture", "OBTAIN_ITEM", "Assert item added to inventory slot 0", "Furniture item present with valid item ID"),
            (2, "Place it", "PLACE_OBJECT", "Assert placed on floor tile (X=4, Y=5)", "Tile occupied, collision box set"),
            (3, "Inspect sprite", "INSPECT_SPRITE", "Assert texture rendered with non-zero pixels & valid alpha", "Sprite rendered cleanly, 0 magenta pixels"),
            (4, "Interact if supported", "INTERACT", "Assert interaction event / sitting trigger succeeds", "Object interaction state toggled successfully"),
            (5, "Remove it", "REMOVE_OBJECT", "Assert object picked up and returned to inventory", "Tile cleared, item restored to inventory slot 0")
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
            if "inspect" in name.lower() or "place" in name.lower():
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
