# -*- coding: utf-8 -*-
"""Domain models for automated conflict isolation and bisection testing."""
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict, Any

from stardew_mod_intel.models.evidence import ConfidenceScore

@dataclass
class IsolationTarget:
    """User-reported issue and affected subsystem target."""
    reported_problem: str
    affected_target: str
    category: Optional[str] = None

@dataclass
class BisectionStep:
    """Record of an intermediate candidate subset test during bisection."""
    step_number: int
    active_mod_count: int
    mod_ids: List[str]
    status: str  # PASS or FAIL
    notes: str = ""

@dataclass
class CombinationTestResult:
    """Outcome of an isolated combination matrix test."""
    mod_pair: Tuple[str, ...]
    status: str  # PASS, VISUAL_FAILURE, RUNTIME_FAILURE
    details: str = ""

@dataclass
class IsolationReport:
    """Comprehensive investigation report detailing root cause interaction."""
    report_id: str
    target_problem: str
    initial_count: int
    pruned_count: int
    bisection_steps: List[BisectionStep] = field(default_factory=list)
    combination_results: List[CombinationTestResult] = field(default_factory=list)
    isolated_culprit_mods: List[str] = field(default_factory=list)
    affected_target: str = ""
    evidence_summary: str = ""
    confidence: Optional[ConfidenceScore] = None
    recommended_remediation: str = ""

    def format_executive_report(self) -> str:
        """Render the exact structured report requested by user."""
        culprit_str = " + ".join(self.isolated_culprit_mods) if self.isolated_culprit_mods else "Inconclusive"
        conf_pct = f"{int(self.confidence.value * 100)}%" if self.confidence else "Unknown"

        lines = [
            "Likely interaction:",
            culprit_str,
            "",
            "Affected:",
            self.affected_target,
            "",
            "Evidence:",
            self.evidence_summary,
            "",
            "Confidence:",
            conf_pct
        ]
        return "\n".join(lines)
