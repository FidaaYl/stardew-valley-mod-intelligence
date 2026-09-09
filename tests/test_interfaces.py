# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from stardew_mod_intel.interfaces.mod_analyzer import IModAnalyzer
from stardew_mod_intel.interfaces.asset_analyzer import IAssetAnalyzer
from stardew_mod_intel.interfaces.runtime_tester import IRuntimeTester

class DummyModAnalyzer(IModAnalyzer):
    def analyze(self, target_path: Path):
        return super().analyze(target_path)

class DummyAssetAnalyzer(IAssetAnalyzer):
    def extract_patches(self, mod_path: Path):
        return super().extract_patches(mod_path)

class DummyRuntimeTester(IRuntimeTester):
    def run_smoke_test(self, candidate_mods):
        return super().run_smoke_test(candidate_mods)

class TestInterfaces(unittest.TestCase):
    def test_mod_analyzer_unimplemented_raises_error(self):
        analyzer = DummyModAnalyzer()
        with self.assertRaises(NotImplementedError):
            analyzer.analyze(Path("dummy"))

    def test_asset_analyzer_unimplemented_raises_error(self):
        analyzer = DummyAssetAnalyzer()
        with self.assertRaises(NotImplementedError):
            analyzer.extract_patches(Path("dummy"))

    def test_runtime_tester_unimplemented_raises_error(self):
        tester = DummyRuntimeTester()
        with self.assertRaises(NotImplementedError):
            tester.run_smoke_test([])
