# -*- coding: utf-8 -*-
"""Comprehensive conflict taxonomy, user postures, and structured conflict records."""
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from stardew_mod_intel.models.evidence import EvidenceRecord, ConfidenceScore

class ConflictType(str, Enum):
    """10 distinct conflict classifications."""
    HARD_CONFLICT = "HARD_CONFLICT"                     # Mods cannot coexist (exclusive Load, circular loop, incompatible)
    OVERRIDE = "OVERRIDE"                               # One mod replaces another or replaces vanilla
    POTENTIAL_CONFLICT = "POTENTIAL_CONFLICT"           # Overlap detected but incompatibility unproven
    VISUAL_CONFLICT = "VISUAL_CONFLICT"                 # Sprite bounding box overlap, seam bleed, UI clash
    DATA_CONFLICT = "DATA_CONFLICT"                     # Colliding dictionary keys or fields
    MAP_CONFLICT = "MAP_CONFLICT"                       # Conflicting map modifications on same layout
    UI_CONFLICT = "UI_CONFLICT"                         # Conflicting UI textures / menus
    CONFIGURATION_CONFLICT = "CONFIGURATION_CONFLICT"   # Contradictory settings
    DEPENDENCY_CONFLICT = "DEPENDENCY_CONFLICT"         # Missing prerequisites or version mismatch
    REDUNDANCY = "REDUNDANCY"                           # Duplicate identical asset modifications

class ConflictSeverity(str, Enum):
    """Severity impact tiers."""
    BLOCKING = "BLOCKING"                      # Immediate crash or unplayable state
    FUNCTIONAL_IMPACT = "FUNCTIONAL_IMPACT"    # Broken doors, missing crops, corrupt events
    VISUAL_GLITCH = "VISUAL_GLITCH"            # Glitched sprite rendering or misplaced textures
    COSMETIC_OVERRIDE = "COSMETIC_OVERRIDE"    # Silent texture/data overwrite
    BENIGN_DUPLICATION = "BENIGN_DUPLICATION"  # Harmless duplicate entries

class VanillaPreferencePosture(str, Enum):
    """User posture regarding vanilla asset replacement."""
    STRICT_VANILLA = "STRICT_VANILLA"                   # Vanilla assets must never be replaced
    INTENTIONAL_OVERRIDE = "INTENTIONAL_OVERRIDE"       # Vanilla replacement is actively desired
    BALANCED = "BALANCED"                               # Overlays are allowed, destructive replacements warned

@dataclass
class DetailedConflictRecord:
    """Structured, evidence-grounded conflict diagnostic report."""
    conflict_id: str
    conflict_type: ConflictType
    severity: ConflictSeverity
    involved_mods: List[str]
    affected_asset_or_system: str
    evidence: EvidenceRecord
    confidence: ConfidenceScore
    explanation: str
    possible_solutions: List[str] = field(default_factory=list)
    is_vanilla_violation: bool = False
