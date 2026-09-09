# -*- coding: utf-8 -*-
import unittest
import json
from pathlib import Path
from stardew_mod_intel.config_engine.explainer import ConfigExplainer
from stardew_mod_intel.config_engine.auditor import ConfigAuditor
from stardew_mod_intel.config_engine.types import (
    SettingRole, 
    UserConfigPreferences, 
    ModSettingDefinition
)

class TestSmartConfigEngine(unittest.TestCase):
    def setUp(self):
        self.mod_dir = Path(r"D:\stardew-valley-mod-intelligence\fixtures\mock_mods\mock_configurable_mod")
        self.settings = ConfigExplainer.inspect_mod_configuration(self.mod_dir)

    def test_human_explanation_of_replace_vanilla(self):
        """Verify ReplaceVanilla = true generates 'This setting causes the mod to replace vanilla content.'"""
        replace_s = [s for s in self.settings if s.key == "ReplaceVanilla"][0]
        self.assertIn("replace vanilla content", replace_s.explanation.lower())

    def test_undocumented_setting_is_unknown(self):
        """Completely undocumented setting is classified as UNKNOWN_SETTING."""
        secret_s = [s for s in self.settings if s.key == "SecretInternalFlag"][0]
        self.assertEqual(secret_s.role, SettingRole.UNKNOWN_SETTING)
        self.assertIn("undocumented", secret_s.explanation.lower())

    def test_conflict_warning_violating_preserve_vanilla(self):
        """Auditing ReplaceVanilla = True under preserve_vanilla preference triggers CONFLICT_WARNING."""
        prefs = UserConfigPreferences(preserve_vanilla=True)
        auditor = ConfigAuditor(prefs)
        proposals = auditor.audit_mod_settings("Decorator.CozyFarmhouse", self.settings)

        vanilla_props = [p for p in proposals if p.setting_key == "ReplaceVanilla"]
        self.assertEqual(len(vanilla_props), 1)
        self.assertEqual(vanilla_props[0].role, SettingRole.CONFLICT_WARNING)
        self.assertEqual(vanilla_props[0].proposed_value, False)

    def test_recommendation_when_user_favors_at(self):
        """Auditing UseAlternativeTextures = False under prefer_alternative_textures preference triggers recommendation."""
        prefs = UserConfigPreferences(prefer_alternative_textures=True)
        auditor = ConfigAuditor(prefs)
        proposals = auditor.audit_mod_settings("Decorator.CozyFarmhouse", self.settings)

        at_props = [p for p in proposals if p.setting_key == "UseAlternativeTextures"]
        self.assertEqual(len(at_props), 1)
        self.assertEqual(at_props[0].role, SettingRole.RECOMMENDED_SETTING)
        self.assertEqual(at_props[0].proposed_value, True)

    def test_cross_mod_contradiction_conflict_warning(self):
        """Two mods both enabling exclusive toolbar override trigger CONFLICT_WARNING."""
        test_settings = [
            ModSettingDefinition(key="OverrideToolbar", current_value=True)
        ]
        peer_settings = {
            "AnotherToolbarMod": {"OverrideToolbar": True}
        }
        auditor = ConfigAuditor()
        proposals = auditor.audit_mod_settings("ModA", test_settings, peer_settings=peer_settings)

        conflict_props = [p for p in proposals if p.setting_key == "OverrideToolbar"]
        self.assertEqual(len(conflict_props), 1)
        self.assertEqual(conflict_props[0].role, SettingRole.CONFLICT_WARNING)
        self.assertIn("AnotherToolbarMod", conflict_props[0].rationale)

    def test_companion_mod_integration_recommendation(self):
        """Companion mod detected in loadout generates recommendation to enable integration."""
        test_settings = [
            ModSettingDefinition(key="EnableBetterCrafting", current_value=False)
        ]
        installed = {"Lehona.BetterCrafting"}
        auditor = ConfigAuditor()
        proposals = auditor.audit_mod_settings("ModA", test_settings, installed_mod_ids=installed)

        crafting_props = [p for p in proposals if p.setting_key == "EnableBetterCrafting"]
        self.assertEqual(len(crafting_props), 1)
        self.assertEqual(crafting_props[0].role, SettingRole.RECOMMENDED_SETTING)
        self.assertEqual(crafting_props[0].proposed_value, True)

    def test_zero_automatic_mutation_without_approval(self):
        """Auditor generates proposals but MUST NOT write or mutate config.json on disk."""
        cfg_file = self.mod_dir / "config.json"
        with open(cfg_file, "r", encoding="utf-8") as f:
            original_content = json.load(f)

        prefs = UserConfigPreferences(preserve_vanilla=True, prefer_alternative_textures=True)
        auditor = ConfigAuditor(prefs)
        proposals = auditor.audit_mod_settings("Decorator.CozyFarmhouse", self.settings)
        self.assertTrue(len(proposals) >= 2)

        # Re-read config.json from disk to ensure zero mutation
        with open(cfg_file, "r", encoding="utf-8") as f:
            current_content = json.load(f)

        self.assertEqual(original_content, current_content, "config.json MUST NOT be mutated without user authorization")
