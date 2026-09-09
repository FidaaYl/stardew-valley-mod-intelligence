# -*- coding: utf-8 -*-
"""Domain models representing structured evidence and confidence scoring.
CRITICAL MANDATE: Never claim 100% compatibility.
"""
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from stardew_mod_intel.models.common import EpistemicStatus
from stardew_mod_intel.models.testing import TestLevel
from stardew_mod_intel.core.errors import ValidationError

MAX_COMPATIBILITY_CONFIDENCE = 0.98  # Hard cap: Never claim 100% compatibility

@dataclass(frozen=True)
class ConfidenceScore:
    """Calibrated confidence score constrained to [0.0, 0.98]."""
    value: float
    rationale: str = ""

    def __post_init__(self):
        if not (0.0 <= self.value <= 1.0):
            raise ValidationError(f"Confidence must be between 0.0 and 1.0, got {self.value}")
        if self.value > MAX_COMPATIBILITY_CONFIDENCE:
            object.__setattr__(self, "value", MAX_COMPATIBILITY_CONFIDENCE)

    @classmethod
    def calculate_compatibility(cls, passed_levels: List[TestLevel]) -> "ConfidenceScore":
        """Calculate quantitative confidence based on completed testing pyramid levels."""
        weights = {
            TestLevel.LEVEL_1_STATIC: 0.10,
            TestLevel.LEVEL_2_DEPENDENCY: 0.15,
            TestLevel.LEVEL_3_ASSET: 0.15,
            TestLevel.LEVEL_4_CONFLICT: 0.15,
            TestLevel.LEVEL_5_CONFIGURATION: 0.10,
            TestLevel.LEVEL_6_RUNTIME: 0.15,
            TestLevel.LEVEL_7_GAMEPLAY: 0.10,
            TestLevel.LEVEL_8_VISUAL: 0.08,
            TestLevel.LEVEL_9_ISOLATION: 0.05,
        }
        score = sum(weights.get(lvl, 0.0) for lvl in passed_levels)
        capped = min(score, MAX_COMPATIBILITY_CONFIDENCE)
        rationale = f"Evaluated across {len(passed_levels)} testing tiers (Capped at max {MAX_COMPATIBILITY_CONFIDENCE})."
        return cls(value=round(capped, 2), rationale=rationale)

@dataclass
class EvidenceRecord:
    """Structured, verifiable diagnostic evidence entry."""
    evidence_id: str                           # EVD-YYYY-XXXX
    source: str                                # Subsystem identifier
    observation: str                           # Factual observation
    test_level: TestLevel
    status: EpistemicStatus
    confidence: ConfidenceScore
    affected_mods: List[str] = field(default_factory=list)
    affected_asset: Optional[str] = None
    evidence_data: Dict[str, Any] = field(default_factory=dict)
    screenshot_path: Optional[str] = None
    created_at: Optional[str] = None
