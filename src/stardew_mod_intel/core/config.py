# -*- coding: utf-8 -*-
"""Configuration management with strict Disk D filesystem enforcement."""
import os
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional
from stardew_mod_intel.core.errors import SandboxSecurityError

DEFAULT_BASE_DIR = Path(r"D:\stardew-valley-mod-intelligence")

@dataclass
class UserPreferences:
    """User intent preferences for mod evaluation and installation."""
    preserve_vanilla_by_default: bool = True
    allow_intentional_replacement: bool = True
    auto_backup_before_install: bool = True
    strict_version_matching: bool = True
    min_confidence_threshold: float = 0.85

@dataclass
class AppConfig:
    """Central application configuration."""
    base_dir: Path = DEFAULT_BASE_DIR
    storage_dir: Path = field(default_factory=lambda: DEFAULT_BASE_DIR / ".storage")
    database_path: Path = field(default_factory=lambda: DEFAULT_BASE_DIR / ".storage" / "library.db")
    backup_vault_dir: Path = field(default_factory=lambda: DEFAULT_BASE_DIR / ".backups" / "vault")
    sandbox_dir: Path = field(default_factory=lambda: DEFAULT_BASE_DIR / ".sandbox")
    logs_dir: Path = field(default_factory=lambda: DEFAULT_BASE_DIR / ".logs")
    log_file_path: Path = field(default_factory=lambda: DEFAULT_BASE_DIR / ".logs" / "system.jsonl")
    game_install_path: Optional[Path] = None
    preferences: UserPreferences = field(default_factory=UserPreferences)

    def __post_init__(self):
        # Enforce strict Disk D constraint
        self.validate_disk_d_path(self.base_dir)
        self.validate_disk_d_path(self.storage_dir)
        self.validate_disk_d_path(self.database_path)
        self.validate_disk_d_path(self.backup_vault_dir)
        self.validate_disk_d_path(self.sandbox_dir)
        self.validate_disk_d_path(self.logs_dir)
        
        # Ensure directories exist
        for d in [self.storage_dir, self.backup_vault_dir, self.sandbox_dir, self.logs_dir]:
            d.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def validate_disk_d_path(path: Path) -> None:
        """Verify that path is located strictly on drive D:"""
        p_str = str(path.resolve())
        if not p_str.upper().startswith("D:"):
            raise SandboxSecurityError(
                f"Filesystem violation: Path '{p_str}' is not on Disk D! All project data must reside on Disk D."
            )

    def to_dict(self) -> dict:
        return {
            "base_dir": str(self.base_dir),
            "storage_dir": str(self.storage_dir),
            "database_path": str(self.database_path),
            "backup_vault_dir": str(self.backup_vault_dir),
            "sandbox_dir": str(self.sandbox_dir),
            "logs_dir": str(self.logs_dir),
            "game_install_path": str(self.game_install_path) if self.game_install_path else None,
            "preferences": {
                "preserve_vanilla_by_default": self.preferences.preserve_vanilla_by_default,
                "allow_intentional_replacement": self.preferences.allow_intentional_replacement,
                "auto_backup_before_install": self.preferences.auto_backup_before_install,
                "strict_version_matching": self.preferences.strict_version_matching,
                "min_confidence_threshold": self.preferences.min_confidence_threshold,
            }
        }

    def save_to_file(self, config_path: Optional[Path] = None) -> None:
        target = config_path or (self.storage_dir / "config.json")
        with open(target, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load_from_file(cls, config_path: Path) -> "AppConfig":
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        prefs = UserPreferences(**data.get("preferences", {}))
        return cls(
            base_dir=Path(data["base_dir"]),
            storage_dir=Path(data["storage_dir"]),
            database_path=Path(data["database_path"]),
            backup_vault_dir=Path(data["backup_vault_dir"]),
            sandbox_dir=Path(data["sandbox_dir"]),
            logs_dir=Path(data["logs_dir"]),
            game_install_path=Path(data["game_install_path"]) if data.get("game_install_path") else None,
            preferences=prefs
        )

_GLOBAL_CONFIG: Optional[AppConfig] = None

def get_config() -> AppConfig:
    global _GLOBAL_CONFIG
    if _GLOBAL_CONFIG is None:
        _GLOBAL_CONFIG = AppConfig()
    return _GLOBAL_CONFIG
