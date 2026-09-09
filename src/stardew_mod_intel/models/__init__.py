# -*- coding: utf-8 -*-
"""Typed domain models for Stardew Valley Mod Intelligence."""
from stardew_mod_intel.models.common import EpistemicStatus, Semver, BoundingBox
from stardew_mod_intel.models.mod import InstallationType, ModCategory, ModFile, ModManifest, ModEntity
from stardew_mod_intel.models.dependency import DependencyRequirement, DependencyGraphNode, TopologicalLoadOrder
from stardew_mod_intel.models.asset import PatchOperationType, AssetType, GameAsset, PatchAction, ProvenanceLayer, AssetProvenanceChain
from stardew_mod_intel.models.conflict import ConflictSeverity, ConflictType, ConflictRecord
from stardew_mod_intel.models.installation import FileAction, FileOperation, InstallationPlan, RollbackJournal
from stardew_mod_intel.models.profile import ProfileModState, LoadoutProfile
from stardew_mod_intel.models.backup import CASBlobMetadata, BackupSnapshot
from stardew_mod_intel.models.testing import TestLevel, TestStatus, TestRun
from stardew_mod_intel.models.evidence import ConfidenceScore, EvidenceRecord, MAX_COMPATIBILITY_CONFIDENCE
from stardew_mod_intel.models.analysis import ModAnalysis

__all__ = [
    "EpistemicStatus", "Semver", "BoundingBox",
    "InstallationType", "ModCategory", "ModFile", "ModManifest", "ModEntity",
    "DependencyRequirement", "DependencyGraphNode", "TopologicalLoadOrder",
    "PatchOperationType", "AssetType", "GameAsset", "PatchAction", "ProvenanceLayer", "AssetProvenanceChain",
    "ConflictSeverity", "ConflictType", "ConflictRecord",
    "FileAction", "FileOperation", "InstallationPlan", "RollbackJournal",
    "ProfileModState", "LoadoutProfile",
    "CASBlobMetadata", "BackupSnapshot",
    "TestLevel", "TestStatus", "TestRun",
    "ConfidenceScore", "EvidenceRecord", "MAX_COMPATIBILITY_CONFIDENCE",
    "ModAnalysis",
]
