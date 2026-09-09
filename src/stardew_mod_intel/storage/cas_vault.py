# -*- coding: utf-8 -*-
"""Content-Addressable Storage (CAS) backup vault on Disk D."""
import os
import shutil
import hashlib
from pathlib import Path
from typing import Optional, Dict
from stardew_mod_intel.core.config import get_config
from stardew_mod_intel.core.errors import StorageError
from stardew_mod_intel.models.backup import CASBlobMetadata, BackupSnapshot
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("storage.cas_vault")

class CASVault:
    """Content-Addressable Storage manager indexing files by their SHA-256 digest."""
    def __init__(self, vault_dir: Optional[Path] = None):
        config = get_config()
        self.vault_dir = vault_dir or config.backup_vault_dir
        config.validate_disk_d_path(self.vault_dir)
        self.vault_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def compute_sha256(file_path: Path) -> str:
        """Compute SHA-256 checksum of a file."""
        sha = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                sha.update(chunk)
        return sha.hexdigest()

    def store_file(self, source_path: Path) -> CASBlobMetadata:
        """Copy a file into the CAS vault indexed by SHA-256 digest."""
        if not source_path.exists():
            raise StorageError(f"Cannot store non-existent file: {source_path}")
        
        digest = self.compute_sha256(source_path)
        size = source_path.stat().st_size
        
        prefix1 = digest[:2]
        prefix2 = digest[2:4]
        target_dir = self.vault_dir / prefix1 / prefix2
        target_dir.mkdir(parents=True, exist_ok=True)
        target_file = target_dir / f"{digest}.bin"
        
        if not target_file.exists():
            shutil.copy2(source_path, target_file)
            logger.debug(f"Stored new blob {digest} ({size} bytes)")
        
        rel_path = str(target_file.relative_to(self.vault_dir))
        return CASBlobMetadata(sha256=digest, size_bytes=size, storage_relative_path=rel_path)

    def restore_file(self, digest: str, destination_path: Path) -> None:
        """Restore a blob from the CAS vault to a destination path."""
        prefix1 = digest[:2]
        prefix2 = digest[2:4]
        blob_path = self.vault_dir / prefix1 / prefix2 / f"{digest}.bin"
        
        if not blob_path.exists():
            raise StorageError(f"Blob with digest '{digest}' not found in CAS vault!")
        
        destination_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(blob_path, destination_path)
        
        # Verify restored integrity
        restored_digest = self.compute_sha256(destination_path)
        if restored_digest != digest:
            raise StorageError(f"Restoration checksum mismatch for {destination_path}: expected {digest}, got {restored_digest}")
        logger.info(f"Restored blob {digest} to {destination_path}")

    def has_blob(self, digest: str) -> bool:
        prefix1 = digest[:2]
        prefix2 = digest[2:4]
        blob_path = self.vault_dir / prefix1 / prefix2 / f"{digest}.bin"
        return blob_path.exists()
