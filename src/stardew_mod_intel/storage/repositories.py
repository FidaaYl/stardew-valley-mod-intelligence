# -*- coding: utf-8 -*-
"""Concrete data repositories for mods, assets, conflicts, and evidence."""
import json
from typing import List, Optional, Dict
from stardew_mod_intel.storage.database import DatabaseManager, get_db_manager
from stardew_mod_intel.models.mod import ModEntity, ModManifest, ModCategory, InstallationType
from stardew_mod_intel.models.common import Semver, EpistemicStatus
from stardew_mod_intel.models.asset import GameAsset, AssetType
from stardew_mod_intel.models.conflict import ConflictRecord, ConflictSeverity, ConflictType
from stardew_mod_intel.models.evidence import EvidenceRecord, ConfidenceScore
from stardew_mod_intel.models.testing import TestLevel

class ModRepository:
    """Persistence for ModEntity records."""
    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or get_db_manager()

    def save(self, entity: ModEntity) -> int:
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO mods (
                    unique_id, name, author, version, installation_type,
                    minimum_api_version, minimum_game_version, entry_dll,
                    has_config, is_enabled, installed_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(unique_id) DO UPDATE SET
                    version=excluded.version,
                    has_config=excluded.has_config,
                    is_enabled=excluded.is_enabled,
                    installed_path=excluded.installed_path,
                    updated_at=datetime('now');
            """, (
                entity.manifest.unique_id,
                entity.manifest.name,
                entity.manifest.author,
                str(entity.manifest.version),
                entity.manifest.installation_type.value,
                str(entity.manifest.minimum_api_version) if entity.manifest.minimum_api_version else None,
                str(entity.manifest.minimum_game_version) if entity.manifest.minimum_game_version else None,
                entity.manifest.entry_dll,
                1 if entity.manifest.has_config else 0,
                1 if entity.is_enabled else 0,
                entity.installed_path
            ))
            mod_id = cur.lastrowid
            
            # Save categories
            cur.execute("DELETE FROM mod_categories WHERE mod_id = ?;", (mod_id,))
            for cat in entity.manifest.categories:
                cur.execute("INSERT OR IGNORE INTO mod_categories (mod_id, category) VALUES (?, ?);", (mod_id, cat.value))
            return mod_id

    def get_by_unique_id(self, unique_id: str) -> Optional[ModEntity]:
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM mods WHERE unique_id = ?;", (unique_id,))
            row = cur.fetchone()
            if not row:
                return None
            
            # Fetch categories
            cur.execute("SELECT category FROM mod_categories WHERE mod_id = ?;", (row["mod_id"],))
            cats = [ModCategory(r["category"]) for r in cur.fetchall()]
            
            manifest = ModManifest(
                unique_id=row["unique_id"],
                name=row["name"],
                author=row["author"],
                version=Semver.parse(row["version"]),
                installation_type=InstallationType(row["installation_type"]),
                minimum_api_version=Semver.parse(row["minimum_api_version"]) if row["minimum_api_version"] else None,
                minimum_game_version=Semver.parse(row["minimum_game_version"]) if row["minimum_game_version"] else None,
                entry_dll=row["entry_dll"],
                has_config=bool(row["has_config"]),
                categories=cats
            )
            return ModEntity(
                mod_id=row["mod_id"],
                manifest=manifest,
                installed_path=row["installed_path"],
                is_enabled=bool(row["is_enabled"])
            )

    def count(self) -> int:
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM mods;")
            return cur.fetchone()[0]

class EvidenceRepository:
    """Persistence for EvidenceRecord entries."""
    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or get_db_manager()

    def save(self, record: EvidenceRecord) -> None:
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT OR REPLACE INTO evidence_records (
                    evidence_id, source, observation, test_level,
                    epistemic_status, confidence, affected_asset,
                    evidence_data_json, screenshot_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                record.evidence_id,
                record.source,
                record.observation,
                record.test_level.value,
                record.status.value,
                record.confidence.value,
                record.affected_asset,
                json.dumps(record.evidence_data),
                record.screenshot_path
            ))

    def get_by_id(self, evidence_id: str) -> Optional[EvidenceRecord]:
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM evidence_records WHERE evidence_id = ?;", (evidence_id,))
            row = cur.fetchone()
            if not row:
                return None
            return EvidenceRecord(
                evidence_id=row["evidence_id"],
                source=row["source"],
                observation=row["observation"],
                test_level=TestLevel(row["test_level"]),
                status=EpistemicStatus(row["epistemic_status"]),
                confidence=ConfidenceScore(value=row["confidence"]),
                affected_asset=row["affected_asset"],
                evidence_data=json.loads(row["evidence_data_json"] or "{}"),
                screenshot_path=row["screenshot_path"],
                created_at=row["created_at"]
            )
