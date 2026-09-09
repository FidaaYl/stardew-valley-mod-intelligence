# -*- coding: utf-8 -*-
"""Deterministic parsers for SMAPI manifest.json, CP content.json, AT texture.json, etc."""
import json
from pathlib import Path
from typing import Optional, Dict, Any, Tuple
from stardew_mod_intel.models.mod import ModManifest, InstallationType, ModCategory
from stardew_mod_intel.models.common import Semver
from stardew_mod_intel.core.errors import ManifestParseError

class ManifestParser:
    """Extracts and normalizes mod metadata from manifest files."""

    @classmethod
    def parse_smapi_manifest(cls, manifest_path: Path) -> ModManifest:
        if not manifest_path.exists():
            raise ManifestParseError(f"manifest.json not found at '{manifest_path}'")

        try:
            with open(manifest_path, "r", encoding="utf-8-sig") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise ManifestParseError(f"Malformed JSON in manifest '{manifest_path}': {e}")
        except Exception as e:
            raise ManifestParseError(f"Failed to read manifest '{manifest_path}': {e}")

        # Validate mandatory fields per SMAPI specification
        unique_id = data.get("UniqueID") or data.get("uniqueID") or data.get("UniqueId")
        if not unique_id or not isinstance(unique_id, str):
            raise ManifestParseError(f"Missing mandatory 'UniqueID' string in '{manifest_path}'")

        name = data.get("Name") or unique_id
        author = data.get("Author") or "Unknown"
        version_str = str(data.get("Version") or "1.0.0")

        # Parse semver
        try:
            version = Semver.parse(version_str)
        except Exception:
            version = Semver(major=1, minor=0, patch=0, prerelease=None)

        # Installation mechanism determination
        content_pack_for = data.get("ContentPackFor")
        parent_id = None
        if isinstance(content_pack_for, dict):
            parent_id = content_pack_for.get("UniqueID")
        elif isinstance(content_pack_for, str):
            parent_id = content_pack_for

        entry_dll = data.get("EntryDll")

        if parent_id == "Pathoschild.ContentPatcher":
            inst_type = InstallationType.CONTENT_PATCHER_PACK
        elif parent_id == "PeacefulEnd.AlternativeTextures":
            inst_type = InstallationType.ALTERNATIVE_TEXTURES_PACK
        elif parent_id == "PeacefulEnd.FashionSense":
            inst_type = InstallationType.FASHION_SENSE_PACK
        elif parent_id:
            inst_type = InstallationType.FRAMEWORK_CUSTOM
        elif entry_dll:
            inst_type = InstallationType.SMAPI_STANDARD
        else:
            inst_type = InstallationType.UNKNOWN

        min_api_str = data.get("MinimumApiVersion")
        min_game_str = data.get("MinimumGameVersion")

        min_api = Semver.parse(str(min_api_str)) if min_api_str else None
        min_game = Semver.parse(str(min_game_str)) if min_game_str else None

        return ModManifest(
            unique_id=unique_id.strip(),
            name=name.strip(),
            author=author.strip(),
            version=version,
            installation_type=inst_type,
            description=data.get("Description"),
            minimum_api_version=min_api,
            minimum_game_version=min_game,
            entry_dll=entry_dll,
            content_pack_for=parent_id,
            has_config=False
        )

    @classmethod
    def inspect_content_json(cls, content_path: Path) -> Dict[str, Any]:
        """Extract format version, config schema, and action targets from content.json."""
        if not content_path.exists():
            return {}
        try:
            with open(content_path, "r", encoding="utf-8-sig") as f:
                data = json.load(f)
            return {
                "format": data.get("Format"),
                "has_config_schema": "ConfigSchema" in data,
                "config_keys": list(data.get("ConfigSchema", {}).keys()),
                "changes_count": len(data.get("Changes", [])),
                "action_types": list({c.get("Action") for c in data.get("Changes", []) if "Action" in c}),
                "target_assets": list({c.get("Target") for c in data.get("Changes", []) if "Target" in c})
            }
        except Exception:
            return {}
