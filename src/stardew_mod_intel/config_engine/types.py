# -*- coding: utf-8 -*-
"""Domain models and taxonomy for intelligent mod configuration."""
from enum import Enum
from dataclasses import dataclass, field
from typing import Any, List, Optional, Dict

class SettingRole(Enum):
    """Classification of configuration setting purpose and risk."""
    RECOMMENDED_SETTING = "RECOMMENDED_SETTING"
    CONFLICT_WARNING = "CONFLICT_WARNING"
    REQUIRED_SETTING = "REQUIRED_SETTING"
    OPTIONAL_SETTING = "OPTIONAL_SETTING"
    UNKNOWN_SETTING = "UNKNOWN_SETTING"

@dataclass
class UserConfigPreferences:
    """User policies guiding configuration suggestions and conflict alerts."""
    preserve_vanilla: bool = True
    allow_vanilla_replacement: bool = False
    prefer_alternative_textures: bool = True
    preferred_mods: List[str] = field(default_factory=list)
    always_ask_before_replacement: bool = True

@dataclass
class ModSettingDefinition:
    """Schema and runtime state of a single mod configuration setting."""
    key: str
    current_value: Any
    default_value: Any = None
    allowed_values: List[str] = field(default_factory=list)
    description: Optional[str] = None
    role: SettingRole = SettingRole.OPTIONAL_SETTING
    explanation: str = ""
    conflict_detail: Optional[str] = None

@dataclass
class ConfigChangeProposal:
    """Structured suggestion requiring explicit user confirmation before applying."""
    proposal_id: str
    mod_unique_id: str
    setting_key: str
    current_value: Any
    proposed_value: Any
    role: SettingRole
    rationale: str
    is_approved_by_user: bool = False
