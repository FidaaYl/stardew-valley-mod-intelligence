# -*- coding: utf-8 -*-
"""Destination routing strategy based on mod installation mechanism."""
from pathlib import Path
from stardew_mod_intel.models.mod import InstallationType, ModManifest

class DestinationRouter:
    """Determines the physical target path within the game installation."""

    @classmethod
    def resolve_destination_root(
        cls, 
        game_root: Path, 
        installation_type: InstallationType, 
        manifest: ModManifest = None,
        source_folder_name: str = ""
    ) -> Path:
        """Compute destination root directory within the game folder."""
        mods_dir = game_root / "Mods"
        name = manifest.name if manifest else source_folder_name
        # Clean folder name
        safe_name = "".join(c for c in name if c.isalnum() or c in " ._-()[]").strip()

        if installation_type == InstallationType.CONTENT_PATCHER_PACK:
            prefix = "" if safe_name.lower().startswith("[cp]") else "[CP] "
            return mods_dir / f"{prefix}{safe_name}"

        elif installation_type == InstallationType.ALTERNATIVE_TEXTURES_PACK:
            prefix = "" if safe_name.lower().startswith("[at]") else "[AT] "
            return mods_dir / f"{prefix}{safe_name}"

        elif installation_type == InstallationType.FASHION_SENSE_PACK:
            prefix = "" if safe_name.lower().startswith("[fs]") else "[FS] "
            return mods_dir / f"{prefix}{safe_name}"

        elif installation_type in (InstallationType.SMAPI_STANDARD, InstallationType.FRAMEWORK_CUSTOM):
            return mods_dir / safe_name

        elif installation_type == InstallationType.MANUAL_XNB:
            # XNB files route directly into Content/
            return game_root / "Content"

        elif installation_type == InstallationType.ROOT_DEPLOYMENT:
            return game_root

        else:
            # Default fallback for unknown mods
            return mods_dir / safe_name
