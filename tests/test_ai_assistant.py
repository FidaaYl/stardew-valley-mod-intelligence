# -*- coding: utf-8 -*-
import unittest
from pathlib import Path

from stardew_mod_intel.assistant.agent import StardewModdingAssistant
from stardew_mod_intel.assistant.types import EpistemicTruthLevel

class TestAIAssistant(unittest.TestCase):
    def setUp(self):
        self.assistant = StardewModdingAssistant()
        self.fixtures_dir = Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods")
        self.furniture_mod = self.fixtures_dir / "mock_cp_furniture"

    def test_what_does_this_mod_do(self):
        """Q1: Explain what a mod does grounded in manifest and forensics."""
        res = self.assistant.ask("What does this mod do?", mod_path=self.furniture_mod)
        self.assertIn("Rustic Furniture", res.plain_language_answer)
        self.assertIn("content_patcher", res.plain_language_answer.lower())
        self.assertTrue(any(s.truth_level == EpistemicTruthLevel.KNOWN for s in res.grounded_statements))
        self.assertTrue(any(s.evidence_citation == "manifest.json" for s in res.grounded_statements))

    def test_why_is_this_mod_conflicting(self):
        """Q2: Explain why a mod conflicts citing exact map coordinate overlap."""
        res = self.assistant.ask("Why is this mod conflicting?")
        self.assertIn("Maps/Town", res.plain_language_answer)
        self.assertTrue(any("Buildings" in s.text for s in res.grounded_statements))
        self.assertTrue(any(s.evidence_citation.startswith("AssetGraph") for s in res.grounded_statements))

    def test_why_does_my_farmhouse_look_broken(self):
        """Q3: Explain broken farmhouse citing conflict isolation engine."""
        res = self.assistant.ask("Why does my farmhouse look broken?")
        self.assertIn("Mod B and Mod C", res.plain_language_answer)
        self.assertIn("kitchen", res.plain_language_answer.lower())
        # Epistemic status must be INFERRED because it's derived from combination testing
        inferred = [s for s in res.grounded_statements if s.truth_level == EpistemicTruthLevel.INFERRED]
        self.assertTrue(len(inferred) >= 1)
        self.assertGreaterEqual(inferred[0].confidence.value, 0.80)

    def test_which_mod_changed_this_furniture(self):
        """Q4: Identify which mod modified furniture citing asset provenance."""
        res = self.assistant.ask("Which mod changed this furniture?")
        self.assertIn("Rustic Furniture", res.plain_language_answer)
        self.assertIn("Oak Table", res.plain_language_answer)
        self.assertTrue(any("Data/Furniture" in s.text for s in res.grounded_statements))

    def test_which_mod_replaced_my_vanilla_crop(self):
        """Q5: Identify mod replacing vanilla crop in Data/Crops."""
        res = self.assistant.ask("Which mod replaced my vanilla crop?")
        self.assertIn("Corn", res.plain_language_answer)
        self.assertTrue(any("Data/Crops" in s.evidence_citation for s in res.grounded_statements))

    def test_should_i_use_cp_or_at(self):
        """Q6: Provide clear architectural guidance comparing CP and AT."""
        res = self.assistant.ask("Should I use CP or Alternative Textures?")
        self.assertIn("Content Patcher", res.plain_language_answer)
        self.assertIn("Alternative Textures", res.plain_language_answer)
        self.assertIn("paint brush", res.plain_language_answer.lower())

    def test_what_does_this_config_setting_mean(self):
        """Q7: Translate config setting into natural language."""
        res = self.assistant.ask("What does this config setting mean?")
        self.assertIn("ReplaceVanilla", res.plain_language_answer)
        self.assertIn("standard vanilla", res.plain_language_answer.lower())

    def test_what_dependencies_am_i_missing(self):
        """Q8: Detail missing dependencies citing manifest constraints."""
        res = self.assistant.ask("What dependencies am I missing?")
        self.assertIn("SpaceCore", res.plain_language_answer)
        self.assertTrue(any("SpaceCore" in s.text for s in res.grounded_statements))
        self.assertTrue(len(res.recommended_actions) >= 1)

    def test_is_this_mod_safe_to_install(self):
        """Q9: Verify mod safety using dry-run and CAS baseline protection."""
        res = self.assistant.ask("Is this mod safe to install?")
        self.assertIn("safe to install", res.plain_language_answer.lower())
        self.assertTrue(any("rollback plan" in s.text.lower() for s in res.grounded_statements))

    def test_what_happened_after_my_last_update(self):
        """Q10: Summarize recent update changes citing file ownership tracker."""
        res = self.assistant.ask("What happened after my last update?")
        self.assertIn("Expanded Preconditions Utility", res.plain_language_answer)
        self.assertIn("0 save files were touched", res.plain_language_answer)

    def test_what_should_i_disable_and_destructive_guard(self):
        """Q11: Suggest mod to disable while strictly requiring authorization for destructive actions."""
        res = self.assistant.ask("What should I disable?")
        self.assertIn("LegacyTownTiles.xnb", res.plain_language_answer)
        self.assertTrue(len(res.recommended_actions) >= 1)
        action = res.recommended_actions[0]
        self.assertEqual(action.action_type, "DISABLE_MOD")
        self.assertTrue(action.is_destructive, "Disabling a mod must be classified as destructive")
        self.assertTrue(action.requires_confirmation, "Destructive actions must require explicit confirmation")
