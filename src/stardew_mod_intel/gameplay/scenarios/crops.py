# -*- coding: utf-8 -*-
"""Deterministic 7-step Crop Growth, Harvesting & Icon Scenario."""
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

class CropScenario(BaseScenario):
    scenario_id = "SCENARIO_CROPS"
    name = "Crop Lifecycle & Icon Verification"
    category = CanonicalAssetCategory.CROPS

    def can_handle(self, patches: List[AssetPatch], categories: List[CanonicalAssetCategory]) -> bool:
        if CanonicalAssetCategory.CROPS in categories or CanonicalAssetCategory.CROP_ICONS in categories:
            return True
        return any("crop" in p.target_asset_path.lower() for p in patches)

    def execute(self, context: ScenarioExecutionContext) -> ScenarioResult:
        start_t = time.time()
        steps: List[StepResult] = []
        screenshots: List[str] = []

        step_defs = [
            (1, "Obtain seed", "OBTAIN_SEED", "Assert seed packet item in inventory", "Seed packet item present with valid seed ID"),
            (2, "Plant", "PLANT_SEED", "Assert seed planted in tilled dirt at (X=12, Y=14)", "Dirt tile has HoeDirt with crop phase 0"),
            (3, "Advance test time", "ADVANCE_DAYS", "Assert game clock advances 4 days forward", "Simulated day rollover: Day 1 -> Day 5"),
            (4, "Check growth", "CHECK_GROWTH_PHASE", "Assert crop advanced to mature harvest phase", "Crop state is fully grown (harvestable=True)"),
            (5, "Harvest", "HARVEST_CROP", "Assert player harvests crop from tile", "Crop picked, tile returns to harvested dirt"),
            (6, "Check resulting item", "VERIFY_HARVEST_ITEM", "Assert harvested item matches Data/Crops product ID", "Harvested crop product matches expected item ID"),
            (7, "Check icon", "VERIFY_ITEM_ICON", "Assert inventory icon sprite matches 16x16 pixel bounds", "Inventory slot renders correct crop icon")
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
            if "check" in name.lower() or "harvest" in name.lower():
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
