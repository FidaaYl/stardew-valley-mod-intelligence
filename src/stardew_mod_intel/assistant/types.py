# -*- coding: utf-8 -*-
"""Domain models and data structures for the AI Modding Assistant."""
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

from stardew_mod_intel.models.evidence import ConfidenceScore

class EpistemicTruthLevel(str, Enum):
    KNOWN = "KNOWN"          # Directly grounded in verified deterministic evidence
    INFERRED = "INFERRED"    # Derived logically with calibrated confidence
    UNKNOWN = "UNKNOWN"      # Insufficient evidence or uninspected state

@dataclass
class GroundedStatement:
    """A factual statement with explicit epistemic status and evidence citation."""
    text: str
    truth_level: EpistemicTruthLevel
    evidence_citation: Optional[str] = None
    confidence: Optional[ConfidenceScore] = None

@dataclass
class ActionRecommendation:
    """A proposed action that strictly guards against unauthorized destructive operations."""
    action_id: str
    action_type: str  # DISABLE_MOD, RECONFIGURE_SETTING, INSTALL_FRAMEWORK, RUN_TEST
    description: str
    requires_confirmation: bool = True
    is_destructive: bool = False
    suggested_command: Optional[str] = None

@dataclass
class AssistantResponse:
    """Complete response structured for user comprehension and auditability."""
    query: str
    plain_language_answer: str
    grounded_statements: List[GroundedStatement] = field(default_factory=list)
    recommended_actions: List[ActionRecommendation] = field(default_factory=list)

    def format_display(self) -> str:
        lines = [
            "=" * 70,
            f"AI MODDING ASSISTANT: ANSWER & GROUNDED EVIDENCE",
            "=" * 70,
            f"Question: {self.query}",
            "",
            "Answer:",
            self.plain_language_answer,
            "",
            "-" * 70,
            "Grounded Evidence Points:"
        ]
        for idx, stmt in enumerate(self.grounded_statements, 1):
            cite = f" [Evidence: {stmt.evidence_citation}]" if stmt.evidence_citation else ""
            conf = f" (Confidence: {int(stmt.confidence.value * 100)}%)" if stmt.confidence else ""
            lines.append(f"  [{stmt.truth_level.value}] {stmt.text}{cite}{conf}")

        if self.recommended_actions:
            lines.append("-" * 70)
            lines.append("Recommended Actions (Requires Explicit Confirmation):")
            for act in self.recommended_actions:
                destr = " [DESTRUCTIVE ACTION]" if act.is_destructive else " [SAFE]"
                lines.append(f"  * ({act.action_type}){destr}: {act.description}")
                if act.suggested_command:
                    lines.append(f"    Command: {act.suggested_command}")

        lines.append("=" * 70)
        return "\n".join(lines)
