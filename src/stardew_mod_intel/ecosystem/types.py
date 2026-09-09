# -*- coding: utf-8 -*-
"""Domain models and data structures for Large Modpack and Expansion Analysis."""
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any

class ExpansionSubsystem(str, Enum):
    MAPS = "MAPS"
    NPCS = "NPCS"
    EVENTS = "EVENTS"
    DIALOGUE = "DIALOGUE"
    LOCATIONS = "LOCATIONS"
    ITEMS = "ITEMS"
    CROPS = "CROPS"
    BUILDINGS = "BUILDINGS"
    SHOPS = "SHOPS"
    UI = "UI"
    GAME_DATA = "GAME_DATA"
    FRAMEWORKS = "FRAMEWORKS"

class EcosystemRiskTier(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

@dataclass
class SubsystemOverlap:
    """Specific system overlap between an expansion and a peer mod in the loadout."""
    subsystem: ExpansionSubsystem
    expansion_target: str
    peer_mod_id: str
    peer_target: str
    risk_tier: EcosystemRiskTier
    conflict_type: str
    evidence: str

@dataclass
class RiskBasedTestPlan:
    """Prioritized test plan focusing sandbox testing on high-risk overlapping areas."""
    plan_id: str
    expansion_id: str
    high_risk_scenarios: List[str] = field(default_factory=list)
    medium_risk_scenarios: List[str] = field(default_factory=list)
    low_risk_scenarios: List[str] = field(default_factory=list)

@dataclass
class EcosystemCompatibilityReport:
    """Comprehensive ecosystem-level compatibility audit dossier."""
    report_id: str
    expansion_id: str
    expansion_name: str
    loadout_mod_count: int
    affected_subsystems: Dict[str, int] = field(default_factory=dict)
    coexisting_mods_count: int = 0
    overlapping_mods_count: int = 0
    overlaps: List[SubsystemOverlap] = field(default_factory=list)
    known_incompatibilities: List[str] = field(default_factory=list)
    risk_test_plan: Optional[RiskBasedTestPlan] = None
    test_results_summary: Dict[str, str] = field(default_factory=dict)
    compatibility_index: float = 100.0

    def format_executive_report(self) -> str:
        lines = [
            "=" * 70,
            f"ECOSYSTEM COMPATIBILITY DOSSIER: {self.expansion_name} ({self.expansion_id})",
            "=" * 70,
            f"Total Mods in Loadout:     {self.loadout_mod_count}",
            f"Harmless Coexisting Mods:  {self.coexisting_mods_count} (Clean additions, zero collision)",
            f"Overlapping Systems:       {self.overlapping_mods_count} mods",
            f"Compatibility Index:       {self.compatibility_index:.1f} / 100.0",
            "-" * 70,
            "Expansion Subsystems Affected:"
        ]
        for sub, count in sorted(self.affected_subsystems.items()):
            lines.append(f"  * {sub:<12} : {count} patch(es)")

        if self.known_incompatibilities:
            lines.append("-" * 70)
            lines.append("CRITICAL KNOWN INCOMPATIBILITIES:")
            for inc in self.known_incompatibilities:
                lines.append(f"  [CRITICAL] {inc}")

        if self.overlaps:
            lines.append("-" * 70)
            lines.append(f"Identified {len(self.overlaps)} Subsystem Overlap(s):")
            for ov in self.overlaps[:8]:
                lines.append(f"  [{ov.risk_tier.value}] {ov.subsystem.value:<10} | {ov.peer_mod_id} -> {ov.expansion_target} ({ov.conflict_type})")
            if len(self.overlaps) > 8:
                lines.append(f"  ... and {len(self.overlaps) - 8} more overlaps")

        if self.risk_test_plan:
            lines.append("-" * 70)
            lines.append("Prioritized Risk Sandbox Test Plan:")
            lines.append(f"  * High Risk Scenarios:   {len(self.risk_test_plan.high_risk_scenarios)}")
            lines.append(f"  * Medium Risk Scenarios: {len(self.risk_test_plan.medium_risk_scenarios)}")
            lines.append(f"  * Low Risk Scenarios:    {len(self.risk_test_plan.low_risk_scenarios)}")

        if self.test_results_summary:
            lines.append("-" * 70)
            lines.append("Sandbox Test Verification Outcomes:")
            for sc_name, outcome in self.test_results_summary.items():
                lines.append(f"  * {sc_name:<30}: {outcome}")

        lines.append("=" * 70)
        return "\n".join(lines)
