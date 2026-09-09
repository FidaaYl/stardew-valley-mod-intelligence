# -*- coding: utf-8 -*-
"""File ownership tracking and vanilla baseline hash database in SQLite."""
import sqlite3
import hashlib
from pathlib import Path
from typing import Dict, List, Optional
from stardew_mod_intel.storage.database import DatabaseManager, get_db_manager
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("installer.ownership")

class FileOwnershipTracker:
    """Tracks installed files, previous hashes, and CAS backup references."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or get_db_manager()
        self._ensure_tables()

    def _ensure_tables(self):
        """Ensure file_ownership table exists in SQLite."""
        with self.db.transaction() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS file_ownership (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    relative_path TEXT NOT NULL UNIQUE,
                    owner_mod_unique_id TEXT NOT NULL,
                    installed_sha256 TEXT NOT NULL,
                    original_sha256 TEXT,
                    backup_blob_digest TEXT,
                    is_vanilla_file INTEGER NOT NULL DEFAULT 0,
                    installed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS vanilla_baselines (
                    relative_path TEXT PRIMARY KEY,
                    baseline_sha256 TEXT NOT NULL,
                    file_size INTEGER NOT NULL
                );
            """)

    @staticmethod
    def compute_sha256(file_path: Path) -> str:
        sha = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                sha.update(chunk)
        return sha.hexdigest()

    def register_vanilla_baseline(self, relative_path: str, digest: str, size: int) -> None:
        with self.db.transaction() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO vanilla_baselines (relative_path, baseline_sha256, file_size)
                VALUES (?, ?, ?);
            """, (relative_path.replace("\\", "/").lower(), digest, size))

    def get_vanilla_baseline(self, relative_path: str) -> Optional[str]:
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT baseline_sha256 FROM vanilla_baselines WHERE relative_path = ?;
            """, (relative_path.replace("\\", "/").lower(),))
            row = cur.fetchone()
            return row[0] if row else None

    def record_ownership(
        self,
        relative_path: str,
        owner_mod_id: str,
        installed_sha256: str,
        original_sha256: Optional[str] = None,
        backup_blob_digest: Optional[str] = None,
        is_vanilla: bool = False
    ) -> None:
        rel = relative_path.replace("\\", "/")
        with self.db.transaction() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO file_ownership (
                    relative_path, owner_mod_unique_id, installed_sha256,
                    original_sha256, backup_blob_digest, is_vanilla_file, installed_at
                ) VALUES (?, ?, ?, ?, ?, ?, datetime('now'));
            """, (rel, owner_mod_id, installed_sha256, original_sha256, backup_blob_digest, 1 if is_vanilla else 0))

    def get_ownership(self, relative_path: str) -> Optional[dict]:
        rel = relative_path.replace("\\", "/")
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT * FROM file_ownership WHERE relative_path = ?;
            """, (rel,))
            row = cur.fetchone()
            return dict(row) if row else None

    def get_files_for_mod(self, mod_unique_id: str) -> List[dict]:
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT * FROM file_ownership WHERE owner_mod_unique_id = ?;
            """, (mod_unique_id,))
            return [dict(r) for r in cur.fetchall()]

    def remove_ownership(self, relative_path: str) -> None:
        rel = relative_path.replace("\\", "/")
        with self.db.transaction() as conn:
            conn.execute("DELETE FROM file_ownership WHERE relative_path = ?;", (rel,))
