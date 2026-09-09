# -*- coding: utf-8 -*-
"""Comprehensive Multi-Tier Conflict Engine implementing IConflictAnalyzer."""
from typing import List, Dict, Optional, Set, Any
from stardew_mod_intel.interfaces.conflict_analyzer import IConflictAnalyzer
from stardew_mod_intel.conflict.types import (
    ConflictType, 
    ConflictSeverity, 
    VanillaPreferencePosture, 
    DetailedConflictRecord
)
from stardew_mod_intel.conflict.solutions import ConflictSolutionGenerator
from stardew_mod_intel.asset.graph import AssetGraph
from stardew_mod_intel.asset.operations import AssetOperationType, CanonicalAssetCategory
from stardew_mod_intel.dependency.graph import DependencyGraph
from stardew_mod_intel.models.evidence import EvidenceRecord, ConfidenceScore, EpistemicStatus
from stardew_mod_intel.models.testing import TestLevel
from stardew_mod_intel.models.conflict import ConflictRecord
from stardew_mod_intel.models.asset import AssetProvenanceChain
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("conflict.engine")

class ConflictEngine(IConflictAnalyzer):
    """Synthesizes Asset Graph, Dependency Graph, and User Postures to detect all conflict tiers."""

    def __init__(self, posture: VanillaPreferencePosture = VanillaPreferencePosture.BALANCED):
        self.posture = posture

    def detect_conflicts(self, provenance_chain: AssetProvenanceChain) -> List[ConflictRecord]:
        """Interface compliance method mapping AssetProvenanceChain into basic ConflictRecords."""
        detailed = self.evaluate_provenance_chain(provenance_chain)
        records = []
        for d in detailed:
            rec = ConflictRecord(
                conflict_id=None,
                severity=d.severity,
                conflict_type=d.conflict_type.value,
                primary_mod_unique_id=d.involved_mods[0] if d.involved_mods else "Unknown",
                conflicting_mod_unique_id=d.involved_mods[1] if len(d.involved_mods) > 1 else "Vanilla",
                affected_asset=d.affected_asset_or_system,
                details={"explanation": d.explanation, "solutions": d.possible_solutions},
                evidence_ids=[d.evidence.evidence_id],
                resolution_options=d.possible_solutions
            )
            records.append(rec)
        return records

    def analyze_mod_collection(
        self,
        asset_graph: AssetGraph,
        dependency_graph: Optional[DependencyGraph] = None,
        config_settings: Optional[Dict[str, Dict[str, Any]]] = None
    ) -> List[DetailedConflictRecord]:
        """Complete holistic scan detecting all 10 conflict types across the entire mod collection."""
        all_conflicts: List[DetailedConflictRecord] = []
        conflict_counter = 1

        # ---------------------------------------------------------------------
        # 1. Dependency, Cycle, & Obsolete Framework Conflicts
        # ---------------------------------------------------------------------
        if dependency_graph:
            # Missing dependencies
            missing = dependency_graph.find_missing_dependencies()
            for m in missing:
                ev = EvidenceRecord(
                    evidence_id=f"EVD-DEP-{conflict_counter:04d}",
                    source="dependency_graph",
                    observation=f"Missing required dependency '{m['missing_target_id']}' needed by '{m['source_mod_id']}'.",
                    test_level=TestLevel.LEVEL_2_DEPENDENCY,
                    status=EpistemicStatus.KNOWN,
                    confidence=ConfidenceScore(value=0.98),
                    affected_mods=[m["source_mod_id"]],
                    affected_asset=m["missing_target_id"]
                )
                solutions = ConflictSolutionGenerator.generate_solutions(
                    ConflictType.DEPENDENCY_CONFLICT, 
                    [m["source_mod_id"]], 
                    m["missing_target_id"]
                )
                rec = DetailedConflictRecord(
                    conflict_id=f"CONF-{conflict_counter:04d}",
                    conflict_type=ConflictType.DEPENDENCY_CONFLICT,
                    severity=ConflictSeverity.BLOCKING,
                    involved_mods=[m["source_mod_id"]],
                    affected_asset_or_system=m["missing_target_id"],
                    evidence=ev,
                    confidence=ev.confidence,
                    explanation=f"Mod '{m['source_mod_id']}' requires '{m['missing_target_id']}' which is not installed.",
                    possible_solutions=solutions
                )
                all_conflicts.append(rec)
                conflict_counter += 1

            # Circular loops & hard declared incompatibilities
            incomps = dependency_graph.find_conflicts()
            for inc in incomps:
                mods = [inc["primary_mod"], inc["conflicting_mod"]]
                ev = EvidenceRecord(
                    evidence_id=f"EVD-INCOMP-{conflict_counter:04d}",
                    source="dependency_graph",
                    observation=inc["detail"],
                    test_level=TestLevel.LEVEL_2_DEPENDENCY,
                    status=EpistemicStatus.KNOWN,
                    confidence=ConfidenceScore(value=0.98),
                    affected_mods=mods
                )
                rec = DetailedConflictRecord(
                    conflict_id=f"CONF-{conflict_counter:04d}",
                    conflict_type=ConflictType.HARD_CONFLICT,
                    severity=ConflictSeverity.BLOCKING,
                    involved_mods=mods,
                    affected_asset_or_system="Mod Load Manifest",
                    evidence=ev,
                    confidence=ev.confidence,
                    explanation=inc["detail"],
                    possible_solutions=ConflictSolutionGenerator.generate_solutions(
                        ConflictType.HARD_CONFLICT, mods, "Manifest"
                    )
                )
                all_conflicts.append(rec)
                conflict_counter += 1

        # ---------------------------------------------------------------------
        # 2. Asset Graph Pairwise Semantic Comparison
        # ---------------------------------------------------------------------
        all_mod_ids = list(asset_graph._mod_patches.keys())
        for i in range(len(all_mod_ids)):
            for j in range(i + 1, len(all_mod_ids)):
                mod_a = all_mod_ids[i]
                mod_b = all_mod_ids[j]
                cmp_res = asset_graph.compare_mods(mod_a, mod_b)

                if cmp_res["has_collision"]:
                    for col in cmp_res["collisions"]:
                        asset_p = col["asset_path"]
                        cat = CanonicalAssetCategory.from_asset_path(asset_p)
                        c_type = ConflictType.POTENTIAL_CONFLICT
                        sev = ConflictSeverity.FUNCTIONAL_IMPACT

                        if col["type"] == "EXCLUSIVE_REPLACE_COLLISION":
                            if cat in (CanonicalAssetCategory.MAPS, CanonicalAssetCategory.FARMHOUSE, CanonicalAssetCategory.FARM):
                                c_type = ConflictType.MAP_CONFLICT
                                sev = ConflictSeverity.FUNCTIONAL_IMPACT
                            else:
                                c_type = ConflictType.HARD_CONFLICT
                                sev = ConflictSeverity.BLOCKING
                        elif col["type"] == "DATA_KEY_COLLISION":
                            c_type = ConflictType.DATA_CONFLICT
                            sev = ConflictSeverity.FUNCTIONAL_IMPACT
                        elif col["type"] == "SPRITE_BOUNDS_OVERLAP":
                            if cat == CanonicalAssetCategory.UI:
                                c_type = ConflictType.UI_CONFLICT
                                sev = ConflictSeverity.VISUAL_GLITCH
                            else:
                                c_type = ConflictType.VISUAL_CONFLICT
                                sev = ConflictSeverity.VISUAL_GLITCH

                        ev = EvidenceRecord(
                            evidence_id=f"EVD-COL-{conflict_counter:04d}",
                            source="asset_graph",
                            observation=col["detail"],
                            test_level=TestLevel.LEVEL_4_CONFLICT,
                            status=EpistemicStatus.KNOWN,
                            confidence=ConfidenceScore(value=0.96),
                            affected_mods=[mod_a, mod_b],
                            affected_asset=asset_p
                        )
                        rec = DetailedConflictRecord(
                            conflict_id=f"CONF-{conflict_counter:04d}",
                            conflict_type=c_type,
                            severity=sev,
                            involved_mods=[mod_a, mod_b],
                            affected_asset_or_system=asset_p,
                            evidence=ev,
                            confidence=ev.confidence,
                            explanation=f"Collision on '{asset_p}': {col['detail']}",
                            possible_solutions=ConflictSolutionGenerator.generate_solutions(
                                c_type, [mod_a, mod_b], asset_p
                            )
                        )
                        all_conflicts.append(rec)
                        conflict_counter += 1

        # ---------------------------------------------------------------------
        # 3. Vanilla Override & User Preference Evaluation
        # ---------------------------------------------------------------------
        for asset_path, patches in asset_graph._patches.items():
            for p in patches:
                if p.operation == AssetOperationType.REPLACE:
                    # Check against User Preference Posture
                    is_violation = (self.posture == VanillaPreferencePosture.STRICT_VANILLA)
                    if is_violation:
                        ev = EvidenceRecord(
                            evidence_id=f"EVD-VAN-{conflict_counter:04d}",
                            source="posture_evaluator",
                            observation=f"Mod '{p.mod_unique_id}' replaces vanilla asset '{asset_path}' destructively under STRICT_VANILLA posture.",
                            test_level=TestLevel.LEVEL_4_CONFLICT,
                            status=EpistemicStatus.KNOWN,
                            confidence=ConfidenceScore(value=0.98),
                            affected_mods=[p.mod_unique_id],
                            affected_asset=asset_path
                        )
                        rec = DetailedConflictRecord(
                            conflict_id=f"CONF-{conflict_counter:04d}",
                            conflict_type=ConflictType.OVERRIDE,
                            severity=ConflictSeverity.COSMETIC_OVERRIDE,
                            involved_mods=[p.mod_unique_id],
                            affected_asset_or_system=asset_path,
                            evidence=ev,
                            confidence=ev.confidence,
                            explanation=f"Vanilla preservation posture is STRICT, but '{p.mod_unique_id}' replaces '{asset_path}'.",
                            possible_solutions=ConflictSolutionGenerator.generate_solutions(
                                ConflictType.OVERRIDE, [p.mod_unique_id], asset_path
                            ),
                            is_vanilla_violation=True
                        )
                        all_conflicts.append(rec)
                        conflict_counter += 1

                elif p.operation == AssetOperationType.UNKNOWN:
                    ev = EvidenceRecord(
                        evidence_id=f"EVD-POT-{conflict_counter:04d}",
                        source="analyzer",
                        observation=f"Mod '{p.mod_unique_id}' applies ambiguous or unresolved patch to '{asset_path}'.",
                        test_level=TestLevel.LEVEL_4_CONFLICT,
                        status=EpistemicStatus.UNKNOWN,
                        confidence=ConfidenceScore(value=0.40),
                        affected_mods=[p.mod_unique_id],
                        affected_asset=asset_path
                    )
                    rec = DetailedConflictRecord(
                        conflict_id=f"CONF-{conflict_counter:04d}",
                        conflict_type=ConflictType.POTENTIAL_CONFLICT,
                        severity=ConflictSeverity.FUNCTIONAL_IMPACT,
                        involved_mods=[p.mod_unique_id],
                        affected_asset_or_system=asset_path,
                        evidence=ev,
                        confidence=ev.confidence,
                        explanation=f"Cannot determine exact patch outcome for '{p.mod_unique_id}' on '{asset_path}'.",
                        possible_solutions=ConflictSolutionGenerator.generate_solutions(
                            ConflictType.POTENTIAL_CONFLICT, [p.mod_unique_id], asset_path
                        )
                    )
                    all_conflicts.append(rec)
                    conflict_counter += 1

        # ---------------------------------------------------------------------
        # 4. Configuration Conflicts
        # ---------------------------------------------------------------------
        if config_settings:
            # Example check: mutually exclusive features configured
            for mod_x, settings_x in config_settings.items():
                for mod_y, settings_y in config_settings.items():
                    if mod_x < mod_y:
                        # If both enable mutually conflicting mode
                        if settings_x.get("OverrideToolbar") is True and settings_y.get("OverrideToolbar") is True:
                            ev = EvidenceRecord(
                                evidence_id=f"EVD-CFG-{conflict_counter:04d}",
                                source="config_evaluator",
                                observation=f"Both '{mod_x}' and '{mod_y}' have 'OverrideToolbar: true' enabled.",
                                test_level=TestLevel.LEVEL_5_CONFIGURATION,
                                status=EpistemicStatus.KNOWN,
                                confidence=ConfidenceScore(value=0.98),
                                affected_mods=[mod_x, mod_y]
                            )
                            rec = DetailedConflictRecord(
                                conflict_id=f"CONF-{conflict_counter:04d}",
                                conflict_type=ConflictType.CONFIGURATION_CONFLICT,
                                severity=ConflictSeverity.FUNCTIONAL_IMPACT,
                                involved_mods=[mod_x, mod_y],
                                affected_asset_or_system="config.json (OverrideToolbar)",
                                evidence=ev,
                                confidence=ev.confidence,
                                explanation=f"Contradictory configuration: Both '{mod_x}' and '{mod_y}' are configured to take exclusive control of the Toolbar.",
                                possible_solutions=ConflictSolutionGenerator.generate_solutions(
                                    ConflictType.CONFIGURATION_CONFLICT, [mod_x, mod_y], "config.json"
                                )
                            )
                            all_conflicts.append(rec)
                            conflict_counter += 1

        return all_conflicts

    def evaluate_provenance_chain(self, chain: AssetProvenanceChain) -> List[DetailedConflictRecord]:
        """Evaluate a single AssetProvenanceChain for conflicts."""
        conflicts = []
        if len(chain.layers) <= 1:
            return conflicts

        ownership = chain.determine_final_ownership()
        if ownership.destructive_override_occurred and len(chain.layers) > 1:
            ev = EvidenceRecord(
                evidence_id="EVD-CHAIN-001",
                source="provenance_chain",
                observation=f"Multiple layers on '{chain.asset_path}' include a destructive replacement.",
                test_level=TestLevel.LEVEL_4_CONFLICT,
                status=EpistemicStatus.KNOWN,
                confidence=ConfidenceScore(value=0.95),
                affected_mods=[l.mod_unique_id for l in chain.layers],
                affected_asset=chain.asset_path
            )
            mods = [l.mod_unique_id for l in chain.layers]
            conflicts.append(DetailedConflictRecord(
                conflict_id="CONF-CHAIN-001",
                conflict_type=ConflictType.OVERRIDE,
                severity=ConflictSeverity.COSMETIC_OVERRIDE,
                involved_mods=mods,
                affected_asset_or_system=chain.asset_path,
                evidence=ev,
                confidence=ev.confidence,
                explanation=f"Layered override occurred on '{chain.asset_path}'. Final owner is '{ownership.final_owner_mod_id}'.",
                possible_solutions=ConflictSolutionGenerator.generate_solutions(
                    ConflictType.OVERRIDE, mods, chain.asset_path
                )
            ))
        return conflicts
