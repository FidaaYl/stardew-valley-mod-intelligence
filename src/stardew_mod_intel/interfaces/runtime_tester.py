# -*- coding: utf-8 -*-
"""Interface for isolated headless SMAPI runtime testers (Level 6)."""
from abc import ABC, abstractmethod
from typing import List
from stardew_mod_intel.models.mod import ModEntity
from stardew_mod_intel.models.testing import TestRun

class IRuntimeTester(ABC):
    """Contract for executing headless SMAPI instances and monitoring log streams."""
    @abstractmethod
    def run_smoke_test(self, candidate_mods: List[ModEntity]) -> TestRun:
        """Execute isolated SMAPI boot test in sandbox on Disk D."""
        raise NotImplementedError("IRuntimeTester.run_smoke_test() must be implemented in Phase 3.")
