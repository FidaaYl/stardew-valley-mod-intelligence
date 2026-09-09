# -*- coding: utf-8 -*-
import unittest
from stardew_mod_intel.asset.operations import (
    AssetPatch, 
    AssetOperationType, 
    CanonicalAssetCategory
)
from stardew_mod_intel.asset.provenance import AssetProvenanceChain
from stardew_mod_intel.asset.graph import AssetGraph
from stardew_mod_intel.models.common import BoundingBox

class TestAssetProvenance(unittest.TestCase):
    def setUp(self):
        self.graph = AssetGraph()

    def test_distinct_crop_additions_no_collision(self):
        """Two crop mods adding distinct keys into Data/Crops must NOT collide."""
        p1 = AssetPatch(
            mod_unique_id="ModA.MysticCrops",
            target_asset_path="Data/Crops",
            operation=AssetOperationType.ADD,
            data_key="MysticMelon"
        )
        p2 = AssetPatch(
            mod_unique_id="ModB.Starberry",
            target_asset_path="Data/Crops",
            operation=AssetOperationType.ADD,
            data_key="Starberry"
        )
        self.graph.add_patch(p1)
        self.graph.add_patch(p2)

        cmp_res = self.graph.compare_mods("ModA.MysticCrops", "ModB.Starberry")
        self.assertTrue(cmp_res["shares_category"], "Both mods share the CROPS category")
        self.assertTrue(cmp_res["shares_exact_assets"], "Both mods touch Data/Crops")
        self.assertFalse(cmp_res["has_collision"], "Distinct keys must NOT produce a collision")
        self.assertIn("Data/Crops", cmp_res["coexisting_shared_assets"])

    def test_colliding_crop_key_modification(self):
        """Two mods modifying the exact same Parsnip key 472 MUST collide."""
        p1 = AssetPatch(
            mod_unique_id="ModA.CropTweaks",
            target_asset_path="Data/Crops",
            operation=AssetOperationType.PATCH,
            data_key="472"
        )
        p2 = AssetPatch(
            mod_unique_id="ModB.OverhaulCrops",
            target_asset_path="Data/Crops",
            operation=AssetOperationType.PATCH,
            data_key="472"
        )
        self.graph.add_patch(p1)
        self.graph.add_patch(p2)

        cmp_res = self.graph.compare_mods("ModA.CropTweaks", "ModB.OverhaulCrops")
        self.assertTrue(cmp_res["has_collision"], "Identical key must produce a collision")
        self.assertEqual(cmp_res["collisions"][0]["type"], "DATA_KEY_COLLISION")

    def test_same_category_different_farmhouse_assets_coexist(self):
        """One mod modifying farmhouse interior map and another modifying exterior building coexist."""
        p1 = AssetPatch(
            mod_unique_id="DaisyNiko.RusticFarmhouseMap",
            target_asset_path="Maps/FarmHouse",
            operation=AssetOperationType.REPLACE
        )
        p2 = AssetPatch(
            mod_unique_id="Author.FarmhouseBuildingExterior",
            target_asset_path="Buildings/FarmHouse",
            operation=AssetOperationType.OVERLAY,
            target_area=BoundingBox(0, 0, 64, 64)
        )
        self.graph.add_patch(p1)
        self.graph.add_patch(p2)

        cmp_res = self.graph.compare_mods("DaisyNiko.RusticFarmhouseMap", "Author.FarmhouseBuildingExterior")
        self.assertTrue(cmp_res["shares_category"], "Both mods share the FARMHOUSE category")
        self.assertFalse(cmp_res["shares_exact_assets"], "They touch completely different assets")
        self.assertFalse(cmp_res["has_collision"], "They must coexist safely without collision")

    def test_destructive_map_replacement_collision(self):
        """Two mods both attempting to replace Maps/FarmHouse MUST collide."""
        p1 = AssetPatch(
            mod_unique_id="ModA.MapOverhaul",
            target_asset_path="Maps/FarmHouse",
            operation=AssetOperationType.REPLACE
        )
        p2 = AssetPatch(
            mod_unique_id="ModB.MinimalistFarmhouse",
            target_asset_path="Maps/FarmHouse",
            operation=AssetOperationType.REPLACE
        )
        self.graph.add_patch(p1)
        self.graph.add_patch(p2)

        cmp_res = self.graph.compare_mods("ModA.MapOverhaul", "ModB.MinimalistFarmhouse")
        self.assertTrue(cmp_res["has_collision"])
        self.assertEqual(cmp_res["collisions"][0]["type"], "EXCLUSIVE_REPLACE_COLLISION")

    def test_sprite_patches_non_overlapping_vs_overlapping(self):
        """Sprite bounding box overlap math (Ra ∩ Rb ≠ ∅)."""
        # Non-overlapping
        p1 = AssetPatch("ModA", "LooseSprites/Cursors", AssetOperationType.OVERLAY, target_area=BoundingBox(0, 0, 16, 16))
        p2 = AssetPatch("ModB", "LooseSprites/Cursors", AssetOperationType.OVERLAY, target_area=BoundingBox(32, 32, 16, 16))
        self.graph.add_patch(p1)
        self.graph.add_patch(p2)

        cmp_res1 = self.graph.compare_mods("ModA", "ModB")
        self.assertFalse(cmp_res1["has_collision"], "Disjoint sprite areas must not collide")

        # Overlapping
        p3 = AssetPatch("ModC", "LooseSprites/Cursors", AssetOperationType.OVERLAY, target_area=BoundingBox(8, 8, 16, 16))
        self.graph.add_patch(p3)

        cmp_res2 = self.graph.compare_mods("ModA", "ModC")
        self.assertTrue(cmp_res2["has_collision"], "Intersecting sprite bounding boxes must collide")
        self.assertEqual(cmp_res2["collisions"][0]["type"], "SPRITE_BOUNDS_OVERLAP")

    def test_alternative_textures_non_destructive(self):
        """Alternative Textures registers variants without destructive collision."""
        at_patch = AssetPatch(
            mod_unique_id="Artist.RetroBeds",
            target_asset_path="AlternativeTextures/Bed",
            operation=AssetOperationType.ALTERNATIVE,
            data_key="Bed"
        )
        self.graph.add_patch(at_patch)

        chain = self.graph.get_provenance_chain("AlternativeTextures/Bed")
        ownership = chain.determine_final_ownership()
        self.assertFalse(ownership.destructive_override_occurred)
        self.assertIn("variant:Artist.RetroBeds", ownership.sub_element_owners)

    def test_provenance_chain_linear_stack_formatting(self):
        """Verify full linear transformation stack: Vanilla -> Mod A -> Mod B."""
        chain = AssetProvenanceChain(asset_path="Maps/FarmHouse", category=CanonicalAssetCategory.FARMHOUSE)
        chain.add_layer(AssetPatch("ModA.BaseInteriors", "Maps/FarmHouse", AssetOperationType.REPLACE))
        chain.add_layer(AssetPatch("ModB.RugDecor", "Maps/FarmHouse", AssetOperationType.OVERLAY, target_area=BoundingBox(10, 10, 16, 16)))

        diagram = chain.format_provenance_diagram()
        self.assertIn("Vanilla (Base Baseline)", diagram)
        self.assertIn("ModA.BaseInteriors [REPLACE]", diagram)
        self.assertIn("ModB.RugDecor [OVERLAY]", diagram)

        ownership = chain.determine_final_ownership()
        self.assertEqual(ownership.final_owner_mod_id, "ModA.BaseInteriors")
        self.assertTrue(ownership.destructive_override_occurred)

    def test_ambiguous_patch_marked_unknown(self):
        """Ensure system does not claim perfect understanding when an operation cannot be resolved."""
        p_unknown = AssetPatch(
            mod_unique_id="ModX.Mysterious",
            target_asset_path="Maps/UnknownAsset",
            operation=AssetOperationType.UNKNOWN,
            is_resolved=False
        )
        self.graph.add_patch(p_unknown)

        chain = self.graph.get_provenance_chain("Maps/UnknownAsset")
        ownership = chain.determine_final_ownership()
        self.assertTrue(ownership.is_ambiguous, "Ambiguous patch must set is_ambiguous=True")
