# -*- coding: utf-8 -*-
"""Interface for multi-tier conflict and collision detection."""
from abc import ABC, abstractmethod
from typing import List
from stardew_mod_intel.models.asset import AssetProvenanceChain
from stardew_mod_intel.models.conflict import ConflictRecord

class IConflictAnalyzer(ABC):
    """Contract for detecting exclusive load collisions, sprite overlaps, and data key collisions."""
    @abstractmethod
    def detect_conflicts(self, provenance_chain: AssetProvenanceChain) -> List[ConflictRecord]:
        """Evaluate a multi-mod asset provenance chain and detect collisions."""
        raise NotImplementedError("IConflictAnalyzer.detect_conflicts() must be implemented in Phase 2.")
