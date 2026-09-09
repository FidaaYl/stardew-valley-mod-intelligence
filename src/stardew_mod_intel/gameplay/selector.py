# -*- coding: utf-8 -*-
"""Scenario registry and relevance selector matching mods to test scenarios."""
from typing import List, Type
from stardew_mod_intel.gameplay.types import BaseScenario
from stardew_mod_intel.gameplay.scenarios.farmhouse import FarmhouseScenario
from stardew_mod_intel.gameplay.scenarios.furniture import FurnitureScenario
from stardew_mod_intel.gameplay.scenarios.crops import CropScenario
from stardew_mod_intel.gameplay.scenarios.ui import UIScenario
from stardew_mod_intel.asset.operations import CanonicalAssetCategory, AssetPatch

class ScenarioSelector:
    """Selects only relevant scenarios based on what the candidate mod modifies."""

    def __init__(self):
        self._registry: List[BaseScenario] = [
            FarmhouseScenario(),
            FurnitureScenario(),
            CropScenario(),
            UIScenario()
        ]

    def register_scenario(self, scenario: BaseScenario) -> None:
        self._registry.append(scenario)

    def select_relevant_scenarios(
        self, 
        patches: List[AssetPatch], 
        categories: List[CanonicalAssetCategory]
    ) -> List[BaseScenario]:
        """Only generate tests relevant to what the mod actually modifies."""
        matched = []
        for sc in self._registry:
            if sc.can_handle(patches, categories):
                matched.append(sc)
        return matched
