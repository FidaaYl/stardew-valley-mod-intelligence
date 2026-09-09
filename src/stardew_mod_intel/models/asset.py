# -*- coding: utf-8 -*-
"""Domain models representing game assets, patch operations, and provenance layers."""
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from stardew_mod_intel.models.common import BoundingBox

class PatchOperationType(str, Enum):
    LOAD = "Load"
    EDIT_IMAGE = "EditImage"
    EDIT_DATA = "EditData"
    INCLUDE = "Include"
    PATCH = "Patch"
    TEXT_OPERATIONS = "TextOperations"

class AssetType(str, Enum):
    TEXTURE = "TEXTURE"
    DATA_DICTIONARY = "DATA_DICTIONARY"
    MAP = "MAP"
    AUDIO = "AUDIO"
    UNKNOWN = "UNKNOWN"

@dataclass
class GameAsset:
    asset_id: Optional[int]
    asset_path: str                            # Canonical path (e.g. Maps/FarmHouse, Data/Crops)
    asset_type: AssetType
    vanilla_baseline_hash: Optional[str] = None
    dimensions: Optional[str] = None           # e.g. 512x512

@dataclass
class PatchAction:
    patch_id: Optional[int]
    mod_unique_id: str
    target_asset_path: str
    operation: PatchOperationType
    priority: int = 100
    target_area: Optional[BoundingBox] = None
    data_key: Optional[str] = None
    conditions: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ProvenanceLayer:
    layer_order: int
    mod_unique_id: str
    patch: PatchAction
    resulting_hash: Optional[str] = None
    is_destructive_override: bool = False

@dataclass
class AssetProvenanceChain:
    asset_path: str
    base_asset: GameAsset
    layers: List[ProvenanceLayer] = field(default_factory=list)
    composite_state_hash: Optional[str] = None
