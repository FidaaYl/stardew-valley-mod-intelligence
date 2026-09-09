# -*- coding: utf-8 -*-
"""Interface for computer vision perceptual diffing (Level 8)."""
from abc import ABC, abstractmethod
from pathlib import Path
from stardew_mod_intel.models.evidence import EvidenceRecord

class IVisualTester(ABC):
    """Contract for computer vision visual testing: missing textures, seam bleeds, voids."""
    @abstractmethod
    def evaluate_screenshot(self, screenshot_path: Path, baseline_path: Path) -> EvidenceRecord:
        """Analyze captured in-game screenshot against baseline using computer vision."""
        raise NotImplementedError("IVisualTester.evaluate_screenshot() must be implemented in Phase 5.")
