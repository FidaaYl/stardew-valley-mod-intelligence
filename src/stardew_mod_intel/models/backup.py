# -*- coding: utf-8 -*-
"""Domain models representing backups, snapshots, and Content-Addressable Storage."""
from dataclasses import dataclass, field
from typing import List, Dict

@dataclass
class CASBlobMetadata:
    sha256: str
    size_bytes: int
    storage_relative_path: str                 # e.g. vault/ab/cd/abcd...bin

@dataclass
class BackupSnapshot:
    snapshot_uuid: str
    trigger_action: str                        # PRE_INSTALL, PRE_UPDATE, MANUAL
    created_at: str
    file_manifest: Dict[str, str] = field(default_factory=dict)  # relative_path -> sha256
