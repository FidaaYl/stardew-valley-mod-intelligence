# -*- coding: utf-8 -*-
"""Interface for pluggable modding framework adapters (CP, AT, FS, etc.)."""
from abc import ABC, abstractmethod
from pathlib import Path
from stardew_mod_intel.models.mod import InstallationType

class IFrameworkAdapter(ABC):
    """Contract for modular framework adapters allowing future frameworks to plug in cleanly."""
    @property
    @abstractmethod
    def framework_id(self) -> str:
        """Unique reverse-DNS identifier (e.g. 'Pathoschild.ContentPatcher')."""
        pass

    @abstractmethod
    def can_handle(self, mod_directory: Path) -> bool:
        """Return True if the mod directory belongs to this framework."""
        raise NotImplementedError("IFrameworkAdapter.can_handle() must be implemented in Phase 2.")
