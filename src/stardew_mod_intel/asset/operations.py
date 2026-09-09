# -*- coding: utf-8 -*-
"""Asset operation types, canonical categories, and patch definitions."""
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from stardew_mod_intel.models.common import BoundingBox

class AssetOperationType(str, Enum):
    """Granular asset modification operations."""
    ADD = "ADD"                  # Injecting new key, item, or standalone asset
    REPLACE = "REPLACE"          # Total file or asset replacement (e.g. Load, XNB overwrite)
    PATCH = "PATCH"              # Granular field or record edit in data dictionary
    OVERLAY = "OVERLAY"          # 2D sprite/texture patch over a specific target area
    ALTERNATIVE = "ALTERNATIVE"  # Non-destructive visual variation (AT, Fashion Sense)
    DELETE = "DELETE"            # Explicit removal of vanilla entry or tile
    INJECT = "INJECT"            # Programmatic code/asset injection via C# / Harmony
    RUNTIME = "RUNTIME"          # Dynamically computed asset at runtime
    UNKNOWN = "UNKNOWN"          # Unresolved or ambiguous operation

class CanonicalAssetCategory(str, Enum):
    """26 distinct canonical asset categories."""
    FURNITURE = "furniture"
    CROPS = "crops"
    CROP_ICONS = "crop_icons"
    OBJECT_ICONS = "object_icons"
    SPRITES = "sprites"
    PORTRAITS = "portraits"
    CHARACTERS = "characters"
    CLOTHING = "clothing"
    HAIRSTYLES = "hairstyles"
    BUILDINGS = "buildings"
    FARMHOUSE = "farmhouse"
    FARM = "farm"
    MAPS = "maps"
    TILESHEETS = "tilesheets"
    UI = "ui"
    MENUS = "menus"
    DIALOGUE = "dialogue"
    EVENTS = "events"
    ITEMS = "items"
    WEAPONS = "weapons"
    TOOLS = "tools"
    ANIMALS = "animals"
    NPCS = "npcs"
    AUDIO = "audio"
    SHADERS = "shaders"
    OTHER = "other"

    @classmethod
    def from_asset_path(cls, path: str) -> "CanonicalAssetCategory":
        p = path.replace("\\", "/").lower()
        if "farmhouse" in p:
            return cls.FARMHOUSE
        elif "furniture" in p:
            return cls.FURNITURE
        elif "crop" in p:
            return cls.CROP_ICONS if "icon" in p else cls.CROPS
        elif "springobjects" in p or "data/objects" in p:
            return cls.OBJECT_ICONS
        elif "portraits" in p:
            return cls.PORTRAITS
        elif "characters/farmer/hairstyles" in p or "hair" in p:
            return cls.HAIRSTYLES
        elif "shirts" in p or "pants" in p or "hats" in p or "boots" in p or "clothing" in p:
            return cls.CLOTHING
        elif "characters" in p or "monsters" in p:
            return cls.CHARACTERS
        elif "animals" in p:
            return cls.ANIMALS
        elif "buildings" in p:
            return cls.BUILDINGS
        elif "maps/farm" in p:
            return cls.FARM
        elif "maps" in p:
            return cls.MAPS
        elif "tilesheets" in p:
            return cls.TILESHEETS
        elif "cursors" in p or "looseprites" in p or "mousecursors" in p or "ui" in p:
            return cls.UI
        elif "dialogue" in p:
            return cls.DIALOGUE
        elif "events" in p:
            return cls.EVENTS
        elif "weapons" in p:
            return cls.WEAPONS
        elif "tools" in p:
            return cls.TOOLS
        elif "crafting" in p:
            return cls.ITEMS
        elif p.endswith((".ogg", ".wav", ".xwb", ".xsb")):
            return cls.AUDIO
        elif "shader" in p:
            return cls.SHADERS
        else:
            return cls.OTHER

@dataclass(frozen=True)
class CanonicalAsset:
    """Normalized representation of a canonical game asset."""
    canonical_path: str                 # e.g. 'Data/Furniture', 'Maps/FarmHouse'
    category: CanonicalAssetCategory
    asset_type: str = "TEXTURE"         # TEXTURE, DATA, MAP, AUDIO, etc.

@dataclass
class AssetPatch:
    """A discrete modification applied to a canonical asset."""
    mod_unique_id: str
    target_asset_path: str
    operation: AssetOperationType
    priority: int = 100
    target_area: Optional[BoundingBox] = None     # 2D coordinates if OVERLAY
    data_key: Optional[str] = None                # Dictionary key if ADD or PATCH
    conditions: Dict[str, Any] = field(default_factory=dict)
    is_resolved: bool = True                      # False if UNKNOWN / ambiguous
