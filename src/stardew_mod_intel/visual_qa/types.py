# -*- coding: utf-8 -*-
"""Visual QA domain models, classification taxonomy, and feedback structures."""
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

from stardew_mod_intel.asset.operations import CanonicalAssetCategory, BoundingBox
from stardew_mod_intel.models.evidence import ConfidenceScore

class VisualStatus(str, Enum):
    EXPECTED = "EXPECTED"
    DETECTED = "DETECTED"
    ANOMALY = "ANOMALY"
    UNKNOWN = "UNKNOWN"

class VisualAnomalyCategory(str, Enum):
    MISSING_TEXTURE = "MISSING_TEXTURE"
    BLANK_REGION = "BLANK_REGION"
    DIMENSION_MISMATCH = "DIMENSION_MISMATCH"
    TILE_CORRUPTION = "TILE_CORRUPTION"
    ABNORMAL_OVERLAP = "ABNORMAL_OVERLAP"
    MISSING_EXPECTED_OBJECT = "MISSING_EXPECTED_OBJECT"
    UNEXPECTED_VANILLA_ASSET = "UNEXPECTED_VANILLA_ASSET"
    SUSPICIOUS_SUBSTITUTION = "SUSPICIOUS_SUBSTITUTION"
    UI_CORRUPTION = "UI_CORRUPTION"

@dataclass
class VisualFinding:
    """Objective visual finding ground in multi-source evidence."""
    finding_id: str
    asset_category: CanonicalAssetCategory
    status: VisualStatus
    anomaly_category: Optional[VisualAnomalyCategory] = None
    description: str = ""
    coordinates: Optional[BoundingBox] = None
    confidence: Optional[ConfidenceScore] = None
    evidence_sources: List[str] = field(default_factory=list)
    screenshot_path: Optional[str] = None

@dataclass
class UserVisualFeedback:
    """Manual user review feedback kept strictly separate from automated telemetry."""
    feedback_id: str
    screenshot_path: str
    user_verdict: str  # LOOKS_CORRECT or THIS_IS_BROKEN
    user_notes: str = ""
    created_at: str = ""
