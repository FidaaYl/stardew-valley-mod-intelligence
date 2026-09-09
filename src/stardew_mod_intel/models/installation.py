# -*- coding: utf-8 -*-
"""Domain models representing installation plans, physical deployment, and rollback."""
from enum import Enum
from dataclasses import dataclass, field
from typing import List

class FileAction(str, Enum):
    CREATE = "CREATE"
    OVERWRITE = "OVERWRITE"
    DELETE = "DELETE"

@dataclass
class FileOperation:
    source_path: str
    destination_path: str
    action: FileAction
    original_file_sha256: str = None           # Present if action is OVERWRITE
    written_sha256: str = None

@dataclass
class InstallationPlan:
    plan_id: str
    mod_unique_id: str
    operations: List[FileOperation] = field(default_factory=list)
    required_disk_space_bytes: int = 0
    requires_backup: bool = True
    is_dry_run_verified: bool = False

@dataclass
class RollbackJournal:
    transaction_id: str
    timestamp: str
    executed_operations: List[FileOperation] = field(default_factory=list)
    is_committed: bool = False
    is_rolled_back: bool = False
