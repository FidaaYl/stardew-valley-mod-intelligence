# -*- coding: utf-8 -*-
"""Domain models representing mod dependencies and topological load graphs."""
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass(frozen=True)
class DependencyRequirement:
    source_mod_unique_id: str
    target_mod_unique_id: str
    version_constraint: Optional[str] = None   # e.g. ">= 1.6.0"
    is_required: bool = True                  # True = Required, False = Optional
    is_incompatible: bool = False             # True = Explicitly incompatible

@dataclass
class DependencyGraphNode:
    unique_id: str
    dependencies: List[DependencyRequirement] = field(default_factory=list)
    in_degree: int = 0

@dataclass
class TopologicalLoadOrder:
    ordered_unique_ids: List[str]
    has_cycle: bool = False
    cycle_members: List[str] = field(default_factory=list)
