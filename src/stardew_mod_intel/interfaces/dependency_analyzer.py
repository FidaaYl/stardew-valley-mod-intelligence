# -*- coding: utf-8 -*-
"""Interface for dependency graph resolution and load ordering."""
from abc import ABC, abstractmethod
from typing import List
from stardew_mod_intel.models.mod import ModManifest
from stardew_mod_intel.models.dependency import TopologicalLoadOrder

class IDependencyAnalyzer(ABC):
    """Contract for resolving dependency DAGs and detecting circular loops."""
    @abstractmethod
    def resolve_dependencies(self, manifests: List[ModManifest]) -> TopologicalLoadOrder:
        """Compute topological load order and check for circular dependency cycles."""
        raise NotImplementedError("IDependencyAnalyzer.resolve_dependencies() must be implemented in Phase 2.")
