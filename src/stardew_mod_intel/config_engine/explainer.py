# -*- coding: utf-8 -*-
"""Natural language explanation engine for mod settings and schema detection."""
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from stardew_mod_intel.config_engine.types import (
    SettingRole, 
    ModSettingDefinition
)
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("config.explainer")

class ConfigExplainer:
    """Extracts settings and translates technical keys into human language."""

    @classmethod
    def inspect_mod_configuration(cls, mod_root: Path) -> List[ModSettingDefinition]:
        """Detect config.json, content.json ConfigSchema, and documentation."""
        config_path = mod_root / "config.json"
        content_path = mod_root / "content.json"
        readme_path = mod_root / "README.md"

        # 1. Read existing config.json
        active_config: Dict[str, Any] = {}
        if config_path.exists():
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    active_config = json.load(f)
            except Exception as e:
                logger.warning(f"Could not read config.json in {mod_root.name}: {e}")

        # 2. Read declared ConfigSchema in Content Patcher's content.json
        declared_schema: Dict[str, Any] = {}
        if content_path.exists():
            try:
                with open(content_path, "r", encoding="utf-8") as f:
                    content_data = json.load(f)
                    declared_schema = content_data.get("ConfigSchema", {})
            except Exception as e:
                logger.warning(f"Could not read content.json in {mod_root.name}: {e}")

        # 3. Read README.md context
        doc_text = ""
        if readme_path.exists():
            try:
                with open(readme_path, "r", encoding="utf-8", errors="replace") as f:
                    doc_text = f.read()
            except Exception:
                pass

        # 4. Merge keys
        all_keys = set(active_config.keys()) | set(declared_schema.keys())
        results: List[ModSettingDefinition] = []

        for key in sorted(all_keys):
            schema_info = declared_schema.get(key, {})
            current_val = active_config.get(key, schema_info.get("Default"))
            default_val = schema_info.get("Default")
            
            allowed_str = schema_info.get("AllowValues", "")
            allowed_vals = [v.strip() for v in allowed_str.split(",") if v.strip()] if isinstance(allowed_str, str) else []
            description = schema_info.get("Description")

            role, explanation = cls._synthesize_explanation(
                key=key, 
                value=current_val, 
                description=description, 
                doc_text=doc_text,
                allowed_vals=allowed_vals
            )

            defn = ModSettingDefinition(
                key=key,
                current_value=current_val,
                default_value=default_val,
                allowed_values=allowed_vals,
                description=description,
                role=role,
                explanation=explanation
            )
            results.append(defn)

        return results

    @classmethod
    def _synthesize_explanation(
        cls, 
        key: str, 
        value: Any, 
        description: Optional[str], 
        doc_text: str,
        allowed_vals: List[str]
    ) -> (SettingRole, str):
        """Generate clear natural language explanation of setting effect."""
        key_lower = key.lower()
        
        # Priority 1: Direct vanilla replacement indicator
        if any(w in key_lower for w in ("replacevanilla", "overwritevanilla", "vanillareplace")):
            if str(value).lower() in ("true", "1", "yes"):
                return SettingRole.OPTIONAL_SETTING, "This setting causes the mod to replace vanilla content."
            else:
                return SettingRole.OPTIONAL_SETTING, "Preserves vanilla content by disabling direct replacement."

        # Priority 2: Alternative Textures integration
        if any(w in key_lower for w in ("alternativetexture", "useat", "enableat")):
            if str(value).lower() in ("true", "1", "yes"):
                return SettingRole.RECOMMENDED_SETTING, "Enables dynamic texture variations using Alternative Textures."
            else:
                return SettingRole.OPTIONAL_SETTING, "Disables Alternative Textures routing in favor of static textures."

        # Priority 3: Expansion & Framework compatibility toggles
        if "sve" in key_lower or "stardewvalleyexpanded" in key_lower:
            return SettingRole.REQUIRED_SETTING if str(value).lower() in ("true", "1") else SettingRole.OPTIONAL_SETTING, \
                "Configures compatibility adjustments for Stardew Valley Expanded."

        if "bettercrafting" in key_lower:
            return SettingRole.OPTIONAL_SETTING, "Enables custom recipe UI integration with Better Crafting."

        # Priority 4: Visual Themes & Palettes
        if any(w in key_lower for w in ("color", "theme", "palette", "style", "season")):
            return SettingRole.OPTIONAL_SETTING, f"Selects the visual appearance or color theme ({value})."

        # Priority 5: Functional Gameplay Mechanics
        if any(w in key_lower for w in ("speed", "range", "capacity", "cost", "auto", "enable", "disable")):
            return SettingRole.OPTIONAL_SETTING, f"Adjusts gameplay balance and mechanics for {key}."

        # Priority 6: Explicit schema description provided by author
        if description:
            return SettingRole.OPTIONAL_SETTING, description

        # Priority 7: Context found in README
        if key in doc_text:
            return SettingRole.OPTIONAL_SETTING, f"Documented in mod README: affects '{key}' behavior."

        # Priority 8: Completely unknown / undocumented setting
        return SettingRole.UNKNOWN_SETTING, f"Undocumented setting '{key}'. Purpose cannot be determined from available evidence."
