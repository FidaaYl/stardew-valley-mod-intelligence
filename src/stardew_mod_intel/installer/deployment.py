# -*- coding: utf-8 -*-
"""Virtual Deployment Engine using Windows NTFS Hardlinks and Junctions.
Enables sub-second profile switching for massive 35+ GB modpacks without duplicating files.
"""
import os
import shutil
import json
import time
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Set

from stardew_mod_intel.core.config import get_config
from stardew_mod_intel.core.errors import StorageError
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("installer.deployment")

class VirtualDeploymentEngine:
    """Manages virtual link-based deployments of mods into the active Stardew Valley Mods folder."""

    def __init__(self, mods_root: Optional[Path] = None, staging_root: Optional[Path] = None):
        self.config = get_config()
        game_dir = getattr(self.config, "game_install_path", None)
        self.mods_root = mods_root or (game_dir / "Mods" if game_dir else self.config.storage_dir / "active_mods")
        self.staging_root = staging_root or (self.config.storage_dir / "mod_staging")
        self.state_file = self.config.storage_dir / "active_deployment.json"

        self.mods_root.mkdir(parents=True, exist_ok=True)
        self.staging_root.mkdir(parents=True, exist_ok=True)

    def deploy_mod(
        self,
        staged_mod_path: Path,
        destination_folder_name: Optional[str] = None,
        config_override_path: Optional[Path] = None
    ) -> List[Path]:
        """Virtually deploy a mod from staging into Mods/ using NTFS hardlinks for immutable files."""
        if not staged_mod_path.exists():
            raise StorageError(f"Staged mod path does not exist: {staged_mod_path}")

        target_dir = self.mods_root / (destination_folder_name or staged_mod_path.name)
        target_dir.mkdir(parents=True, exist_ok=True)

        deployed_files: List[Path] = []

        for item in staged_mod_path.rglob("*"):
            if item.is_file():
                rel_path = item.relative_to(staged_mod_path)
                dest_file = target_dir / rel_path
                dest_file.parent.mkdir(parents=True, exist_ok=True)

                # If this is config.json and an override is provided, deploy the override as a copy
                if item.name.lower() == "config.json" and config_override_path and config_override_path.exists():
                    shutil.copy2(config_override_path, dest_file)
                    deployed_files.append(dest_file)
                # If this is config.json without override, copy it (so user edits don't mutate staging)
                elif item.name.lower() == "config.json":
                    shutil.copy2(item, dest_file)
                    deployed_files.append(dest_file)
                else:
                    # Immutable asset/code file -> Try NTFS hardlink first
                    if dest_file.exists():
                        dest_file.unlink()
                    try:
                        os.link(item, dest_file)
                    except (OSError, NotImplementedError):
                        # Fallback to copy if cross-volume or filesystem doesn't support hardlinks
                        shutil.copy2(item, dest_file)

                    deployed_files.append(dest_file)

        logger.info(f"Virtually deployed '{staged_mod_path.name}' ({len(deployed_files)} files) to '{target_dir}'.")
        return deployed_files

    def undeploy_mod(self, folder_name: str) -> int:
        """Remove a deployed mod folder from Mods/ without affecting staged source files."""
        target_dir = self.mods_root / folder_name
        if not target_dir.exists():
            return 0

        removed_count = 0
        for item in target_dir.rglob("*"):
            if item.is_file():
                removed_count += 1

        shutil.rmtree(target_dir, ignore_errors=True)
        logger.info(f"Undeployed mod folder '{folder_name}' ({removed_count} files purged).")
        return removed_count

    def switch_profile(
        self,
        target_profile_id: str,
        enabled_mod_paths: List[Path],
        config_overrides: Optional[Dict[str, Path]] = None
    ) -> Dict[str, Any]:
        """Switch active loadout to target profile using fast virtual deployment."""
        t0 = time.time()
        logger.info(f"Initiating fast virtual switch to profile '{target_profile_id}' ({len(enabled_mod_paths)} mods)...")

        # 1. Clear current mods in active Mods/
        for item in self.mods_root.iterdir():
            if item.is_dir():
                shutil.rmtree(item, ignore_errors=True)
            elif item.is_file():
                item.unlink(missing_ok=True)

        # 2. Deploy enabled mods
        deployed_mods_count = 0
        total_files = 0
        cfg_overrides = config_overrides or {}

        for mod_p in enabled_mod_paths:
            cfg_p = cfg_overrides.get(mod_p.name)
            files = self.deploy_mod(mod_p, config_override_path=cfg_p)
            deployed_mods_count += 1
            total_files += len(files)

        elapsed_ms = int((time.time() - t0) * 1000)

        # Record active deployment state
        state = {
            "active_profile_id": target_profile_id,
            "deployed_mods_count": deployed_mods_count,
            "total_files": total_files,
            "switched_at": time.time(),
            "elapsed_ms": elapsed_ms
        }
        self.state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")

        logger.info(f"Switched profile to '{target_profile_id}' in {elapsed_ms}ms ({total_files} files virtualized).")
        return state
