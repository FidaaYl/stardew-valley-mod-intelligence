# -*- coding: utf-8 -*-
"""Concrete dependency analyzer implementing IDependencyAnalyzer."""
from typing import List, Dict, Any
from stardew_mod_intel.interfaces.dependency_analyzer import IDependencyAnalyzer
from stardew_mod_intel.models.mod import ModManifest
from stardew_mod_intel.models.common import Semver
from stardew_mod_intel.models.dependency import TopologicalLoadOrder, DependencyRequirement
from stardew_mod_intel.dependency.graph import DependencyGraph
from stardew_mod_intel.core.config import get_config
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("dependency.analyzer")

class DependencyAnalyzer(IDependencyAnalyzer):
    """Constructs dependency graph and evaluates load order and compatibility."""

    def __init__(self, target_game_version: Semver = None, target_smapi_version: Semver = None):
        self.target_game_version = target_game_version or Semver(1, 6, 8)
        self.target_smapi_version = target_smapi_version or Semver(4, 1, 0)

    def resolve_dependencies(self, manifests: List[ModManifest]) -> TopologicalLoadOrder:
        graph = DependencyGraph()
        for m in manifests:
            graph.add_mod(m)
        return graph.compute_topological_order()

    def analyze_collection(self, manifests: List[ModManifest]) -> Dict[str, Any]:
        """Comprehensive analysis of a mod collection returning complete diagnostic state."""
        graph = DependencyGraph()
        for m in manifests:
            graph.add_mod(m)

        load_order = graph.compute_topological_order()
        missing = graph.find_missing_dependencies()
        version_issues = graph.check_version_compatibility(
            self.target_game_version, 
            self.target_smapi_version
        )
        conflicts = graph.find_conflicts()

        return {
            "load_order": load_order.ordered_unique_ids,
            "has_cycle": load_order.has_cycle,
            "cycle_members": load_order.cycle_members,
            "missing_dependencies": missing,
            "version_issues": version_issues,
            "conflicts": conflicts,
            "is_valid": not load_order.has_cycle and len(missing) == 0 and len(conflicts) == 0
        }
