# -*- coding: utf-8 -*-
import unittest
from stardew_mod_intel.models.common import Semver, BoundingBox, EpistemicStatus
from stardew_mod_intel.models.mod import ModManifest, InstallationType, ModCategory
from stardew_mod_intel.core.errors import ValidationError

class TestModels(unittest.TestCase):
    def test_semver_parsing_and_comparison(self):
        v1 = Semver.parse("1.5.6")
        v2 = Semver.parse("1.6.0")
        v3 = Semver.parse("v2.0.0-beta.1")
        
        self.assertEqual(str(v1), "1.5.6")
        self.assertTrue(v1 < v2)
        self.assertTrue(v2 < v3)
        self.assertEqual(v3.prerelease, "beta.1")

    def test_invalid_semver_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            Semver.parse("invalid_version")

    def test_bounding_box_intersection_math(self):
        box1 = BoundingBox(x=0, y=0, width=32, height=32)
        box2 = BoundingBox(x=16, y=16, width=32, height=32)
        box3 = BoundingBox(x=64, y=64, width=16, height=16)

        self.assertTrue(box1.intersects(box2), "box1 and box2 should overlap")
        self.assertFalse(box1.intersects(box3), "box1 and box3 should not overlap")
        
        overlap = box1.intersection_area(box2)
        self.assertIsNotNone(overlap)
        self.assertEqual(overlap.x, 16)
        self.assertEqual(overlap.y, 16)
        self.assertEqual(overlap.width, 16)
        self.assertEqual(overlap.height, 16)

    def test_mod_manifest_creation(self):
        manifest = ModManifest(
            unique_id="Author.CoolFurniture",
            name="Cool Furniture Mod",
            author="Author",
            version=Semver.parse("1.2.0"),
            installation_type=InstallationType.CONTENT_PATCHER_PACK,
            categories=[ModCategory.FURNITURE]
        )
        self.assertEqual(manifest.unique_id, "Author.CoolFurniture")
        self.assertEqual(manifest.categories[0], ModCategory.FURNITURE)
