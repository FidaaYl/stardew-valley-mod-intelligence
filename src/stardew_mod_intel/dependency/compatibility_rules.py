# -*- coding: utf-8 -*-
"""Extensible version rule registry loaded from schemas/compatibility-rules.json."""
import json
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, List, Optional
from stardew_mod_intel.core.config import get_config
from stardew_mod_intel.models.common import Semver
from stardew_mod_intel.dependency.version_constraint import VersionConstraint
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("dependency.rules")

@dataclass
class DeprecatedFrameworkRule:
    unique_id: str
    name: str
    deprecated_in_game_version: VersionConstraint
    fatal: bool
    recommendation: str

class CompatibilityRuleRegistry:
    """Manages and evaluates extensible compatibility rules."""

    def __init__(self, rules_file: Optional[Path] = None):
        config = get_config()
        self.rules_file = rules_file or (config.base_dir / "schemas" / "compatibility-rules.json")
        self.runtime_baselines: Dict[str, dict] = {}
        self.deprecated_frameworks: List[DeprecatedFrameworkRule] = []
        self._load_rules()

    def _load_rules(self):
        if not self.rules_file.exists():
            logger.warning(f"Rules file not found at '{self.rules_file}'. Using fallback defaults.")
            return

        with open(self.rules_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.runtime_baselines = data.get("runtime_baselines", {})

        self.deprecated_frameworks = []
        for df in data.get("deprecated_frameworks", []):
            rule = DeprecatedFrameworkRule(
                unique_id=df["unique_id"],
                name=df["name"],
                deprecated_in_game_version=VersionConstraint(df["deprecated_in_game_version"]),
                fatal=bool(df.get("fatal", True)),
                recommendation=df.get("recommendation", "")
            )
            self.deprecated_frameworks.append(rule)

    def check_deprecation(self, unique_id: str, target_game_version: Semver) -> Optional[DeprecatedFrameworkRule]:
        """Return deprecation rule if mod is marked obsolete in target game version."""
        for rule in self.deprecated_frameworks:
            if rule.unique_id.lower() == unique_id.lower():
                if rule.deprecated_in_game_version.is_satisfied_by(target_game_version):
                    return rule
        return None

    def validate_smapi_for_game(self, game_version: Semver, smapi_version: Semver) -> bool:
        """Verify that SMAPI version is supported by the target game version."""
        # Check against baseline definitions
        game_key = f"{game_version.major}.{game_version.minor}.{game_version.patch}"
        baseline = self.runtime_baselines.get(game_key)
        if not baseline:
            # Fallback check major.minor
            fallback_key = f"{game_version.major}.{game_version.minor}.0"
            baseline = self.runtime_baselines.get(fallback_key)

        if baseline and "supported_smapi_range" in baseline:
            constraint = VersionConstraint(baseline["supported_smapi_range"])
            return constraint.is_satisfied_by(smapi_version)

        # Default fallback: 1.6 requires SMAPI 4+, 1.5 requires SMAPI 3.x
        if game_version >= Semver(1, 6, 0):
            return smapi_version >= Semver(4, 0, 0)
        else:
            return smapi_version < Semver(4, 0, 0)

_GLOBAL_REGISTRY = None

def get_rule_registry() -> CompatibilityRuleRegistry:
    global _GLOBAL_REGISTRY
    if _GLOBAL_REGISTRY is None:
        _GLOBAL_REGISTRY = CompatibilityRuleRegistry()
    return _GLOBAL_REGISTRY
