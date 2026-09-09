# -*- coding: utf-8 -*-
"""Deterministic classification engine for installation mechanisms and mod taxonomies."""
from pathlib import Path
from typing import List, Dict, Set
from stardew_mod_intel.models.mod import InstallationType, ModCategory, ModManifest

class ModClassifier:
    """Assigns installation mechanisms and taxonomy categories deterministically without guessing."""

    @classmethod
    def classify_mechanism(
        cls, 
        manifest: ModManifest = None, 
        file_inventory: Dict[str, List[str]] = None,
        folder_name: str = ""
    ) -> InstallationType:
        """Classify installation mechanism using strict evidence-based rules."""
        if manifest:
            if manifest.installation_type != InstallationType.UNKNOWN:
                return manifest.installation_type
            if manifest.entry_dll:
                return InstallationType.SMAPI_STANDARD

        file_types = file_inventory or {}
        has_xnb = len(file_types.get("xnbs", [])) > 0
        has_dll = len(file_types.get("dlls", [])) > 0
        has_json = len(file_types.get("jsons", [])) > 0
        has_texture_json = any(Path(p).name.lower() == "texture.json" for p in file_types.get("jsons", []))
        has_content_json = any(Path(p).name.lower() == "content.json" for p in file_types.get("jsons", []))

        # Check Alternative Textures
        if has_texture_json:
            return InstallationType.ALTERNATIVE_TEXTURES_PACK

        # Check Content Patcher
        if has_content_json:
            return InstallationType.CONTENT_PATCHER_PACK

        # Check SMAPI C#
        if has_dll and manifest:
            return InstallationType.SMAPI_STANDARD

        # Check Legacy XNB
        if has_xnb and not manifest:
            return InstallationType.MANUAL_XNB

        # Root file replacements
        has_xact = any("xact" in p.lower() for p in file_types.get("others", []))
        if has_xact:
            return InstallationType.ROOT_DEPLOYMENT

        # Tag based on folder conventions
        lower_name = folder_name.lower()
        if lower_name.startswith("[cp]") or "(cp)" in lower_name:
            return InstallationType.CONTENT_PATCHER_PACK
        if lower_name.startswith("[at]") or "(at)" in lower_name:
            return InstallationType.ALTERNATIVE_TEXTURES_PACK
        if lower_name.startswith("[fs]") or "(fs)" in lower_name:
            return InstallationType.FASHION_SENSE_PACK

        # If evidence is insufficient, NEVER guess. Return UNKNOWN.
        return InstallationType.UNKNOWN

    @classmethod
    def classify_categories(
        cls,
        target_assets: List[str] = None,
        file_paths: List[str] = None,
        manifest_name: str = "",
        referenced_assemblies: List[str] = None
    ) -> List[ModCategory]:
        """Determine categories matching targets against extensible taxonomy rules."""
        categories: Set[ModCategory] = set()
        targets = [t.lower() for t in (target_assets or [])]
        paths = [p.lower() for p in (file_paths or [])]
        all_text = " ".join(targets + paths + [manifest_name.lower()])

        # Furniture
        if any("furniture" in t for t in targets) or "furniture" in all_text:
            categories.add(ModCategory.FURNITURE)

        # Crops & Seeds
        if any("crops" in t or "giantcrops" in t for t in targets) or "crop" in all_text:
            categories.add(ModCategory.CROPS)

        # Crop Icons / Objects
        if any("springobjects" in t for t in targets) or "icon" in all_text:
            categories.add(ModCategory.CROP_ICONS)
        if any("data/objects" in t or "objectinformation" in t for t in targets):
            categories.add(ModCategory.OBJECTS)

        # Clothing & Hairstyles
        if any("shirts" in t or "pants" in t or "boots" in t or "hats" in t for t in targets) or "clothing" in all_text:
            categories.add(ModCategory.CLOTHING)
        if any("hairstyles" in t for t in targets) or "hair" in all_text:
            categories.add(ModCategory.HAIRSTYLES)

        # Portraits & Character Sprites
        if any("portraits" in t for t in targets) or "portrait" in all_text:
            categories.add(ModCategory.PORTRAITS)
        if any("characters/" in t for t in targets) or "sprite" in all_text:
            categories.add(ModCategory.CHARACTER_SPRITES)

        # NPCs & Dialogue
        if any("data/characters" in t or "npcdispositions" in t for t in targets) or "npc" in all_text:
            categories.add(ModCategory.NPCS)
        if any("dialogue" in t for t in targets) or "dialogue" in all_text:
            categories.add(ModCategory.DIALOGUE)

        # Farmhouse & Farm & Maps
        if any("farmhouse" in t for t in targets) or "farmhouse" in all_text:
            categories.add(ModCategory.FARMHOUSE)
        if any("maps/farm" in t for t in targets) or "farm map" in all_text:
            categories.add(ModCategory.FARM)
        if any("maps/" in t for t in targets) or any(p.endswith((".tmx", ".tbin")) for p in paths):
            categories.add(ModCategory.MAPS)

        # UI & Menus
        if any("cursors" in t for t in targets) or "ui" in all_text or "toolbar" in all_text:
            categories.add(ModCategory.UI)
            categories.add(ModCategory.MENUS)

        # Audio
        if any(p.endswith((".ogg", ".wav", ".xwb", ".xsb")) for p in paths) or "music" in all_text:
            categories.add(ModCategory.AUDIO)

        # Expansions
        if "expanded" in manifest_name.lower() or "ridgeside" in manifest_name.lower() or "east scarp" in manifest_name.lower():
            categories.add(ModCategory.EXPANSIONS)

        # Gameplay & Frameworks
        if referenced_assemblies and any("0Harmony" in a or "StardewValley" in a for a in referenced_assemblies):
            categories.add(ModCategory.GAMEPLAY)

        if not categories:
            categories.add(ModCategory.UNKNOWN)

        return sorted(list(categories), key=lambda c: c.value)
