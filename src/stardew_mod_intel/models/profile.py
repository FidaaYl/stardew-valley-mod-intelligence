# -*- coding: utf-8 -*-
"""Domain models representing loadout profiles and mod groupings."""
from dataclasses import dataclass, field
from typing import List, Dict

@dataclass
class ProfileModState:
    unique_id: str
    is_enabled: bool = True
    config_overrides: Dict[str, str] = field(default_factory=dict)

@dataclass
class LoadoutProfile:
    profile_id: str
    name: str
    description: str = ""
    is_active: bool = False
    mods: List[ProfileModState] = field(default_factory=list)
