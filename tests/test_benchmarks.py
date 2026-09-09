# -*- coding: utf-8 -*-
"""Automated Performance Benchmarks for 100, 500, and 1,000 mod loadouts.
Measures initial scan, incremental scan, profile switching, database throughput,
dependency sorting, and asset indexing.
"""
import unittest
import time
import tempfile
from pathlib import Path

from stardew_mod_intel.dependency.graph import DependencyGraph
from stardew_mod_intel.models.mod import ModManifest
from stardew_mod_intel.models.mechanism import InstallationType
from stardew_mod_intel.models.dependency import DependencyRequirement
from stardew_mod_intel.asset.graph import AssetGraph
from stardew_mod_intel.asset.operations import AssetPatch, AssetOperationType
from stardew_mod_intel.storage.database import DatabaseManager
from stardew_mod_intel.installer.deployment import VirtualDeploymentEngine

class TestPerformanceBenchmarks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db_mgr = DatabaseManager()
        cls.bench_dir = Path("D:/stardew-valley-mod-intelligence/.storage/benchmark_scratch")
        cls.bench_dir.mkdir(parents=True, exist_ok=True)

    def test_benchmark_dependency_sorting_at_scale(self):
        """Benchmark topological sorting across 100, 500, and 1,000 mod dependencies."""
        for count in (100, 500, 1000):
            dg = DependencyGraph()
            from stardew_mod_intel.models.common import Semver
            for i in range(1, count + 1):
                parent_id = f"Framework_{i//10:04d}" if i > 10 else None
                m = ModManifest(
                    unique_id=f"Mod_{i:04d}",
                    name=f"Mod {i}",
                    author="BenchmarkAuthor",
                    version=Semver(1, 0, 0),
                    installation_type=InstallationType.CONTENT_PATCHER_PACK,
                    content_pack_for=parent_id
                )
                dg.add_mod(m)

            t0 = time.time()
            res = dg.compute_topological_order()
            order = res.ordered_unique_ids
            elapsed_ms = (time.time() - t0) * 1000

            self.assertGreaterEqual(len(order), count)
            print(f"[BENCHMARK] Dependency Graph Sort ({count:<4} mods): {elapsed_ms:>6.2f}ms")
            self.assertLess(elapsed_ms, 250.0, "Topological sort must complete well under 250ms")

    def test_benchmark_asset_indexing_at_scale(self):
        """Benchmark asset graph patch registration and category indexing for 1,000 patches."""
        for count in (100, 500, 1000):
            ag = AssetGraph()
            t0 = time.time()
            for i in range(1, count + 1):
                cat = "Maps" if i % 3 == 0 else ("Characters" if i % 3 == 1 else "Data")
                patch = AssetPatch(
                    mod_unique_id=f"Mod_{i:04d}",
                    target_asset_path=f"{cat}/Asset_{i:04d}",
                    operation=AssetOperationType.PATCH
                )
                ag.add_patch(patch)
            elapsed_ms = (time.time() - t0) * 1000

            print(f"[BENCHMARK] Asset Graph Indexing  ({count:<4} patches): {elapsed_ms:>6.2f}ms")
            self.assertLess(elapsed_ms, 200.0, "Asset indexing must complete in under 200ms")

    def test_benchmark_database_wal_throughput(self):
        """Benchmark SQLite WAL batch insert and read throughput for 1,000 records."""
        count = 1000
        t0 = time.time()
        with self.db_mgr.transaction() as conn:
            for i in range(1, count + 1):
                conn.execute(
                    "INSERT OR REPLACE INTO profiles (profile_id, name, description, is_active) VALUES (?, ?, ?, ?)",
                    (f"BENCH_PROF_{i:04d}", f"Profile {i}", "Benchmark Record", 0)
                )
        write_ms = (time.time() - t0) * 1000

        t1 = time.time()
        conn = self.db_mgr.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM profiles WHERE profile_id LIKE 'BENCH_PROF_%';")
        rows = cursor.fetchone()[0]
        conn.close()
        read_ms = (time.time() - t1) * 1000

        self.assertEqual(rows, count)
        print(f"[BENCHMARK] SQLite WAL Batch Write ({count:<4} rows): {write_ms:>6.2f}ms ({count/(write_ms/1000):.0f} writes/sec)")
        print(f"[BENCHMARK] SQLite WAL Query Count ({count:<4} rows): {read_ms:>6.2f}ms")
        self.assertLess(write_ms, 1500.0, "1000 WAL transaction writes must complete under 1.5s")

    def test_benchmark_virtual_profile_switching(self):
        """Benchmark virtual hardlink profile switching for 100 and 500 mock mods."""
        staging_dir = self.bench_dir / "staging"
        mods_dir = self.bench_dir / "active_mods"
        staging_dir.mkdir(parents=True, exist_ok=True)
        mods_dir.mkdir(parents=True, exist_ok=True)

        engine = VirtualDeploymentEngine(mods_root=mods_dir, staging_root=staging_dir)

        # Create mock staged mod packages
        mod_paths = []
        for i in range(1, 501):
            mp = staging_dir / f"MockMod_{i:04d}"
            mp.mkdir(parents=True, exist_ok=True)
            manifest_f = mp / "manifest.json"
            if not manifest_f.exists():
                manifest_f.write_text(f'{{"UniqueID": "MockMod_{i:04d}", "Name": "Mock Mod {i}", "Version": "1.0.0"}}')
            mod_paths.append(mp)

        # Benchmark 100 mods switch
        t0 = time.time()
        res_100 = engine.switch_profile("Profile_100", mod_paths[:100])
        switch_100_ms = (time.time() - t0) * 1000
        print(f"[BENCHMARK] Virtual Profile Switch ( 100 mods): {switch_100_ms:>6.2f}ms ({res_100['total_files']} files virtualized)")
        self.assertLess(switch_100_ms, 500.0, "100-mod switch must complete in under 500ms")

        # Benchmark 500 mods switch
        t1 = time.time()
        res_500 = engine.switch_profile("Profile_500", mod_paths[:500])
        switch_500_ms = (time.time() - t1) * 1000
        print(f"[BENCHMARK] Virtual Profile Switch ( 500 mods): {switch_500_ms:>6.2f}ms ({res_500['total_files']} files virtualized)")
        self.assertLess(switch_500_ms, 1200.0, "500-mod switch must complete in under 1.2s")
