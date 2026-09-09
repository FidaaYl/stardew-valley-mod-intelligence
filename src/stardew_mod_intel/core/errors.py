# -*- coding: utf-8 -*-
"""Strongly typed domain exception hierarchy."""

class ModIntelError(Exception):
    """Base exception for all domain errors in the Stardew Valley Mod Intelligence system."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

class ValidationError(ModIntelError):
    """Raised when an entity, path, or input fails validation."""
    pass

class ManifestParseError(ValidationError):
    """Raised when a mod manifest.json or content.json is malformed."""
    pass

class StorageError(ModIntelError):
    """Raised when a database query or persistence operation fails."""
    pass

class DependencyConflictError(ModIntelError):
    """Raised when a dependency cycle or missing requirement is detected."""
    pass

class AssetCollisionError(ModIntelError):
    """Raised when two mods create an unresolvable collision on an asset."""
    pass

class SandboxSecurityError(ModIntelError):
    """Raised when a security boundary violation occurs (e.g. attempting to escape Disk D)."""
    pass

class RollbackFailedError(ModIntelError):
    """Raised when transactional rollback fails to restore original state."""
    pass
