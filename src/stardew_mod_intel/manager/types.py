# -*- coding: utf-8 -*-
"""Domain models and execution structures for the Unified Mod Manager Pipeline."""
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

from stardew_mod_intel.models.evidence import ConfidenceScore

class PipelineStage(str, Enum):
    ADD_MOD = "ADD_MOD"
    SCAN = "SCAN"
    ANALYZE = "ANALYZE"
    DEPENDENCIES = "DEPENDENCIES"
    ASSETS = "ASSETS"
    CONFLICTS = "CONFLICTS"
    CONFIGURATION = "CONFIGURATION"
    INSTALLATION_PLAN = "INSTALLATION_PLAN"
    USER_APPROVAL = "USER_APPROVAL"
    BACKUP = "BACKUP"
    SANDBOX_TEST = "SANDBOX_TEST"
    RUNTIME_TEST = "RUNTIME_TEST"
    GAMEPLAY_TEST = "GAMEPLAY_TEST"
    VISUAL_TEST = "VISUAL_TEST"
    RESULT = "RESULT"
    INSTALL_OR_ROLLBACK = "INSTALL_OR_ROLLBACK"

@dataclass
class StageOutcome:
    """Outcome of an individual stage in the 15-stage workflow pipeline."""
    stage: PipelineStage
    status: str  # PASS, FAIL, WARNING, SKIPPED, HELD
    details: str = ""
    duration_ms: int = 0

@dataclass
class PipelineRunResult:
    """Comprehensive outcome of the end-to-end mod evaluation and installation workflow."""
    run_id: str
    candidate_mod_id: str
    stages: List[StageOutcome] = field(default_factory=list)
    overall_status: str = "READY_TO_INSTALL"  # READY_TO_INSTALL, BLOCKED, INSTALLED, ROLLED_BACK
    composite_health_score: float = 100.0     # 0.0 to 100.0
    confidence: Optional[ConfidenceScore] = None
    uncertainty_disclosure: str = ""
    action_taken: str = "HELD_FOR_USER_APPROVAL"

    def format_executive_card(self) -> str:
        conf_pct = f"{int(self.confidence.value * 100)}%" if self.confidence else "Unknown"
        lines = [
            "=" * 70,
            f"MOD MANAGER END-TO-END PIPELINE AUDIT DOSSIER",
            "=" * 70,
            f"Candidate Mod:       {self.candidate_mod_id}",
            f"Overall Status:      {self.overall_status}",
            f"Action Taken:        {self.action_taken}",
            f"Health Score:        {self.composite_health_score:.1f} / 100.0",
            f"Calibrated Conf.:    {conf_pct} (Capped at 95% maximum)",
            "-" * 70,
            "15-Stage Workflow Audit Trail:"
        ]
        for s in self.stages:
            lines.append(f"  [{s.status:<7}] {s.stage.value:<20} : {s.details}")

        lines.append("-" * 70)
        lines.append("Epistemic Uncertainty Disclosure:")
        lines.append(f"  {self.uncertainty_disclosure}")
        lines.append("=" * 70)
        return "\n".join(lines)
