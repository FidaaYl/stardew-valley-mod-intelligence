# -*- coding: utf-8 -*-
"""Dedicated storage layer separating runtime test results from visual artifacts."""
from typing import Optional, List, Dict
from stardew_mod_intel.storage.database import DatabaseManager, get_db_manager
from stardew_mod_intel.runtime.types import RuntimeVerificationResult, StartupStatus, SaveLoadStatus
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("runtime.storage")

class RuntimeResultRepository:
    """Stores runtime verification records independently in SQLite."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or get_db_manager()
        self._ensure_table()

    def _ensure_table(self):
        with self.db.transaction() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS runtime_test_results (
                    run_id TEXT PRIMARY KEY,
                    game_startup TEXT NOT NULL,
                    save_loading TEXT NOT NULL,
                    smapi_errors INTEGER NOT NULL,
                    missing_assets INTEGER NOT NULL,
                    runtime_crash INTEGER NOT NULL,
                    exit_code INTEGER NOT NULL,
                    duration_ms INTEGER NOT NULL,
                    visual_verification_status TEXT NOT NULL,
                    summary_verdict TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

    def save_result(self, res: RuntimeVerificationResult) -> None:
        with self.db.transaction() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO runtime_test_results (
                    run_id, game_startup, save_loading, smapi_errors, missing_assets,
                    runtime_crash, exit_code, duration_ms, visual_verification_status, summary_verdict
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                res.run_id,
                res.game_startup.value,
                res.save_loading.value,
                res.smapi_error_count,
                res.missing_asset_count,
                1 if res.runtime_crash else 0,
                res.exit_code,
                res.duration_ms,
                res.visual_verification_status,
                res.summary_verdict
            ))
        logger.info(f"Saved runtime verification result '{res.run_id}' to database.")

    def get_result(self, run_id: str) -> Optional[dict]:
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM runtime_test_results WHERE run_id = ?;", (run_id,))
            row = cur.fetchone()
            return dict(row) if row else None
