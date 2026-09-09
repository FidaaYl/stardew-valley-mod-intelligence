# -*- coding: utf-8 -*-
"""Multi-Tier Conflict Engine: Taxonomy, User Postures, and Resolution Generation."""
from stardew_mod_intel.conflict.types import (
    ConflictType,
    ConflictSeverity,
    VanillaPreferencePosture,
    DetailedConflictRecord
)
from stardew_mod_intel.conflict.solutions import ConflictSolutionGenerator
from stardew_mod_intel.conflict.engine import ConflictEngine

__all__ = [
    "ConflictType",
    "ConflictSeverity",
    "VanillaPreferencePosture",
    "DetailedConflictRecord",
    "ConflictSolutionGenerator",
    "ConflictEngine",
]
