# -*- coding: utf-8 -*-
"""Dependency resolution, directed acyclic graphs, and version compatibility package."""
from stardew_mod_intel.dependency.version_constraint import VersionConstraint
from stardew_mod_intel.dependency.compatibility_rules import (
    CompatibilityRuleRegistry, 
    DeprecatedFrameworkRule, 
    get_rule_registry
)
from stardew_mod_intel.dependency.graph import DependencyGraph
from stardew_mod_intel.dependency.analyzer import DependencyAnalyzer

__all__ = [
    "VersionConstraint",
    "CompatibilityRuleRegistry",
    "DeprecatedFrameworkRule",
    "get_rule_registry",
    "DependencyGraph",
    "DependencyAnalyzer",
]
