# -*- coding: utf-8 -*-
"""Domain models representing detected conflicts, severities, and resolutions."""
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List

class ConflictSeverity(str, Enum):
    BLOCKING = "BLOCKING"                      # Guaranteed launch/runtime crash
    FUNCTIONAL_IMPACT = "FUNCTIONAL_IMPACT"    # Broken gameplay mechanics / doors
    VISUAL_GLITCH = "VISUAL_GLITCH"            # Missing textures, seam bleed, voids
    COSMETIC_OVERRIDE = "COSMETIC_OVERRIDE"    # Silent texture overwriting
    BENIGN_DUPLICATION = "BENIGN_DUPLICATION"  # Harmless duplicate keys

class ConflictType(str, Enum):
    EXCLUSIVE_LOAD_COLLISION = "EXCLUSIVE_LOAD_COLLISION"
    SPRITE_BOUNDS_OVERLAP = "SPRITE_BOUNDS_OVERLAP"
    DATA_KEY_COLLISION = "DATA_KEY_COLLISION"
    MAP_TILE_WARP_COLLISION = "MAP_TILE_WARP_COLLISION"
    NPC_PATHING_OBSTRUCTION = "NPC_PATHING_OBSTRUCTION"
    CONFIG_CONTRADICTION = "CONFIG_CONTRADICTION"
    HARD_DEPENDENCY_INCOMPATIBLE = "HARD_DEPENDENCY_INCOMPATIBLE"
    DUPLICATE_UNIQUE_ID = "DUPLICATE_UNIQUE_ID"

@dataclass
class ConflictRecord:
    conflict_id: Optional[int]
    severity: ConflictSeverity
    conflict_type: ConflictType
    primary_mod_unique_id: str
    conflicting_mod_unique_id: str
    affected_asset: Optional[str]
    details: Dict[str, Any]
    evidence_ids: List[str] = field(default_factory=list)
    resolution_options: List[str] = field(default_factory=list)
    is_resolved: bool = False
