# -*- coding: utf-8 -*-
"""Canonical Mod Mechanism and Role models.
Decouples Mod Loaders (e.g. SMAPI) from Frameworks (e.g. Content Patcher) and Content Packs.
"""
from enum import Enum
from typing import Optional

class ModRole(str, Enum):
    """High-level architectural role of a mod within the Stardew Valley ecosystem."""
    LOADER = "LOADER"                                # Primary runtime bootstrapper (e.g. SMAPI executable)
    FRAMEWORK = "FRAMEWORK"                          # Extensibility API providing hooks for other mods
    CONTENT_PACK = "CONTENT_PACK"                    # Asset/data pack consumed by a parent framework
    STANDALONE_PLUGIN = "STANDALONE_PLUGIN"          # Independent C# code plugin executing via SMAPI
    DIRECT_ASSET_OVERWRITE = "DIRECT_ASSET_OVERWRITE"# Direct file overwrite into Content/ (e.g. XNB)
    UNKNOWN = "UNKNOWN"                              # Unrecognized mechanism

class CanonicalMechanism(str, Enum):
    """Specific mod mechanism identifying the exact installation and runtime contract."""
    SMAPI_CSHARP = "SMAPI_CSHARP"                    # C# SMAPI mod DLL
    CONTENT_PATCHER = "CONTENT_PATCHER"              # Content Patcher framework itself
    CONTENT_PATCHER_PACK = "CONTENT_PATCHER_PACK"    # Pack targeting Content Patcher
    ALTERNATIVE_TEXTURES = "ALTERNATIVE_TEXTURES"    # Alternative Textures framework itself
    ALTERNATIVE_TEXTURES_PACK = "ALTERNATIVE_TEXTURES_PACK" # Pack targeting Alternative Textures
    FASHION_SENSE = "FASHION_SENSE"                  # Fashion Sense framework itself
    FASHION_SENSE_PACK = "FASHION_SENSE_PACK"        # Pack targeting Fashion Sense
    JSON_ASSETS = "JSON_ASSETS"                      # Json Assets framework itself
    JSON_ASSETS_PACK = "JSON_ASSETS_PACK"            # Pack targeting Json Assets
    SPACECORE = "SPACECORE"                          # SpaceCore framework itself
    FARM_TYPE_MANAGER = "FARM_TYPE_MANAGER"          # Farm Type Manager framework itself
    XNB = "XNB"                                      # Direct XNB asset file replacement
    MANUAL_OVERWRITE = "MANUAL_OVERWRITE"            # Direct non-XNB root file replacement
    UNKNOWN = "UNKNOWN"                              # Custom or unknown mechanism

    # Backwards-compatibility aliases with Phase 1-15 code
    SMAPI_STANDARD = "SMAPI_CSHARP"
    FRAMEWORK_CUSTOM = "SPACECORE"
    MANUAL_XNB = "XNB"
    ROOT_DEPLOYMENT = "MANUAL_OVERWRITE"

    @property
    def role(self) -> ModRole:
        """Map mechanism to architectural role."""
        if self in (CanonicalMechanism.CONTENT_PATCHER, CanonicalMechanism.ALTERNATIVE_TEXTURES,
                    CanonicalMechanism.FASHION_SENSE, CanonicalMechanism.JSON_ASSETS,
                    CanonicalMechanism.SPACECORE, CanonicalMechanism.FARM_TYPE_MANAGER):
            return ModRole.FRAMEWORK
        elif self in (CanonicalMechanism.CONTENT_PATCHER_PACK, CanonicalMechanism.ALTERNATIVE_TEXTURES_PACK,
                      CanonicalMechanism.FASHION_SENSE_PACK, CanonicalMechanism.JSON_ASSETS_PACK):
            return ModRole.CONTENT_PACK
        elif self == CanonicalMechanism.SMAPI_CSHARP:
            return ModRole.STANDALONE_PLUGIN
        elif self in (CanonicalMechanism.XNB, CanonicalMechanism.MANUAL_OVERWRITE):
            return ModRole.DIRECT_ASSET_OVERWRITE
        return ModRole.UNKNOWN

    @property
    def parent_framework_id(self) -> Optional[str]:
        """Return parent framework unique ID if this is a content pack."""
        if self == CanonicalMechanism.CONTENT_PATCHER_PACK:
            return "Pathoschild.ContentPatcher"
        elif self == CanonicalMechanism.ALTERNATIVE_TEXTURES_PACK:
            return "PeacefulEnd.AlternativeTextures"
        elif self == CanonicalMechanism.FASHION_SENSE_PACK:
            return "PeacefulEnd.FashionSense"
        elif self == CanonicalMechanism.JSON_ASSETS_PACK:
            return "spacechase0.JsonAssets"
        return None

    @property
    def requires_smapi(self) -> bool:
        """Return whether this mechanism requires the SMAPI mod loader."""
        return self != CanonicalMechanism.XNB and self != CanonicalMechanism.MANUAL_OVERWRITE

# Type alias ensuring existing references to InstallationType continue to function seamlessly
InstallationType = CanonicalMechanism
