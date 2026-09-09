# -*- coding: utf-8 -*-
"""Interface for decomposing patch actions and asset coordinates."""
from abc import ABC, abstractmethod
from typing import List
from pathlib import Path
from stardew_mod_intel.models.asset import PatchAction

class IAssetAnalyzer(ABC):
    """Contract for extracting granular asset operations and patch coordinates."""
    @abstractmethod
    def extract_patches(self, mod_path: Path) -> List[PatchAction]:
        """Parse and return list of discrete patch actions targeting game assets."""
        raise NotImplementedError("IAssetAnalyzer.extract_patches() must be implemented in Phase 2.")
