# -*- coding: utf-8 -*-
"""Interface for mod archive and directory forensic analyzers."""
from abc import ABC, abstractmethod
from pathlib import Path
from stardew_mod_intel.models.mod import ModManifest

class IModAnalyzer(ABC):
    """Contract for deep static inspection of mod archives and directories."""
    @abstractmethod
    def analyze(self, target_path: Path) -> ModManifest:
        """Extract and return normalized manifest from an archive or folder."""
        raise NotImplementedError("IModAnalyzer.analyze() must be implemented in Phase 2.")
