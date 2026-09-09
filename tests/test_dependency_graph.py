# -*- coding: utf-8 -*-
import unittest
from stardew_mod_intel.models.common import Semver
from stardew_mod_intel.models.mod import ModManifest, InstallationType
from stardew_mod_intel.models.dependency import DependencyRequirement
from stardew_mod_intel.dependency.graph import DependencyGraph

class TestDependencyGraph(unittest.TestCase):
    def setUp(self):
        self.graph = DependencyGraph()

        self.cp_manifest = ModManifest(
            unique_id="Pathoschild.ContentPatcher",
            name="Content Patcher",
            author="Pathoschild",
            version=Semver(2, 3, 0),
            installation_type=InstallationType.SMAPI_STANDARD
        )

        self.furniture_manifest = ModManifest(
            unique_id="Author.CoolFurniture",
            name="Cool Furniture",
            author="Author",
            version=Semver(1, 0, 0),
            installation_type=InstallationType.CONTENT_PATCHER_PACK,
            content_pack_for="Pathoschild.ContentPatcher"
        )

        self.decor_manifest = ModManifest(
            unique_id="Author.DecorExpansion",
            name="Decor Expansion",
            author="Author",
            version=Semver(1, 2, 0),
            installation_type=InstallationType.CONTENT_PATCHER_PACK,
            content_pack_for="Pathoschild.ContentPatcher"
        )

        self.graph.add_mod(self.cp_manifest)
        self.graph.add_mod(self.furniture_manifest)
        self.graph.add_mod(self.decor_manifest)

        # Decor Expansion also requires CoolFurniture (chain: Decor -> Furniture -> CP)
        self.graph.add_dependency(DependencyRequirement(
            source_mod_unique_id="Author.DecorExpansion",
            target_mod_unique_id="Author.CoolFurniture",
            is_required=True
        ))

    def test_what_does_this_mod_require(self):
        # DecorExpansion requires CoolFurniture and ContentPatcher
        deps = self.graph.get_dependencies("Author.DecorExpansion", transitive=True)
        dep_ids = {d.target_mod_unique_id for d in deps}
        self.assertIn("Author.CoolFurniture", dep_ids)
        self.assertIn("Pathoschild.ContentPatcher", dep_ids)

    def test_what_requires_this_mod(self):
        # ContentPatcher is required by CoolFurniture and DecorExpansion
        dependents = self.graph.get_dependents("Pathoschild.ContentPatcher", transitive=True)
        self.assertIn("author.coolfurniture", dependents)
        self.assertIn("author.decorexpansion", dependents)

    def test_is_anything_missing(self):
        # All required are present
        missing = self.graph.find_missing_dependencies()
        self.assertEqual(len(missing), 0)

        # Add mod requiring non-existent library
        orphan_manifest = ModManifest(
            unique_id="Author.OrphanMod",
            name="Orphan Mod",
            author="Author",
            version=Semver(1, 0, 0),
            installation_type=InstallationType.SMAPI_STANDARD
        )
        self.graph.add_mod(orphan_manifest)
        self.graph.add_dependency(DependencyRequirement(
            source_mod_unique_id="Author.OrphanMod",
            target_mod_unique_id="Missing.Framework",
            is_required=True
        ))

        missing = self.graph.find_missing_dependencies()
        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0]["missing_target_id"], "Missing.Framework")

    def test_topological_load_order(self):
        order = self.graph.compute_topological_order()
        self.assertFalse(order.has_cycle)
        
        # In load order, ContentPatcher must come before CoolFurniture, and CoolFurniture before DecorExpansion
        cp_idx = order.ordered_unique_ids.index("Pathoschild.ContentPatcher")
        furn_idx = order.ordered_unique_ids.index("Author.CoolFurniture")
        decor_idx = order.ordered_unique_ids.index("Author.DecorExpansion")

        self.assertLess(cp_idx, furn_idx, "Content Patcher must load before Cool Furniture")
        self.assertLess(furn_idx, decor_idx, "Cool Furniture must load before Decor Expansion")

    def test_circular_dependency_cycle_detection(self):
        cyclic_graph = DependencyGraph()
        m_a = ModManifest(unique_id="ModA", name="A", author="X", version=Semver(1,0,0), installation_type=InstallationType.SMAPI_STANDARD)
        m_b = ModManifest(unique_id="ModB", name="B", author="X", version=Semver(1,0,0), installation_type=InstallationType.SMAPI_STANDARD)
        m_c = ModManifest(unique_id="ModC", name="C", author="X", version=Semver(1,0,0), installation_type=InstallationType.SMAPI_STANDARD)

        cyclic_graph.add_mod(m_a)
        cyclic_graph.add_mod(m_b)
        cyclic_graph.add_mod(m_c)

        # A -> B -> C -> A
        cyclic_graph.add_dependency(DependencyRequirement("ModA", "ModB", is_required=True))
        cyclic_graph.add_dependency(DependencyRequirement("ModB", "ModC", is_required=True))
        cyclic_graph.add_dependency(DependencyRequirement("ModC", "ModA", is_required=True))

        order = cyclic_graph.compute_topological_order()
        self.assertTrue(order.has_cycle, "Should detect circular dependency cycle")
        self.assertTrue(len(order.cycle_members) >= 3)
        self.assertIn("moda", order.cycle_members)
        self.assertIn("modb", order.cycle_members)
        self.assertIn("modc", order.cycle_members)

    def test_version_constraint_mismatch(self):
        # Mod requires CP >= 3.0.0, but installed CP is 2.3.0
        self.graph.add_dependency(DependencyRequirement(
            source_mod_unique_id="Author.CoolFurniture",
            target_mod_unique_id="Pathoschild.ContentPatcher",
            version_constraint=">= 3.0.0",
            is_required=True
        ))
        issues = self.graph.check_version_compatibility(
            target_game_version=Semver(1, 6, 8),
            target_smapi_version=Semver(4, 1, 0)
        )
        self.assertTrue(any(i["issue_type"] == "VERSION_CONSTRAINT_MISMATCH" for i in issues))

    def test_pytk_obsolete_in_game_1_6(self):
        pytk_manifest = ModManifest(
            unique_id="Platonymous.PyTK",
            name="PyTK",
            author="Platonymous",
            version=Semver(1, 24, 0),
            installation_type=InstallationType.SMAPI_STANDARD
        )
        self.graph.add_mod(pytk_manifest)

        # Check in SV 1.6
        issues = self.graph.check_version_compatibility(
            target_game_version=Semver(1, 6, 8),
            target_smapi_version=Semver(4, 1, 0)
        )
        self.assertTrue(any("PyTK is completely obsolete" in i["detail"] for i in issues))

    def test_conflicts_detection(self):
        mod_x = ModManifest(unique_id="ModX", name="X", author="A", version=Semver(1,0,0), installation_type=InstallationType.SMAPI_STANDARD)
        mod_y = ModManifest(unique_id="ModY", name="Y", author="B", version=Semver(1,0,0), installation_type=InstallationType.SMAPI_STANDARD)
        self.graph.add_mod(mod_x)
        self.graph.add_mod(mod_y)

        # ModX declares ModY incompatible
        self.graph.add_dependency(DependencyRequirement(
            source_mod_unique_id="ModX",
            target_mod_unique_id="ModY",
            is_incompatible=True
        ))

        conflicts = self.graph.find_conflicts()
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0]["primary_mod"], "ModX")
        self.assertEqual(conflicts[0]["conflicting_mod"], "ModY")
