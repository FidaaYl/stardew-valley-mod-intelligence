# -*- coding: utf-8 -*-
import unittest
from stardew_mod_intel.models.evidence import ConfidenceScore, MAX_COMPATIBILITY_CONFIDENCE
from stardew_mod_intel.models.testing import TestLevel
from stardew_mod_intel.core.errors import ValidationError

class TestEvidenceConfidence(unittest.TestCase):
    def test_confidence_capped_at_max(self):
        score = ConfidenceScore(value=1.0)
        self.assertEqual(score.value, MAX_COMPATIBILITY_CONFIDENCE, "Confidence must be strictly capped at 0.98")

    def test_confidence_validation_bounds(self):
        with self.assertRaises(ValidationError):
            ConfidenceScore(value=-0.5)

    def test_cumulative_level_calculation(self):
        # All 9 levels passed
        all_levels = [
            TestLevel.LEVEL_1_STATIC,
            TestLevel.LEVEL_2_DEPENDENCY,
            TestLevel.LEVEL_3_ASSET,
            TestLevel.LEVEL_4_CONFLICT,
            TestLevel.LEVEL_5_CONFIGURATION,
            TestLevel.LEVEL_6_RUNTIME,
            TestLevel.LEVEL_7_GAMEPLAY,
            TestLevel.LEVEL_8_VISUAL,
            TestLevel.LEVEL_9_ISOLATION
        ]
        score = ConfidenceScore.calculate_compatibility(all_levels)
        self.assertLessEqual(score.value, MAX_COMPATIBILITY_CONFIDENCE)
        self.assertEqual(score.value, MAX_COMPATIBILITY_CONFIDENCE)
        self.assertIn("Capped at max", score.rationale)
