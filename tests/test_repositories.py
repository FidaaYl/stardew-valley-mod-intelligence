# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from stardew_mod_intel.storage.database import DatabaseManager
from stardew_mod_intel.storage.repositories import ModRepository, EvidenceRepository
from stardew_mod_intel.models.mod import ModEntity, ModManifest, ModCategory, InstallationType
from stardew_mod_intel.models.common import Semver, EpistemicStatus
from stardew_mod_intel.models.evidence import EvidenceRecord, ConfidenceScore
from stardew_mod_intel.models.testing import TestLevel

class TestRepositories(unittest.TestCase):
    def setUp(self):
        self.test_db_path = Path(r"D:\stardew-valley-mod-intelligence\.storage\test_repos.db")
        self.db = DatabaseManager(self.test_db_path)
        self.mod_repo = ModRepository(self.db)
        self.evidence_repo = EvidenceRepository(self.db)

    def tearDown(self):
        if self.test_db_path.exists():
            self.test_db_path.unlink(missing_ok=True)

    def test_save_and_retrieve_mod(self):
        manifest = ModManifest(
            unique_id="DaisyNiko.RusticFarmhouse",
            name="Rustic Farmhouse",
            author="DaisyNiko",
            version=Semver.parse("2.1.0"),
            installation_type=InstallationType.CONTENT_PATCHER_PACK,
            categories=[ModCategory.FARMHOUSE, ModCategory.FURNITURE]
        )
        entity = ModEntity(
            mod_id=None,
            manifest=manifest,
            installed_path="Mods/RusticFarmhouse"
        )
        mod_id = self.mod_repo.save(entity)
        self.assertIsNotNone(mod_id)

        retrieved = self.mod_repo.get_by_unique_id("DaisyNiko.RusticFarmhouse")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.manifest.name, "Rustic Farmhouse")
        self.assertEqual(len(retrieved.manifest.categories), 2)

    def test_save_and_retrieve_evidence(self):
        ev = EvidenceRecord(
            evidence_id="EVD-2026-0001",
            source="conflict_detector",
            observation="Duplicate Load action on Maps/FarmHouse",
            test_level=TestLevel.LEVEL_4_CONFLICT,
            status=EpistemicStatus.KNOWN,
            confidence=ConfidenceScore(value=0.98),
            affected_asset="Maps/FarmHouse",
            evidence_data={"collision": "exclusive_load"}
        )
        self.evidence_repo.save(ev)
        retrieved = self.evidence_repo.get_by_id("EVD-2026-0001")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.observation, "Duplicate Load action on Maps/FarmHouse")
        self.assertEqual(retrieved.confidence.value, 0.98)
