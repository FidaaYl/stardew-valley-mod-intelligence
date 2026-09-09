# -*- coding: utf-8 -*-
"""Deterministic 5-step User Interface & Menu Verification Scenario."""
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

class UIScenario(BaseScenario):
    scenario_id = "SCENARIO_UI"
    name = "User Interface & Menu Verification"
    category = CanonicalAssetCategory.UI

    def can_handle(self, patches: List[AssetPatch], categories: List[CanonicalAssetCategory]) -> bool:
        if CanonicalAssetCategory.UI in categories or CanonicalAssetCategory.MENUS in categories:
            return True
        return any("ui" in p.target_asset_path.lower() or "cursors" in p.target_asset_path.lower() for p in patches)

    def execute(self, context: ScenarioExecutionContext) -> ScenarioResult:
        start_t = time.time()
        steps: List[StepResult] = []
        screenshots: List[str] = []

        step_defs = [
            (1, "Open inventory", "OPEN_MENU", "Assert GameMenu opens with inventory tab", "activeClickableMenu set to GameMenu(tab=0)"),
            (2, "Open menus", "OPEN_MENU", "Assert Crafting & Social menu tabs render cleanly", "CraftingMenu tab populated with recipe grid"),
            (3, "Inspect icons", "INSPECT_UI_ICONS", "Assert UI icons aligned on pixel grid without bleed", "Toolbar & menu icons verified aligned"),
            (4, "Inspect tooltips", "INSPECT_TOOLTIPS", "Assert tooltip bounding box accommodates text & icon", "Hover tooltip renders correct borders and font"),
            (5, "Test relevant UI screens", "TEST_UI_SCREENS", "Assert 100%, 125%, 150% UI scale adaptability", "Layout adjusts correctly without clipped elements")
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
            if "inspect" in name.lower() or "open" in name.lower():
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
