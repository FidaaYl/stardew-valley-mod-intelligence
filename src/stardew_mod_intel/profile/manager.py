# -*- coding: utf-8 -*-
"""Profile management engine for creating, cloning, and branching mod loadouts."""
import uuid
import json
from typing import List, Optional, Dict
from stardew_mod_intel.models.profile import LoadoutProfile, ProfileModState
from stardew_mod_intel.storage.database import DatabaseManager, get_db_manager
from stardew_mod_intel.core.errors import StorageError
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("profile.manager")

class ProfileManager:
    """Manages user loadout profiles and disposable test profile branches in SQLite."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or get_db_manager()
        self._ensure_tables()

    def _ensure_tables(self):
        with self.db.transaction() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS profiles (
                    profile_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    description TEXT DEFAULT '',
                    is_active INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS profile_mods (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    profile_id TEXT NOT NULL,
                    mod_unique_id TEXT NOT NULL,
                    is_enabled INTEGER DEFAULT 1,
                    config_overrides_json TEXT DEFAULT '{}',
                    FOREIGN KEY (profile_id) REFERENCES profiles(profile_id) ON DELETE CASCADE,
                    UNIQUE(profile_id, mod_unique_id)
                );
            """)

    def create_profile(
        self, 
        name: str, 
        description: str = "", 
        mod_ids: Optional[List[str]] = None
    ) -> LoadoutProfile:
        """Create a new named profile with initial mods."""
        p_id = str(uuid.uuid4())
        mod_states = [ProfileModState(unique_id=m, is_enabled=True) for m in (mod_ids or [])]
        
        with self.db.transaction() as conn:
            # Clear existing profile with same name if present
            cur = conn.cursor()
            cur.execute("SELECT profile_id FROM profiles WHERE name = ?;", (name,))
            existing = cur.fetchone()
            if existing:
                conn.execute("DELETE FROM profile_mods WHERE profile_id = ?;", (existing[0],))
                conn.execute("DELETE FROM profiles WHERE profile_id = ?;", (existing[0],))

            conn.execute("""
                INSERT INTO profiles (profile_id, name, description, is_active)
                VALUES (?, ?, ?, 0);
            """, (p_id, name, description))

            for m in mod_states:
                conn.execute("""
                    INSERT INTO profile_mods (profile_id, mod_unique_id, is_enabled, config_overrides_json)
                    VALUES (?, ?, ?, ?);
                """, (p_id, m.unique_id, 1 if m.is_enabled else 0, json.dumps(m.config_overrides)))

        logger.info(f"Created profile '{name}' ({p_id}) with {len(mod_states)} mods.")
        return LoadoutProfile(
            profile_id=p_id,
            name=name,
            description=description,
            is_active=False,
            mods=mod_states
        )

    def clone_profile(self, source_profile_id: str, new_name: str) -> LoadoutProfile:
        """Clone an existing profile under a new name."""
        source = self.get_profile(source_profile_id)
        if not source:
            raise StorageError(f"Source profile '{source_profile_id}' not found.")

        mod_ids = [m.unique_id for m in source.mods]
        cloned = self.create_profile(
            name=new_name,
            description=f"Clone of '{source.name}'. {source.description}",
            mod_ids=mod_ids
        )
        return cloned

    def branch_test_profile(self, base_profile_id: str, candidate_mod_id: str) -> LoadoutProfile:
        """Branch an isolated test profile containing all base mods + candidate mod."""
        base = self.get_profile(base_profile_id)
        if not base:
            raise StorageError(f"Base profile '{base_profile_id}' not found.")

        test_name = f"[TEST] {base.name} + {candidate_mod_id} ({uuid.uuid4().hex[:6]})"
        mod_ids = [m.unique_id for m in base.mods]
        if candidate_mod_id not in mod_ids:
            mod_ids.append(candidate_mod_id)

        test_profile = self.create_profile(
            name=test_name,
            description=f"Temporary test profile branching from '{base.name}' with '{candidate_mod_id}'.",
            mod_ids=mod_ids
        )
        return test_profile

    def get_profile(self, profile_id_or_name: str) -> Optional[LoadoutProfile]:
        """Retrieve profile by ID or exact name."""
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT profile_id, name, description, is_active FROM profiles 
                WHERE profile_id = ? OR name = ?;
            """, (profile_id_or_name, profile_id_or_name))
            row = cur.fetchone()
            if not row:
                return None

            p_id, name, desc, active = row
            cur.execute("""
                SELECT mod_unique_id, is_enabled, config_overrides_json 
                FROM profile_mods WHERE profile_id = ?;
            """, (p_id,))
            mod_rows = cur.fetchall()

            mods = []
            for m_id, en, cfg_json in mod_rows:
                try:
                    cfg = json.loads(cfg_json) if cfg_json else {}
                except Exception:
                    cfg = {}
                mods.append(ProfileModState(unique_id=m_id, is_enabled=bool(en), config_overrides=cfg))

            return LoadoutProfile(
                profile_id=p_id,
                name=name,
                description=desc or "",
                is_active=bool(active),
                mods=mods
            )

    def list_profiles(self) -> List[LoadoutProfile]:
        """List all registered profiles."""
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("SELECT profile_id FROM profiles ORDER BY name ASC;")
            ids = [r[0] for r in cur.fetchall()]
        
        return [self.get_profile(i) for i in ids if i]

    def delete_profile(self, profile_id: str) -> bool:
        """Delete profile and its mod associations."""
        with self.db.transaction() as conn:
            conn.execute("DELETE FROM profile_mods WHERE profile_id = ?;", (profile_id,))
            cur = conn.execute("DELETE FROM profiles WHERE profile_id = ?;", (profile_id,))
            return cur.rowcount > 0
