import uuid
# -*- coding: utf-8 -*-
import unittest
import struct
import zlib
from pathlib import Path

from stardew_mod_intel.visual_qa.types import (
    VisualStatus, 
    VisualAnomalyCategory, 
    UserVisualFeedback
)
from stardew_mod_intel.visual_qa.detector import ObjectiveVisualDetector
from stardew_mod_intel.visual_qa.synthesizer import VisualEvidenceSynthesizer
from stardew_mod_intel.visual_qa.feedback_store import UserFeedbackStore
from stardew_mod_intel.asset.operations import CanonicalAssetCategory, AssetPatch, AssetOperationType

class TestVisualQA(unittest.TestCase):
    def setUp(self):
        self.scratch_dir = Path("D:/stardew-valley-mod-intelligence/.storage/evidence/screenshots/unit_tests")
        self.scratch_dir.mkdir(parents=True, exist_ok=True)
        self.fb_store = UserFeedbackStore()

    def _create_dummy_png(self, width: int, height: int, has_magenta: bool = False) -> Path:
        """Helper creating synthetic PNG binary with specified dimensions and optional magenta pixels."""
        p = self.scratch_dir / f"test_{width}x{height}_{'mag' if has_magenta else 'clean'}.png"
        
        # PNG signature
        sig = b"\x89PNG\r\n\x1a\n"
        # IHDR chunk
        ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)  # 8-bit RGB
        ihdr_crc = zlib.crc32(b"IHDR" + ihdr_data)
        ihdr = struct.pack(">I", len(ihdr_data)) + b"IHDR" + ihdr_data + struct.pack(">I", ihdr_crc)

        # Raw scanlines
        raw_lines = bytearray()
        for _ in range(height):
            raw_lines.append(0)  # Filter type 0
            for _ in range(width):
                if has_magenta:
                    raw_lines.extend(b"\xff\x00\xff")  # Magenta
                else:
                    raw_lines.extend(b"\x50\x30\x10")  # Dark wood brown

        compressed = zlib.compress(bytes(raw_lines))
        idat_crc = zlib.crc32(b"IDAT" + compressed)
        idat = struct.pack(">I", len(compressed)) + b"IDAT" + compressed + struct.pack(">I", idat_crc)

        iend_crc = zlib.crc32(b"IEND")
        iend = struct.pack(">I", 0) + b"IEND" + struct.pack(">I", iend_crc)

        p.write_bytes(sig + ihdr + idat + iend)
        return p

    def test_detect_magenta_missing_texture(self):
        """Pure magenta (#FF00FF) placeholder pixels trigger MISSING_TEXTURE anomaly."""
        magenta_png = self._create_dummy_png(32, 32, has_magenta=True)
        findings = ObjectiveVisualDetector.inspect_image_file(magenta_png, CanonicalAssetCategory.FURNITURE)

        mag_findings = [f for f in findings if f.anomaly_category == VisualAnomalyCategory.MISSING_TEXTURE]
        self.assertEqual(len(mag_findings), 1)
        self.assertEqual(mag_findings[0].status, VisualStatus.ANOMALY)
        self.assertGreaterEqual(mag_findings[0].confidence.value, 0.90)

    def test_detect_dimension_mismatch(self):
        """Image with dimensions not divisible by tile grid (16px) triggers DIMENSION_MISMATCH."""
        bad_dim_png = self._create_dummy_png(35, 50, has_magenta=False)
        findings = ObjectiveVisualDetector.inspect_image_file(bad_dim_png, CanonicalAssetCategory.FURNITURE)

        dim_findings = [f for f in findings if f.anomaly_category == VisualAnomalyCategory.DIMENSION_MISMATCH]
        self.assertEqual(len(dim_findings), 1)
        self.assertEqual(dim_findings[0].status, VisualStatus.ANOMALY)
        self.assertIn("violate canonical 16px tile boundary", dim_findings[0].description)

    def test_detect_unexpected_vanilla_persistence(self):
        """Declared replacement where observed hash equals vanilla baseline triggers anomaly."""
        vanilla_hash = "abcdef123456"
        finding = ObjectiveVisualDetector.check_unexpected_vanilla_persistence(
            declared_replacement=True,
            observed_texture_hash=vanilla_hash,
            vanilla_hash=vanilla_hash,
            asset_cat=CanonicalAssetCategory.CHARACTERS
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.status, VisualStatus.ANOMALY)
        self.assertEqual(finding.anomaly_category, VisualAnomalyCategory.UNEXPECTED_VANILLA_ASSET)

    def test_synthesizer_clean_match_is_expected(self):
        """Compliant image with clean pixels is classified as EXPECTED."""
        clean_png = self._create_dummy_png(32, 32, has_magenta=False)
        patches = [AssetPatch("ModA", "Data/Furniture", AssetOperationType.PATCH)]

        findings = VisualEvidenceSynthesizer.synthesize_findings(
            candidate_mod_id="CleanMod",
            screenshot_paths=[clean_png],
            patches=patches,
            categories=[CanonicalAssetCategory.FURNITURE]
        )
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].status, VisualStatus.EXPECTED)
        self.assertGreaterEqual(findings[0].confidence.value, 0.90)

    def test_synthesizer_unverified_is_unknown(self):
        """Patches present but 0 screenshots available is classified as UNKNOWN without false certainty."""
        patches = [AssetPatch("ModA", "Data/Furniture", AssetOperationType.PATCH)]
        findings = VisualEvidenceSynthesizer.synthesize_findings(
            candidate_mod_id="NoScreenshotMod",
            screenshot_paths=[],
            patches=patches,
            categories=[CanonicalAssetCategory.FURNITURE]
        )
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].status, VisualStatus.UNKNOWN)
        self.assertLessEqual(findings[0].confidence.value, 0.50)

    def test_user_feedback_storage_separation(self):
        """User feedback is stored and retrieved independently in user_visual_feedback table."""
        scr_path = f"D:/stardew-valley-mod-intelligence/.storage/evidence/screenshots/sample_{uuid.uuid4().hex[:8]}.png"
        
        fb1 = self.fb_store.record_feedback(scr_path, "LOOKS_CORRECT", "Furniture looks sharp and well-aligned")
        self.assertEqual(fb1.user_verdict, "LOOKS_CORRECT")

        fb2 = self.fb_store.record_feedback(scr_path, "THIS_IS_BROKEN", "Color saturation is bleeding")
        self.assertEqual(fb2.user_verdict, "THIS_IS_BROKEN")

        history = self.fb_store.get_feedback_for_screenshot(scr_path)
        self.assertEqual(len(history), 2)
        verdicts = [h.user_verdict for h in history]
        self.assertIn("LOOKS_CORRECT", verdicts)
        self.assertIn("THIS_IS_BROKEN", verdicts)
