# -*- coding: utf-8 -*-
"""Safe uninstallation and CAS backup restoration engine."""
import os
from pathlib import Path
from typing import List, Dict, Tuple
from stardew_mod_intel.installer.ownership import FileOwnershipTracker
from stardew_mod_intel.storage.cas_vault import CASVault
from stardew_mod_intel.core.errors import StorageError
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("installer.uninstaller")

class UninstallManager:
    """Handles safe uninstallation, reversing files and restoring original vanilla backups."""

    def __init__(self, game_root: Path, vault: CASVault = None):
        self.game_root = game_root
        self.vault = vault or CASVault()
        self.ownership = FileOwnershipTracker()

    def uninstall_mod(self, mod_unique_id: str) -> Dict[str, any]:
        """Uninstall a mod, restoring vanilla files and deleting created mod folders."""
        records = self.ownership.get_files_for_mod(mod_unique_id)
        if not records:
            # Fallback: check if directory exists in Mods/
            candidate = self.game_root / "Mods" / mod_unique_id
            if candidate.exists() and candidate.is_dir():
                import shutil
                shutil.rmtree(candidate)
                return {"mod_id": mod_unique_id, "deleted_files": 1, "restored_files": 0}
            raise StorageError(f"No tracked installation found for mod '{mod_unique_id}'")

        deleted_count = 0
        restored_count = 0
        restored_files = []

        for rec in records:
            rel = rec["relative_path"]
            file_p = self.game_root / rel
            backup_digest = rec.get("backup_blob_digest") or rec.get("original_sha256")

            # 1. If it has a backup digest (e.g. overwritten XNB), restore from CAS vault!
            if backup_digest and self.vault.has_blob(backup_digest):
                self.vault.restore_file(backup_digest, file_p)
                restored_count += 1
                restored_files.append(rel)
                logger.info(f"Restored original vanilla file '{rel}' from CAS vault (digest: {backup_digest[:12]})")
            else:
                # 2. Otherwise delete created mod file
                if file_p.exists():
                    file_p.unlink(missing_ok=True)
                    deleted_count += 1
                    try:
                        file_p.parent.rmdir()
                    except OSError:
                        pass

            # Remove ownership record
            self.ownership.remove_ownership(rel)

        logger.info(f"Uninstalled '{mod_unique_id}': Deleted {deleted_count} files, Restored {restored_count} original files.")
        return {
            "mod_id": mod_unique_id,
            "deleted_files": deleted_count,
            "restored_files": restored_count,
            "restored_paths": restored_files
        }
