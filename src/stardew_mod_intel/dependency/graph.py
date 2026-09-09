# -*- coding: utf-8 -*-
"""Dependency Directed Acyclic Graph (DAG) with Kahn's sort and cycle detection."""
from typing import Dict, List, Set, Optional, Tuple
from collections import deque
from stardew_mod_intel.models.mod import ModManifest
from stardew_mod_intel.models.common import Semver
from stardew_mod_intel.models.dependency import DependencyRequirement, TopologicalLoadOrder
from stardew_mod_intel.dependency.version_constraint import VersionConstraint
from stardew_mod_intel.dependency.compatibility_rules import get_rule_registry
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("dependency.graph")

class DependencyGraph:
    """Directed Acyclic Graph representing mod prerequisites and load order."""

    def __init__(self):
        self._manifests: Dict[str, ModManifest] = {}          # unique_id.lower() -> ModManifest
        self._forward_edges: Dict[str, List[DependencyRequirement]] = {}  # source -> list of targets
        self._reverse_edges: Dict[str, List[DependencyRequirement]] = {}  # target -> list of sources
        self._incompatibilities: Dict[str, Set[str]] = {}     # source -> set of incompatible target IDs

    def add_mod(self, manifest: ModManifest, dependencies: Optional[List[DependencyRequirement]] = None) -> None:
        """Register a mod into the dependency graph."""
        uid = manifest.unique_id.lower()
        self._manifests[uid] = manifest
        if uid not in self._forward_edges:
            self._forward_edges[uid] = []
        if uid not in self._reverse_edges:
            self._reverse_edges[uid] = []
        if uid not in self._incompatibilities:
            self._incompatibilities[uid] = set()

        # If mod has ContentPackFor, add implicit required dependency
        if manifest.content_pack_for:
            req = DependencyRequirement(
                source_mod_unique_id=manifest.unique_id,
                target_mod_unique_id=manifest.content_pack_for,
                is_required=True
            )
            self.add_dependency(req)

        # Add declared dependencies
        for dep in (dependencies or []):
            self.add_dependency(dep)

    def add_dependency(self, req: DependencyRequirement) -> None:
        """Add a directed dependency edge."""
        src = req.source_mod_unique_id.lower()
        tgt = req.target_mod_unique_id.lower()

        if src not in self._forward_edges:
            self._forward_edges[src] = []
        if tgt not in self._reverse_edges:
            self._reverse_edges[tgt] = []

        if req.is_incompatible:
            if src not in self._incompatibilities:
                self._incompatibilities[src] = set()
            self._incompatibilities[src].add(tgt)
        else:
            self._forward_edges[src].append(req)
            self._reverse_edges[tgt].append(req)

    # -------------------------------------------------------------------------
    # Core Queries Answering the 5 Fundamental Questions
    # -------------------------------------------------------------------------

    def get_dependencies(
        self, 
        unique_id: str, 
        transitive: bool = True, 
        include_optional: bool = False
    ) -> List[DependencyRequirement]:
        """Question 1: 'What does this mod require?'"""
        uid = unique_id.lower()
        visited: Set[str] = set()
        results: List[DependencyRequirement] = []
        queue = deque([uid])

        while queue:
            curr = queue.popleft()
            for req in self._forward_edges.get(curr, []):
                if not include_optional and not req.is_required:
                    continue
                tgt = req.target_mod_unique_id.lower()
                if tgt not in visited:
                    visited.add(tgt)
                    results.append(req)
                    if transitive:
                        queue.append(tgt)
        return results

    def get_dependents(self, unique_id: str, transitive: bool = True) -> List[str]:
        """Question 2: 'What requires this mod?'"""
        uid = unique_id.lower()
        visited: Set[str] = set()
        queue = deque([uid])

        while queue:
            curr = queue.popleft()
            for req in self._reverse_edges.get(curr, []):
                if not req.is_required:
                    continue
                src = req.source_mod_unique_id.lower()
                if src not in visited:
                    visited.add(src)
                    if transitive:
                        queue.append(src)
        return sorted(list(visited))

    def find_missing_dependencies(self) -> List[Dict[str, any]]:
        """Question 3: 'Is anything missing?'"""
        missing = []
        for src, reqs in self._forward_edges.items():
            for req in reqs:
                if req.is_required:
                    tgt = req.target_mod_unique_id.lower()
                    if tgt not in self._manifests:
                        src_manifest = self._manifests.get(src)
                        missing.append({
                            "source_mod_id": src_manifest.unique_id if src_manifest else src,
                            "missing_target_id": req.target_mod_unique_id,
                            "version_constraint": req.version_constraint,
                            "is_required": True
                        })
        return missing

    def check_version_compatibility(
        self, 
        target_game_version: Semver, 
        target_smapi_version: Semver
    ) -> List[Dict[str, any]]:
        """Question 4: 'Are versions compatible?'"""
        issues = []
        rule_registry = get_rule_registry()

        for uid, manifest in self._manifests.items():
            # 1. Check mod vs Game Version
            if manifest.minimum_game_version and manifest.minimum_game_version > target_game_version:
                issues.append({
                    "mod_id": manifest.unique_id,
                    "issue_type": "INCOMPATIBLE_GAME_VERSION",
                    "detail": f"Mod requires Stardew Valley >= {manifest.minimum_game_version}, but target is {target_game_version}"
                })

            # 2. Check mod vs SMAPI Version
            if manifest.minimum_api_version and manifest.minimum_api_version > target_smapi_version:
                issues.append({
                    "mod_id": manifest.unique_id,
                    "issue_type": "INCOMPATIBLE_SMAPI_VERSION",
                    "detail": f"Mod requires SMAPI >= {manifest.minimum_api_version}, but target is {target_smapi_version}"
                })

            # 3. Check for obsolete frameworks (e.g. PyTK in 1.6+)
            dep_rule = rule_registry.check_deprecation(manifest.unique_id, target_game_version)
            if dep_rule:
                issues.append({
                    "mod_id": manifest.unique_id,
                    "issue_type": "FATAL_FRAMEWORK_OBSOLETE" if dep_rule.fatal else "FRAMEWORK_DEPRECATED",
                    "detail": dep_rule.recommendation
                })

            # 4. Check inter-mod version constraints
            for req in self._forward_edges.get(uid, []):
                tgt_uid = req.target_mod_unique_id.lower()
                target_manifest = self._manifests.get(tgt_uid)
                if target_manifest and req.version_constraint:
                    constraint = VersionConstraint(req.version_constraint)
                    if not constraint.is_satisfied_by(target_manifest.version):
                        issues.append({
                            "mod_id": manifest.unique_id,
                            "issue_type": "VERSION_CONSTRAINT_MISMATCH",
                            "detail": f"Requires '{target_manifest.unique_id}' ({req.version_constraint}), but installed version is {target_manifest.version}"
                        })
        return issues

    def find_conflicts(self) -> List[Dict[str, any]]:
        """Question 5: 'Could two installed versions conflict?'"""
        conflicts = []
        # Check mutual or declared incompatibilities
        for src, incomp_set in self._incompatibilities.items():
            for tgt in incomp_set:
                if tgt in self._manifests:
                    conflicts.append({
                        "primary_mod": self._manifests[src].unique_id,
                        "conflicting_mod": self._manifests[tgt].unique_id,
                        "conflict_type": "DECLARED_INCOMPATIBILITY",
                        "detail": f"Mod '{self._manifests[src].unique_id}' explicitly declares '{self._manifests[tgt].unique_id}' as incompatible."
                    })
        return conflicts

    # -------------------------------------------------------------------------
    # Topological Sorting & Cycle Detection (Kahn's Algorithm)
    # -------------------------------------------------------------------------

    def compute_topological_order(self) -> TopologicalLoadOrder:
        """Compute topological load order using Kahn's algorithm."""
        all_nodes = set(self._manifests.keys())
        # Add any targets mentioned in edges even if not in manifests
        for src, reqs in self._forward_edges.items():
            all_nodes.add(src)
            for r in reqs:
                if r.is_required:
                    all_nodes.add(r.target_mod_unique_id.lower())

        # In Kahn's algorithm for load ordering:
        # If A requires B, B must load before A.
        # So edge direction for load order is: Dependency (B) -> Dependant (A).
        in_degree: Dict[str, int] = {node: 0 for node in all_nodes}
        adj_load: Dict[str, List[str]] = {node: [] for node in all_nodes}

        for src, reqs in self._forward_edges.items():
            for r in reqs:
                if r.is_required:
                    dep = r.target_mod_unique_id.lower()
                    adj_load[dep].append(src)
                    in_degree[src] += 1

        queue = deque([node for node, deg in in_degree.items() if deg == 0])
        ordered: List[str] = []

        while queue:
            curr = queue.popleft()
            ordered.append(curr)
            for dependant in adj_load.get(curr, []):
                in_degree[dependant] -= 1
                if in_degree[dependant] == 0:
                    queue.append(dependant)

        # Check for cycles
        if len(ordered) < len(all_nodes):
            cycle_members = [node for node, deg in in_degree.items() if deg > 0]
            logger.warning(f"Circular dependency cycle detected involving: {cycle_members}")
            return TopologicalLoadOrder(
                ordered_unique_ids=ordered,
                has_cycle=True,
                cycle_members=cycle_members
            )

        # Map back to original display casing
        cased_order = [
            self._manifests[uid].unique_id if uid in self._manifests else uid
            for uid in ordered
        ]
        return TopologicalLoadOrder(ordered_unique_ids=cased_order, has_cycle=False)
