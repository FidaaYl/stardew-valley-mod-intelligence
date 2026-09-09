# -*- coding: utf-8 -*-
"""Concrete asset analyzer extracting patches from CP, AT, FS, and XNB mods."""
import json
import os
from pathlib import Path
from typing import List
from stardew_mod_intel.interfaces.asset_analyzer import IAssetAnalyzer
from stardew_mod_intel.asset.operations import AssetPatch, AssetOperationType
from stardew_mod_intel.models.common import BoundingBox
from stardew_mod_intel.core.config import get_config
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("asset.analyzer")

class AssetAnalyzer(IAssetAnalyzer):
    """Extracts discrete patch operations from mod directory structures."""

    def extract_patches(self, mod_path: Path) -> List[AssetPatch]:
        config = get_config()
        config.validate_disk_d_path(mod_path)

        if not mod_path.exists():
            return []

        patches: List[AssetPatch] = []
        mod_id = mod_path.name

        # Try to read manifest for unique id
        manifest_p = mod_path / "manifest.json"
        if manifest_p.exists():
            try:
                with open(manifest_p, "r", encoding="utf-8-sig") as f:
                    data = json.load(f)
                    mod_id = data.get("UniqueID") or mod_id
            except Exception:
                pass

        # 1. Inspect Content Patcher content.json
        content_p = mod_path / "content.json"
        if content_p.exists():
            patches.extend(self._extract_cp_patches(content_p, mod_id))

        # 2. Inspect Alternative Textures texture.json
        for root, _, files in os.walk(mod_path):
            for file in files:
                if file.lower() == "texture.json":
                    t_path = Path(root) / file
                    patches.extend(self._extract_at_patches(t_path, mod_id))

        # 3. Inspect Legacy XNB replacements in Content/ structure
        content_folder = mod_path / "Content"
        if content_folder.exists():
            patches.extend(self._extract_xnb_patches(content_folder, mod_id))

        return patches

    def _extract_cp_patches(self, content_path: Path, mod_id: str) -> List[AssetPatch]:
        patches = []
        try:
            with open(content_path, "r", encoding="utf-8-sig") as f:
                data = json.load(f)

            for change in data.get("Changes", []):
                action = change.get("Action", "").strip()
                target = change.get("Target", "").strip().replace("\\", "/")
                if not target:
                    continue

                op = AssetOperationType.UNKNOWN
                box = None
                data_key = None

                if action == "Load":
                    op = AssetOperationType.REPLACE
                elif action == "EditImage":
                    op = AssetOperationType.OVERLAY
                    to_area = change.get("ToArea")
                    if isinstance(to_area, dict):
                        box = BoundingBox(
                            x=int(to_area.get("X", 0)),
                            y=int(to_area.get("Y", 0)),
                            width=int(to_area.get("Width", 16)),
                            height=int(to_area.get("Height", 16))
                        )
                elif action == "EditData":
                    entries = change.get("Entries", {})
                    fields = change.get("Fields", {})
                    if entries:
                        # Extract first key or summarize
                        for k in entries.keys():
                            patches.append(AssetPatch(
                                mod_unique_id=mod_id,
                                target_asset_path=target,
                                operation=AssetOperationType.ADD if "data/" in target.lower() else AssetOperationType.PATCH,
                                data_key=str(k)
                            ))
                        continue
                    elif fields:
                        for k in fields.keys():
                            patches.append(AssetPatch(
                                mod_unique_id=mod_id,
                                target_asset_path=target,
                                operation=AssetOperationType.PATCH,
                                data_key=str(k)
                            ))
                        continue
                    else:
                        op = AssetOperationType.PATCH

                patches.append(AssetPatch(
                    mod_unique_id=mod_id,
                    target_asset_path=target,
                    operation=op,
                    target_area=box,
                    data_key=data_key
                ))

        except Exception as e:
            logger.warning(f"Failed to extract CP patches from '{content_path}': {e}")

        return patches

    def _extract_at_patches(self, texture_path: Path, mod_id: str) -> List[AssetPatch]:
        patches = []
        try:
            with open(texture_path, "r", encoding="utf-8-sig") as f:
                data = json.load(f)
            item_name = data.get("ItemName", "UnknownItem")
            # AT targets typically Data/Furniture or TileSheets/Craftables
            patches.append(AssetPatch(
                mod_unique_id=mod_id,
                target_asset_path=f"AlternativeTextures/{item_name}",
                operation=AssetOperationType.ALTERNATIVE,
                data_key=item_name
            ))
        except Exception:
            pass
        return patches

    def _extract_xnb_patches(self, content_folder: Path, mod_id: str) -> List[AssetPatch]:
        patches = []
        for root, _, files in os.walk(content_folder):
            for file in files:
                if file.lower().endswith(".xnb"):
                    p = Path(root) / file
                    rel = p.relative_to(content_folder)
                    canon = str(rel.with_suffix("")).replace("\\", "/")
                    patches.append(AssetPatch(
                        mod_unique_id=mod_id,
                        target_asset_path=canon,
                        operation=AssetOperationType.REPLACE
                    ))
        return patches
