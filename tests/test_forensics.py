# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from stardew_mod_intel.forensics.analyzer import ModForensicsAnalyzer
from stardew_mod_intel.models.mod import InstallationType, ModCategory
from stardew_mod_intel.models.common import EpistemicStatus
from stardew_mod_intel.core.errors import SandboxSecurityError

class TestModForensics(unittest.TestCase):
    def setUp(self):
        self.fixtures_dir = Path(r"D:\stardew-valley-mod-intelligence\fixtures\mock_mods")
        self.analyzer = ModForensicsAnalyzer()

    def test_scan_content_patcher_mod(self):
        cp_path = self.fixtures_dir / "mock_cp_furniture"
        analysis = self.analyzer.analyze(cp_path)
        
        self.assertIsNotNone(analysis.manifest)
        self.assertEqual(analysis.manifest.unique_id, "DaisyNiko.RusticFurniture")
        self.assertEqual(analysis.installation_mechanism, InstallationType.CONTENT_PATCHER_PACK)
        self.assertIn(ModCategory.FURNITURE, analysis.categories)
        self.assertTrue(len(analysis.files_by_type["manifests"]) > 0)
        self.assertTrue(len(analysis.files_by_type["images"]) > 0)
        self.assertTrue(len(analysis.documentation_files) > 0)
        self.assertGreater(analysis.confidence.value, 0.90)

    def test_scan_alternative_textures_mod(self):
        at_path = self.fixtures_dir / "mock_at_pack"
        analysis = self.analyzer.analyze(at_path)
        
        self.assertIsNotNone(analysis.manifest)
        self.assertEqual(analysis.manifest.unique_id, "Artist.RetroBeds")
        self.assertEqual(analysis.installation_mechanism, InstallationType.ALTERNATIVE_TEXTURES_PACK)
        self.assertTrue(len(analysis.files_by_type["images"]) > 0)

    def test_scan_fashion_sense_mod(self):
        fs_path = self.fixtures_dir / "mock_fs_hair"
        analysis = self.analyzer.analyze(fs_path)
        
        self.assertIsNotNone(analysis.manifest)
        self.assertEqual(analysis.manifest.unique_id, "Stylist.CozyHair")
        self.assertEqual(analysis.installation_mechanism, InstallationType.FASHION_SENSE_PACK)
        self.assertIn(ModCategory.HAIRSTYLES, analysis.categories)

    def test_scan_smapi_csharp_mod(self):
        smapi_path = self.fixtures_dir / "mock_smapi_csharp"
        analysis = self.analyzer.analyze(smapi_path)
        
        self.assertIsNotNone(analysis.manifest)
        self.assertEqual(analysis.manifest.unique_id, "Coder.AutomationCore")
        self.assertEqual(analysis.installation_mechanism, InstallationType.SMAPI_STANDARD)
        self.assertTrue(len(analysis.files_by_type["dlls"]) > 0)

    def test_scan_legacy_xnb_mod(self):
        xnb_path = self.fixtures_dir / "mock_legacy_xnb"
        analysis = self.analyzer.analyze(xnb_path)
        
        self.assertIsNone(analysis.manifest, "Legacy XNB mod should have no manifest")
        self.assertEqual(analysis.installation_mechanism, InstallationType.MANUAL_XNB)
        self.assertTrue(len(analysis.files_by_type["xnbs"]) > 0)
        self.assertTrue(len(analysis.documentation_files) > 0)

    def test_scan_nested_wrapper_zip(self):
        nested_zip = self.fixtures_dir / "mock_nested_wrapper.zip"
        analysis = self.analyzer.analyze(nested_zip)
        
        self.assertIsNotNone(analysis.manifest)
        self.assertEqual(analysis.manifest.unique_id, "Decorator.DecorMod")
        self.assertEqual(analysis.installation_mechanism, InstallationType.CONTENT_PATCHER_PACK)
        # Verify normalized mod root points to inner folder with manifest
        self.assertEqual(analysis.mod_root.name, "DecorMod")

    def test_scan_multimodule_bundle_zip(self):
        bundle_zip = self.fixtures_dir / "mock_multimodule_bundle.zip"
        analysis = self.analyzer.analyze(bundle_zip)
        
        self.assertTrue(len(analysis.nested_components) >= 2, "Should decompose into 2 sub-components")
        unique_ids = [sub.manifest.unique_id for sub in analysis.nested_components if sub.manifest]
        self.assertIn("Florist.FloralBeds.CP", unique_ids)
        self.assertIn("Florist.FloralBeds.AT", unique_ids)

    def test_scan_unknown_empty_mod(self):
        unknown_path = self.fixtures_dir / "mock_unknown_empty"
        analysis = self.analyzer.analyze(unknown_path)
        
        self.assertIsNone(analysis.manifest)
        self.assertEqual(analysis.installation_mechanism, InstallationType.UNKNOWN)
        self.assertIn(ModCategory.UNKNOWN, analysis.categories)
        self.assertLessEqual(analysis.confidence.value, 0.40)
