# -*- coding: utf-8 -*-
"""Dedicated SQLite repository separating manual user feedback from automated findings."""
import uuid
from typing import Optional, List, Dict
from datetime import datetime, timezone
from stardew_mod_intel.storage.database import DatabaseManager, get_db_manager
from stardew_mod_intel.visual_qa.types import UserVisualFeedback
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("visual.feedback")

class UserFeedbackStore:
    """Stores human visual verification labels independently in SQLite."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or get_db_manager()
        self._ensure_table()

    def _ensure_table(self):
        with self.db.transaction() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS user_visual_feedback (
                    feedback_id TEXT PRIMARY KEY,
                    screenshot_path TEXT NOT NULL,
                    user_verdict TEXT NOT NULL,
                    user_notes TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

    def record_feedback(self, screenshot_path: str, verdict: str, notes: str = "") -> UserVisualFeedback:
        """Record user label (LOOKS_CORRECT or THIS_IS_BROKEN)."""
        f_id = f"FB-{uuid.uuid4().hex[:8].upper()}"
        iso_now = datetime.now(timezone.utc).isoformat()
        clean_verdict = verdict.upper().replace(" ", "_")
        if clean_verdict not in ("LOOKS_CORRECT", "THIS_IS_BROKEN"):
            clean_verdict = "LOOKS_CORRECT" if "correct" in clean_verdict.lower() else "THIS_IS_BROKEN"

        with self.db.transaction() as conn:
            conn.execute("""
                INSERT INTO user_visual_feedback (feedback_id, screenshot_path, user_verdict, user_notes, created_at)
                VALUES (?, ?, ?, ?, ?);
            """, (f_id, str(screenshot_path), clean_verdict, notes, iso_now))

        logger.info(f"Recorded user visual feedback '{f_id}': {clean_verdict} on '{screenshot_path}'.")
        return UserVisualFeedback(
            feedback_id=f_id,
            screenshot_path=str(screenshot_path),
            user_verdict=clean_verdict,
            user_notes=notes,
            created_at=iso_now
        )

    def get_feedback_for_screenshot(self, screenshot_path: str) -> List[UserVisualFeedback]:
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT feedback_id, screenshot_path, user_verdict, user_notes, created_at
                FROM user_visual_feedback WHERE screenshot_path = ?;
            """, (str(screenshot_path),))
            rows = cur.fetchall()

        return [
            UserVisualFeedback(
                feedback_id=r[0],
                screenshot_path=r[1],
                user_verdict=r[2],
                user_notes=r[3] or "",
                created_at=r[4] or ""
            ) for r in rows
        ]

    def list_all_feedback(self) -> List[UserVisualFeedback]:
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("SELECT feedback_id, screenshot_path, user_verdict, user_notes, created_at FROM user_visual_feedback ORDER BY created_at DESC;")
            rows = cur.fetchall()

        return [
            UserVisualFeedback(
                feedback_id=r[0],
                screenshot_path=r[1],
                user_verdict=r[2],
                user_notes=r[3] or "",
                created_at=r[4] or ""
            ) for r in rows
        ]
