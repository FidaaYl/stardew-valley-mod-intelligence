# -*- coding: utf-8 -*-
"""Interface for transactional installation and rollback handlers."""
from abc import ABC, abstractmethod
from stardew_mod_intel.models.mod import ModManifest
from stardew_mod_intel.models.installation import InstallationPlan, RollbackJournal

class IInstallationHandler(ABC):
    """Contract for formulating deployment plans and executing atomic transactions."""
    @abstractmethod
    def create_plan(self, manifest: ModManifest) -> InstallationPlan:
        """Generate physical file deployment plan with pre-flight checks."""
        raise NotImplementedError("IInstallationHandler.create_plan() must be implemented in Phase 2.")

    @abstractmethod
    def execute_installation(self, plan: InstallationPlan) -> RollbackJournal:
        """Execute file operations atomically with rollback journal recording."""
        raise NotImplementedError("IInstallationHandler.execute_installation() must be implemented in Phase 2.")
