# -*- coding: utf-8 -*-
"""Domain models representing mod manifests, files, and classifications."""
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime, timezone
from stardew_mod_intel.models.common import Semver

from stardew_mod_intel.models.mechanism import ModRole, CanonicalMechanism, InstallationType

class ModCategory(str, Enum):
    FURNITURE = "furniture"
    CROPS = "crops"
    CROP_ICONS = "crop_icons"
    OBJECTS = "objects"
    CLOTHING = "clothing"
    HAIRSTYLES = "hairstyles"
    PORTRAITS = "portraits"
    CHARACTER_SPRITES = "character_sprites"
    NPCS = "npcs"
    BUILDINGS = "buildings"
    FARMHOUSE = "farmhouse"
    FARM = "farm"
    MAPS = "maps"
    TILESHEETS = "tilesheets"
    UI = "ui"
    MENUS = "menus"
    DIALOGUE = "dialogue"
    EVENTS = "events"
    GAMEPLAY = "gameplay"
    AUDIO = "audio"
    SHADERS = "shaders"
    RETEXTURES = "retextures"
    EXPANSIONS = "expansions"
    FRAMEWORKS = "frameworks"
    LIBRARIES = "libraries"
    UNKNOWN = "unknown"

@dataclass
class ModFile:
    relative_path: str
    sha256: str
    size_bytes: int
    mime_type: Optional[str] = None

@dataclass
class ModManifest:
    unique_id: str
    name: str
    author: str
    version: Semver
    installation_type: InstallationType
    description: Optional[str] = None
    minimum_api_version: Optional[Semver] = None
    minimum_game_version: Optional[Semver] = None
    entry_dll: Optional[str] = None
    content_pack_for: Optional[str] = None
    categories: List[ModCategory] = field(default_factory=list)
    has_config: bool = False
    files: List[ModFile] = field(default_factory=list)

@dataclass
class ModEntity:
    """Persistent Mod entity stored in database."""
    mod_id: Optional[int]
    manifest: ModManifest
    installed_path: str
    is_enabled: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
