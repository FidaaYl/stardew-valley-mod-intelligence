# -*- coding: utf-8 -*-
"""Asset Intelligence Graph and multi-layer provenance index."""
from typing import Dict, List, Set, Optional, Any
from collections import defaultdict
from stardew_mod_intel.asset.operations import (
    AssetPatch, 
    AssetOperationType, 
    CanonicalAssetCategory, 
    CanonicalAsset
)
from stardew_mod_intel.asset.provenance import AssetProvenanceChain, FinalOwnershipReport
from stardew_mod_intel.models.common import BoundingBox

class AssetGraph:
    """Multi-directional index mapping canonical assets to their mod modifications."""

    def __init__(self):
        self._assets: Dict[str, CanonicalAsset] = {}                 # canonical_path -> CanonicalAsset
        self._patches: Dict[str, List[AssetPatch]] = defaultdict(list) # canonical_path -> list of patches
        self._mod_patches: Dict[str, List[AssetPatch]] = defaultdict(list) # mod_id -> list of patches
        self._categories: Dict[CanonicalAssetCategory, Set[str]] = defaultdict(set) # category -> set of paths

    def register_asset(self, asset: CanonicalAsset) -> None:
        self._assets[asset.canonical_path] = asset
        self._categories[asset.category].add(asset.canonical_path)

    def add_patch(self, patch: AssetPatch) -> None:
        """Index an asset modification action."""
        p_canon = patch.target_asset_path.replace("\\", "/")
        if p_canon not in self._assets:
            cat = CanonicalAssetCategory.from_asset_path(p_canon)
            self._assets[p_canon] = CanonicalAsset(canonical_path=p_canon, category=cat)
            self._categories[cat].add(p_canon)

        self._patches[p_canon].append(patch)
        self._mod_patches[patch.mod_unique_id].append(patch)

    def get_provenance_chain(self, asset_path: str) -> AssetProvenanceChain:
        """Reconstruct the full linear provenance stack for an asset."""
        p_canon = asset_path.replace("\\", "/")
        asset = self._assets.get(p_canon)
        cat = asset.category if asset else CanonicalAssetCategory.from_asset_path(p_canon)
        
        chain = AssetProvenanceChain(asset_path=p_canon, category=cat)
        for patch in self._patches.get(p_canon, []):
            chain.add_layer(patch)
        return chain

    def get_mods_touching_asset(self, asset_path: str) -> List[str]:
        p_canon = asset_path.replace("\\", "/")
        return list({p.mod_unique_id for p in self._patches.get(p_canon, [])})

    def get_assets_by_mod(self, mod_unique_id: str) -> List[str]:
        return list({p.target_asset_path for p in self._mod_patches.get(mod_unique_id, [])})

    def compare_mods(self, mod_a_id: str, mod_b_id: str) -> Dict[str, Any]:
        """
        Deep semantic comparison between two mods.
        Strictly distinguishes:
          1. Shared category (e.g. both edit crops)
          2. Shared asset (e.g. both touch Data/Crops)
          3. Shared sub-element / collision (e.g. both touch key 472 or overlapping sprite coords)
        """
        patches_a = self._mod_patches.get(mod_a_id, [])
        patches_b = self._mod_patches.get(mod_b_id, [])

        assets_a = {p.target_asset_path.replace("\\", "/") for p in patches_a}
        assets_b = {p.target_asset_path.replace("\\", "/") for p in patches_b}

        cats_a = {CanonicalAssetCategory.from_asset_path(a) for a in assets_a}
        cats_b = {CanonicalAssetCategory.from_asset_path(b) for b in assets_b}

        shared_categories = sorted(list(cats_a.intersection(cats_b)), key=lambda c: c.value)
        shared_assets = sorted(list(assets_a.intersection(assets_b)))

        collisions = []
        coexisting_shared_assets = []

        for asset_path in shared_assets:
            p_a_list = [p for p in patches_a if p.target_asset_path.replace("\\", "/") == asset_path]
            p_b_list = [p for p in patches_b if p.target_asset_path.replace("\\", "/") == asset_path]

            has_collision = False
            for pa in p_a_list:
                for pb in p_b_list:
                    # 1. Total file replacement collision
                    if pa.operation == AssetOperationType.REPLACE or pb.operation == AssetOperationType.REPLACE:
                        has_collision = True
                        collisions.append({
                            "asset_path": asset_path,
                            "type": "EXCLUSIVE_REPLACE_COLLISION",
                            "detail": f"One or both mods fully replace '{asset_path}' destructively."
                        })
                    # 2. Data key collision
                    elif pa.data_key and pb.data_key:
                        if pa.data_key.lower() == pb.data_key.lower():
                            has_collision = True
                            collisions.append({
                                "asset_path": asset_path,
                                "type": "DATA_KEY_COLLISION",
                                "detail": f"Both mods modify identical dictionary key '{pa.data_key}'."
                            })
                    # 3. 2D Bounding box sprite collision
                    elif pa.target_area and pb.target_area:
                        if pa.target_area.intersects(pb.target_area):
                            overlap = pa.target_area.intersection_area(pb.target_area)
                            has_collision = True
                            collisions.append({
                                "asset_path": asset_path,
                                "type": "SPRITE_BOUNDS_OVERLAP",
                                "detail": f"Sprite patches overlap at [{overlap.x},{overlap.y},{overlap.width}x{overlap.height}]."
                            })

            if not has_collision:
                coexisting_shared_assets.append(asset_path)

        return {
            "mod_a": mod_a_id,
            "mod_b": mod_b_id,
            "shares_category": len(shared_categories) > 0,
            "shared_categories": [c.value for c in shared_categories],
            "shares_exact_assets": len(shared_assets) > 0,
            "shared_assets": shared_assets,
            "coexisting_shared_assets": coexisting_shared_assets,
            "has_collision": len(collisions) > 0,
            "collisions": collisions
        }
