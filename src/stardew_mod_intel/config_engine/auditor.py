# -*- coding: utf-8 -*-
"""Cross-mod configuration auditor and preference matching engine."""
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Any, Set

from stardew_mod_intel.config_engine.types import (
    SettingRole, 
    UserConfigPreferences, 
    ModSettingDefinition, 
    ConfigChangeProposal
)
from stardew_mod_intel.config_engine.explainer import ConfigExplainer
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("config.auditor")

class ConfigAuditor:
    """Audits mod configurations against user preferences and installed peers."""

    def __init__(self, preferences: Optional[UserConfigPreferences] = None):
        self.preferences = preferences or UserConfigPreferences()

    def audit_mod_settings(
        self,
        mod_unique_id: str,
        settings: List[ModSettingDefinition],
        installed_mod_ids: Optional[Set[str]] = None,
        peer_settings: Optional[Dict[str, Dict[str, Any]]] = None
    ) -> List[ConfigChangeProposal]:
        """Evaluate settings, flagging conflicts and generating non-destructive change proposals."""
        proposals: List[ConfigChangeProposal] = []
        installed = installed_mod_ids or set()
        peers = peer_settings or {}

        for s in settings:
            key_lower = s.key.lower()
            val_str = str(s.current_value).lower()

            # -----------------------------------------------------------------
            # 1. User Preference: Vanilla Content Preservation
            # -----------------------------------------------------------------
            if any(w in key_lower for w in ("replacevanilla", "overwritevanilla")):
                if self.preferences.preserve_vanilla and val_str in ("true", "1", "yes"):
                    s.role = SettingRole.CONFLICT_WARNING
                    s.conflict_detail = "Setting violates user preference: 'preserve_vanilla' is enabled."
                    prop = ConfigChangeProposal(
                        proposal_id=str(uuid.uuid4())[:8],
                        mod_unique_id=mod_unique_id,
                        setting_key=s.key,
                        current_value=s.current_value,
                        proposed_value=False,
                        role=SettingRole.CONFLICT_WARNING,
                        rationale="Change to 'false' to respect your global policy of preserving vanilla assets."
                    )
                    proposals.append(prop)

            # -----------------------------------------------------------------
            # 2. User Preference: Prefer Alternative Textures
            # -----------------------------------------------------------------
            if any(w in key_lower for w in ("usealternativetextures", "enablealternativetextures", "useat")):
                if self.preferences.prefer_alternative_textures and val_str in ("false", "0", "no"):
                    s.role = SettingRole.RECOMMENDED_SETTING
                    s.explanation = "Setting can be switched to use dynamic Alternative Textures variations."
                    prop = ConfigChangeProposal(
                        proposal_id=str(uuid.uuid4())[:8],
                        mod_unique_id=mod_unique_id,
                        setting_key=s.key,
                        current_value=s.current_value,
                        proposed_value=True,
                        role=SettingRole.RECOMMENDED_SETTING,
                        rationale="Your preference favors Alternative Textures over static overrides."
                    )
                    proposals.append(prop)

            # -----------------------------------------------------------------
            # 3. Companion Mod Integration: Auto-detect installed peers
            # -----------------------------------------------------------------
            if "bettercrafting" in key_lower and val_str in ("false", "0"):
                if any("bettercrafting" in m.lower() for m in installed):
                    s.role = SettingRole.RECOMMENDED_SETTING
                    prop = ConfigChangeProposal(
                        proposal_id=str(uuid.uuid4())[:8],
                        mod_unique_id=mod_unique_id,
                        setting_key=s.key,
                        current_value=s.current_value,
                        proposed_value=True,
                        role=SettingRole.RECOMMENDED_SETTING,
                        rationale="Better Crafting is installed in your loadout; enabling integration will enhance recipes."
                    )
                    proposals.append(prop)

            # -----------------------------------------------------------------
            # 4. Cross-Mod Contradiction: Peer settings clash
            # -----------------------------------------------------------------
            for peer_id, peer_cfg in peers.items():
                if peer_id != mod_unique_id:
                    for p_key, p_val in peer_cfg.items():
                        if p_key.lower() == key_lower and str(p_val).lower() == "true" and val_str == "true":
                            if "override" in key_lower or "custom" in key_lower:
                                s.role = SettingRole.CONFLICT_WARNING
                                s.conflict_detail = f"Both '{mod_unique_id}' and '{peer_id}' have exclusive control '{s.key}: true'."
                                prop = ConfigChangeProposal(
                                    proposal_id=str(uuid.uuid4())[:8],
                                    mod_unique_id=mod_unique_id,
                                    setting_key=s.key,
                                    current_value=s.current_value,
                                    proposed_value=False,
                                    role=SettingRole.CONFLICT_WARNING,
                                    rationale=f"Disable in '{mod_unique_id}' to prevent collision with '{peer_id}' on {s.key}."
                                )
                                proposals.append(prop)

        return proposals
