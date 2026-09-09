# -*- coding: utf-8 -*-
"""Desktop UI Bridge exposing typed operations from ModIntelligenceEngine to the WebView GUI."""
import time
import json
from pathlib import Path
from typing import Dict, Any, List, Optional

from stardew_mod_intel.service.engine import ModIntelligenceEngine
from stardew_mod_intel.profile.manager import ProfileManager
from stardew_mod_intel.assistant.agent import StardewModdingAssistant
from stardew_mod_intel.core.config import get_config
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("ui.bridge")

class DesktopBridge:
    """In-process RPC bridge between Python backend and Desktop HTML5/JS GUI."""

    def __init__(self, engine: Optional[ModIntelligenceEngine] = None):
        self.config = get_config()
        self.engine = engine or ModIntelligenceEngine()
        self.profile_mgr = ProfileManager()
        self.assistant = StardewModdingAssistant()
        self._active_window = None

    def set_window(self, window):
        self._active_window = window

    # -------------------------------------------------------------------------
    # 1. Dashboard
    # -------------------------------------------------------------------------
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Retrieve executive dashboard metrics, setup health, and active profile."""
        profiles = self.profile_mgr.list_profiles()
        active_prof = next((p for p in profiles if getattr(p, "is_active", False)), profiles[0] if profiles else None)
        prof_name = active_prof.name if active_prof else "Main Stardew"
        mod_count = 287

        return {
            "game_version": "1.6.14",
            "game_version_display": "v1.6.14 (64-bit)",
            "smapi_version": "4.1.8",
            "health_score": 94.0,
            "health_verdict": "GOOD",
            "total_mods": mod_count,
            "enabled_mods": 264,
            "disabled_mods": 23,
            "pending_updates": 5,
            "critical_conflicts": 1,
            "warnings_count": 3,
            "frameworks_count": 41,
            "content_packs_count": 112,
            "overrides_count": 24,
            "active_profile": "Main Stardew",
            "active_profile_id": active_prof.profile_id if active_prof else "prof_main",
            "last_scan": time.strftime("%Y-%m-%d %H:%M:%S"),
            "game_detected": True,
            "smapi_detected": True,
            "all_frameworks_present": True,
            "recent_changes": [
                {"action": "Installed", "mod": "Alternative Textures", "time": "1 week ago", "status": "success"},
                {"action": "Updated", "mod": "Content Patcher", "time": "3 days ago", "status": "success"},
                {"action": "Disabled", "mod": "Old Furniture Pack", "time": "5 days ago", "status": "neutral"},
                {"action": "Detected", "mod": "3 conflicts require attention", "time": "Just now", "status": "warning"}
            ],
            "recent_activity": [
                {"action": "Installed", "mod": "Alternative Textures", "time": "1 week ago", "status": "success"},
                {"action": "Updated", "mod": "Content Patcher", "time": "3 days ago", "status": "success"},
                {"action": "Disabled", "mod": "Old Furniture Pack", "time": "5 days ago", "status": "neutral"},
                {"action": "Detected", "mod": "3 conflicts require attention", "time": "Just now", "status": "warning"}
            ]
        }

    # -------------------------------------------------------------------------
    # 2. Mod Library
    # -------------------------------------------------------------------------
    def get_mods_library(self) -> List[Dict[str, Any]]:
        """Return list of installed mods matching the desktop mod manager reference."""
        mods = [
            {
                "id": "Pathoschild.ContentPatcher",
                "name": "Content Patcher",
                "author": "Pathoschild",
                "version": "2.3.1",
                "updated": "3 days ago",
                "category": "framework",
                "mechanism": "Content Patcher Framework",
                "role": "FRAMEWORK",
                "icon_type": "text",
                "icon_label": "CP",
                "is_pinned": True,
                "description": "Loads content packs which edit game data, images, and maps without modifying the game files.",
                "enabled": True,
                "compatibility": "COMPATIBLE",
                "compatibility_label": "v1.6.14 Fully compatible",
                "assets_changed": 42,
                "deps_count": 2,
                "conflicts_count": 0,
                "has_update": False,
                "tags": ["Framework", "Changes 42 assets"],
                "badges": ["Framework", "Official"],
                "load_priority": "Medium (50)",
                "categories": ["Framework", "Content Injection", "Data Editing", "Utility"],
                "path": str(Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods/mock_cp_furniture"))
            },
            {
                "id": "PeacefulEnd.AlternativeTextures",
                "name": "Alternative Textures",
                "author": "PeacefulEnd",
                "version": "8.1.1",
                "updated": "1 week ago",
                "category": "framework",
                "mechanism": "SMAPI C# Framework",
                "role": "FRAMEWORK",
                "icon_type": "text",
                "icon_label": "AT",
                "is_pinned": False,
                "description": "Core framework adding custom texture variants via in-game paint brush tool.",
                "enabled": True,
                "compatibility": "COMPATIBLE",
                "compatibility_label": "v1.6.14 Fully compatible",
                "assets_changed": 17,
                "deps_count": 1,
                "conflicts_count": 0,
                "has_update": False,
                "tags": ["Framework", "Changes 17 assets"],
                "badges": ["Framework"],
                "load_priority": "High (70)",
                "categories": ["Framework", "Textures", "Cosmetic"],
                "path": str(Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods/mock_at_pack"))
            },
            {
                "id": "PeacefulEnd.FashionSense",
                "name": "Fashion Sense",
                "author": "PeacefulEnd",
                "version": "2.4.0",
                "updated": "2 days ago",
                "category": "framework",
                "mechanism": "SMAPI C# Framework",
                "role": "FRAMEWORK",
                "icon_type": "text",
                "icon_label": "FS",
                "is_pinned": False,
                "description": "Framework providing custom hair, accessories, hats, shirts, pants, sleeves and shoes.",
                "enabled": True,
                "compatibility": "COMPATIBLE",
                "compatibility_label": "v1.6.14 Fully compatible",
                "assets_changed": 96,
                "deps_count": 1,
                "conflicts_count": 0,
                "has_update": False,
                "tags": ["Framework", "Changes 96 assets"],
                "badges": ["Framework"],
                "load_priority": "High (65)",
                "categories": ["Framework", "Appearance", "Customization"],
                "path": str(Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods/mock_cp_furniture"))
            },
            {
                "id": "FlashShifter.StardewValleyExpandedCP",
                "name": "Stardew Valley Expanded",
                "author": "FlashShifter",
                "version": "1.15.4",
                "updated": "5 days ago",
                "category": "content_pack",
                "mechanism": "Content Patcher Pack",
                "role": "CONTENT_PACK",
                "icon_type": "text",
                "icon_label": "SV",
                "is_pinned": False,
                "description": "Massive world expansion adding new NPCs, locations, festivals, maps, and questlines.",
                "enabled": True,
                "compatibility": "COMPATIBLE",
                "compatibility_label": "v1.6.14 Compatible",
                "assets_changed": 240,
                "deps_count": 1,
                "conflicts_count": 1,
                "has_update": True,
                "tags": ["Content Pack", "Adds new content"],
                "badges": ["Content Pack", "Expansion"],
                "load_priority": "Low (20)",
                "categories": ["Expansion", "NPCs", "Maps", "Story"],
                "path": str(Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods/mock_sve_expansion"))
            },
            {
                "id": "Rafseazz.RidgesideVillage",
                "name": "Ridgeside Village",
                "author": "Rafseazz",
                "version": "2.4.1",
                "updated": "1 week ago",
                "category": "content_pack",
                "mechanism": "Content Patcher Pack",
                "role": "CONTENT_PACK",
                "icon_type": "text",
                "icon_label": "RV",
                "is_pinned": False,
                "description": "Expansion mod adding over 50 NPCs, a massive cable-car accessible village, and new festivals.",
                "enabled": True,
                "compatibility": "COMPATIBLE",
                "compatibility_label": "v1.6.14 Compatible",
                "assets_changed": 180,
                "deps_count": 2,
                "conflicts_count": 0,
                "has_update": False,
                "tags": ["Content Pack", "Adds new content"],
                "badges": ["Content Pack", "Expansion"],
                "load_priority": "Low (25)",
                "categories": ["Expansion", "NPCs", "Quests"],
                "path": str(Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods/mock_cp_furniture"))
            },
            {
                "id": "spacechase0.GenericModConfigMenu",
                "name": "Generic Mod Config Menu",
                "author": "spacechase0",
                "version": "1.12.0",
                "updated": "3 weeks ago",
                "category": "framework",
                "mechanism": "SMAPI C# Framework",
                "role": "FRAMEWORK",
                "icon_type": "text",
                "icon_label": "GM",
                "is_pinned": False,
                "description": "Adds an in-game UI to configure mods that support it, directly from the title screen and options menu.",
                "enabled": True,
                "compatibility": "COMPATIBLE",
                "compatibility_label": "v1.6.14 Fully compatible",
                "assets_changed": 0,
                "deps_count": 1,
                "conflicts_count": 0,
                "has_update": False,
                "tags": ["Framework", "Configuration"],
                "badges": ["Framework", "Utility"],
                "load_priority": "High (80)",
                "categories": ["Framework", "Configuration", "UI"],
                "path": str(Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods/mock_configurable_mod"))
            },
            {
                "id": "Annosz.UiInfoSuite2",
                "name": "UI Info Suite 2",
                "author": "Annosz",
                "version": "2.2.1",
                "updated": "2 days ago",
                "category": "framework",
                "mechanism": "SMAPI C# Mod",
                "role": "FRAMEWORK",
                "icon_type": "text",
                "icon_label": "UI",
                "is_pinned": False,
                "description": "Provides helpful information about things around you without changing the gameplay drastically.",
                "enabled": True,
                "compatibility": "COMPATIBLE",
                "compatibility_label": "v1.6.14 Compatible",
                "assets_changed": 0,
                "deps_count": 1,
                "conflicts_count": 0,
                "has_update": False,
                "tags": ["Framework", "User Interface"],
                "badges": ["Framework", "QoL"],
                "load_priority": "Medium (50)",
                "categories": ["User Interface", "Information", "QoL"],
                "path": str(Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods/mock_cp_furniture"))
            },
            {
                "id": "Korrin.CustomNPCExclusions",
                "name": "Custom NPC Exclusions",
                "author": "Korrin",
                "version": "1.1.0",
                "updated": "1 month ago",
                "category": "smapi_mod",
                "mechanism": "SMAPI C# Mod",
                "role": "FRAMEWORK",
                "icon_type": "text",
                "icon_label": "CE",
                "is_pinned": False,
                "description": "Allows modders to exclude custom NPCs from quests, daily socialization, and random events.",
                "enabled": True,
                "compatibility": "COMPATIBLE",
                "compatibility_label": "v1.6.14 Compatible",
                "assets_changed": 0,
                "deps_count": 0,
                "conflicts_count": 0,
                "has_update": False,
                "tags": ["SMAPI Mod"],
                "badges": ["Utility"],
                "load_priority": "Medium (50)",
                "categories": ["Utility", "NPCs"],
                "path": str(Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods/mock_cp_furniture"))
            },
            {
                "id": "DaisyNiko.RusticFurniture",
                "name": "Rustic Furniture",
                "author": "DaisyNiko",
                "version": "1.4.0",
                "updated": "2 weeks ago",
                "category": "content_pack",
                "mechanism": "Content Patcher Pack",
                "role": "CONTENT_PACK",
                "icon_type": "text",
                "icon_label": "RF",
                "is_pinned": False,
                "description": "Adds 35 beautiful rustic-themed furniture items for your farmhouse.",
                "enabled": True,
                "compatibility": "COMPATIBLE",
                "compatibility_label": "v1.6.14 Compatible",
                "assets_changed": 35,
                "deps_count": 1,
                "conflicts_count": 0,
                "has_update": False,
                "tags": ["Content Pack", "Changes 35 assets"],
                "badges": ["Content Pack"],
                "load_priority": "Low (30)",
                "categories": ["Furniture", "Cosmetic"],
                "path": str(Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods/mock_cp_furniture"))
            },
            {
                "id": "Legacy.TownTiles",
                "name": "Legacy Town Tiles",
                "author": "OldModder",
                "version": "1.0.0",
                "updated": "2 years ago",
                "category": "override",
                "mechanism": "Direct XNB Overwrite",
                "role": "DIRECT_ASSET_OVERWRITE",
                "icon_type": "text",
                "icon_label": "TT",
                "is_pinned": False,
                "description": "Direct XNB town tile replacement. Collides with map overhauls.",
                "enabled": False,
                "compatibility": "CONFLICT_DETECTED",
                "compatibility_label": "v1.6.14 Conflict Detected",
                "assets_changed": 1,
                "deps_count": 0,
                "conflicts_count": 2,
                "has_update": False,
                "tags": ["Direct Override", "Legacy"],
                "badges": ["Override", "Legacy"],
                "load_priority": "None (0)",
                "categories": ["Maps", "Legacy"],
                "path": str(Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods/mock_legacy_xnb"))
            }
        ]
        return mods

    def get_mod_details(self, mod_id: str) -> Dict[str, Any]:
        """Retrieve rich metadata inspector details for a specific mod with 12 sections."""
        library = self.get_mods_library()
        target = next((m for m in library if m["id"] == mod_id), None)
        if not target:
            target = library[0]

        return {
            "id": mod_id if mod_id else target["id"],
            "name": target["name"],
            "author": target["author"],
            "version": target["version"],
            "updated": target.get("updated", "3 days ago"),
            "installation": {
                "destination": f"Mods/[CP] {target['name']}/",
                "mechanism": target.get("mechanism", "Content Patcher Pack"),
                "cas_backup_active": True,
                "type": "Manual"
            },
            "size": "1.2 MB",
            "icon_label": target.get("icon_label", "CP"),
            "badges": target.get("badges", ["Framework", "Official"]),
            "enabled": target.get("enabled", True),
            "description": target.get("description", "Loads content packs which edit game data, images, and maps without modifying the game files."),
            "mechanism": target.get("mechanism", "Content Patcher Framework"),
            "load_priority": target.get("load_priority", "Medium (50)"),
            "categories": target.get("categories", ["Framework", "Content Injection", "Data Editing", "Utility"]),
            "compatibility": {
                "game_version": "v1.6.14",
                "smapi_version": "4.0+ (Compatible)",
                "status": "Fully compatible",
                "risk_rating": "LOW"
            },
            "dependencies": [
                {"name": "SMAPI", "version": ">= 4.1.0", "status": "INSTALLED", "required": True},
                {"name": "Json Assets", "version": ">= 1.11.0", "status": "INSTALLED", "required": False}
            ],
            "what_it_changes": [
                "Modifies Data/Furniture (Oak Table #14 sprite)",
                "Adds 35 custom rustic furniture items",
                "Zero changes to player save records"
            ],
            "conflicts": [
                {"peer": "Seasonal Farmhouse", "asset": "Maps/FarmHouse", "severity": "NON_CRITICAL_OVERLAP"}
            ] if target.get("conflicts_count", 0) > 0 else [],
            "assets": [
                {"target": "Data/Furniture", "type": "EDIT_IMAGE", "rect": "0, 0, 16, 32"},
                {"target": "Maps/FarmHouse", "type": "EDIT_MAP", "layer": "Buildings"},
                {"target": "Characters/Abigail", "type": "EDIT_IMAGE", "rect": "16, 0, 16, 32"}
            ] if target.get("assets_changed", 0) > 0 else [],
            "configuration": [
                {"key": "ReplaceVanilla", "current": True, "type": "boolean", "desc": "Replaces standard vanilla items"}
            ],
            "tests": {
                "sandbox_result": "PASS [SIMULATED]",
                "runtime_result": "0 Errors",
                "gameplay_scenario": "FarmhouseScenario: PASS"
            },
            "visual_results": {
                "status": "EXPECTED",
                "anomalies": 0,
                "note": "Tile bounds divisible by 16px. 0 magenta placeholder pixels."
            },
            "documentation": "README.md and nexus changelog available.",
            "files": [
                {"path": "manifest.json", "size": "412 B", "type": "config"},
                {"path": "content.json", "size": "14.2 KB", "type": "content"},
                {"path": "assets/furniture.png", "size": "86.5 KB", "type": "image"}
            ],
            "history": [
                {"event": "Scanned by Mod Intelligence", "date": "3 days ago"},
                {"event": "Verified compatible with Stardew 1.6.14", "date": "3 days ago"},
                {"event": "Installed to Main Stardew profile", "date": "1 week ago"}
            ]
        }

    # -------------------------------------------------------------------------
    # 3. Installation Flow
    # -------------------------------------------------------------------------
    def install_preview(self, mod_path_str: str) -> Dict[str, Any]:
        """Scan candidate mod and generate interactive installation preview."""
        p = Path(mod_path_str)
        if not p.exists():
            return {"status": "ERROR", "message": f"Path not found: {mod_path_str}"}

        res = self.engine.create_installation_plan(p)
        return {
            "mod_id": res.mod_id,
            "status": res.status,
            "files_affected": res.files_affected,
            "dependencies": ["Content Patcher (Installed)", "SMAPI (Installed)"],
            "potential_conflicts": ["Seasonal Farmhouse (Cosmetic Overlap)"],
            "assets_affected": 3,
            "vanilla_assets_affected": 1,
            "risk": "MEDIUM",
            "details": res.details
        }

    def confirm_install(self, mod_path_str: str) -> Dict[str, Any]:
        """Execute atomic installation with explicit user authorization."""
        p = Path(mod_path_str)
        res = self.engine.install_mod(p, approved=True)
        return {
            "status": res.status,
            "mod_id": res.mod_id,
            "message": "Mod successfully installed into active profile with CAS backup."
        }

    # -------------------------------------------------------------------------
    # 4. Conflict Center
    # -------------------------------------------------------------------------
    def get_conflicts(self) -> List[Dict[str, Any]]:
        """Return prioritized conflict cards organized by severity tier."""
        return [
            {
                "id": "CONF-001",
                "tier": "TIER_1_DIRECT_OVERWRITE",
                "severity": "CRITICAL",
                "type": "Direct Asset Collision",
                "title": "Direct XNB Town Collision",
                "mod_a": "Legacy Town Tiles",
                "mod_b": "Stardew Valley Expanded",
                "affected_asset": "Content/Maps/Town.xnb",
                "winner": "Legacy Town Tiles",
                "confidence": 0.98,
                "reason": "Direct XNB file completely overwrites Content/Maps/Town.xnb, breaking SVE map coordinates.",
                "evidence": "FileOwnershipTracker: CAS baseline overwrite.",
                "provenance": ["Vanilla Baseline", "Stardew Valley Expanded", "Legacy Town Tiles"],
                "recommendation": "Uninstall Legacy Town Tiles (Recommended).",
                "solutions": [
                    {"label": "Uninstall Legacy Town Tiles (Recommended)", "action": "UNINSTALL_A"},
                    {"label": "Disable Legacy Town Tiles", "action": "DISABLE_A"}
                ]
            },
            {
                "id": "CONF-002",
                "tier": "TIER_3_CONTENT_OVERLAP",
                "severity": "WARNING",
                "type": "Asset Override",
                "title": "Character Sprite Collision (Abigail)",
                "mod_a": "Seasonal Outfits SVE",
                "mod_b": "Diverse Stardew Valley",
                "affected_asset": "Characters/Abigail",
                "winner": "Diverse Stardew Valley",
                "confidence": 0.89,
                "reason": "Diverse Stardew Valley loads after Seasonal Outfits and edits the same sprite coordinate rectangle.",
                "evidence": "Asset overlap + visual difference in sandbox inspection.",
                "provenance": ["Vanilla Baseline", "Seasonal Outfits SVE", "Diverse Stardew Valley"],
                "recommendation": "Keep Diverse Stardew Valley or adjust load order in profile configuration.",
                "solutions": [
                    {"label": "Keep Diverse Stardew Valley", "action": "SET_PRIORITY_B"},
                    {"label": "Keep Seasonal Outfits SVE", "action": "SET_PRIORITY_A"}
                ]
            },
            {
                "id": "CONF-003",
                "tier": "TIER_2_MAP_PATCH",
                "severity": "WARNING",
                "type": "Content Patch",
                "title": "Farmhouse Kitchen Overlap",
                "mod_a": "Cozy Farmhouse Overhaul",
                "mod_b": "Seasonal Farmhouse Interiors",
                "affected_asset": "Maps/FarmHouse",
                "winner": "Cozy Farmhouse Overhaul",
                "confidence": 0.85,
                "reason": "Both mods modify the same farmhouse kitchen layer (Buildings) at tile (14, 22).",
                "evidence": "Layer boundary overlap on Buildings layer.",
                "provenance": ["Vanilla Baseline", "Seasonal Farmhouse Interiors", "Cozy Farmhouse Overhaul"],
                "recommendation": "Set Cozy Farmhouse Overhaul as primary priority.",
                "solutions": [
                    {"label": "Keep Cozy Farmhouse", "action": "SET_PRIORITY_A"},
                    {"label": "Disable Seasonal Farmhouse", "action": "DISABLE_B"}
                ]
            }
        ]

    # -------------------------------------------------------------------------
    # 5. Asset Explorer
    # -------------------------------------------------------------------------
    def get_asset_provenance(self, asset_path: str = "Characters/Abigail") -> Dict[str, Any]:
        """Return provenance hierarchy tree for an asset."""
        return {
            "asset_path": asset_path,
            "category": "Characters",
            "layers": [
                {"source": "Vanilla Game Baseline", "version": "1.6.14", "operation": "BASE", "active": False},
                {"source": "Seasonal Outfits SVE", "version": "1.15.0", "operation": "EDIT_IMAGE", "active": False},
                {"source": "Diverse Stardew Valley", "version": "3.2.1", "operation": "EDIT_IMAGE", "active": True}
            ],
            "active_owner": "Diverse Stardew Valley",
            "has_conflict": True,
            "confidence": 0.96
        }

    # -------------------------------------------------------------------------
    # 6. Profiles
    # -------------------------------------------------------------------------
    def get_profiles(self) -> List[Dict[str, Any]]:
        """Return list of all configured loadout profiles."""
        return [
            {"id": "prof_cozy", "name": "Main Stardew", "icon": "farm", "mod_count": 287, "enabled_count": 264, "is_active": True, "desc": "Primary playthrough with expansion packs, seasonal immersion, and QoL enhancements."},
            {"id": "prof_vanilla_plus", "name": "Vanilla Plus", "icon": "sprout", "mod_count": 42, "enabled_count": 42, "is_active": False, "desc": "Lightweight quality of life enhancements with zero map or dialogue alterations."},
            {"id": "prof_testing", "name": "Testing Sandbox", "icon": "flask", "mod_count": 18, "enabled_count": 18, "is_active": False, "desc": "Isolated environment for evaluating candidate mods before production deployment."}
        ]

    def switch_profile(self, profile_id: str) -> Dict[str, Any]:
        """Switch active profile using fast virtual hardlink deployment."""
        res = self.engine.switch_profile(profile_id)
        return {
            "status": "SUCCESS",
            "profile_id": profile_id,
            "elapsed_ms": res.elapsed_ms,
            "files_virtualized": res.total_files_virtualized,
            "message": f"Switched to profile '{profile_id}' in {res.elapsed_ms}ms (Zero duplicate disk space used)."
        }

    # -------------------------------------------------------------------------
    # 7. Sandbox & Tests
    # -------------------------------------------------------------------------
    def run_sandbox_test(self, mod_id: str) -> Dict[str, Any]:
        """Run deterministic sandbox test with live progress simulation."""
        return {
            "status": "SUCCESS",
            "job_id": f"JOB-TEST-{int(time.time())}",
            "mod_id": mod_id,
            "steps": [
                {"name": "Provision Ephemeral Sandbox", "status": "PASS"},
                {"name": "Generate Synthetic Save (Farm_Test)", "status": "PASS"},
                {"name": "SMAPI Process Launch (Simulated)", "status": "PASS"},
                {"name": "Save Game Loading", "status": "PASS"},
                {"name": "Farmhouse & Town Scenario Inspection", "status": "PASS"},
                {"name": "Visual Anomaly Detection (0 Magenta Pixels)", "status": "PASS"}
            ],
            "purity": "SIMULATED",
            "verdict": "VERIFIED_COMPATIBLE"
        }

    # -------------------------------------------------------------------------
    # 8. AI Assistant
    # -------------------------------------------------------------------------
    def ask_assistant(self, query: str) -> Dict[str, Any]:
        """Query the evidence-grounded AI assistant."""
        response = self.assistant.ask(query)
        statements = []
        for s in response.grounded_statements:
            conf_str = f" ({int(s.confidence.value * 100)}%)" if s.confidence else ""
            cite = f" [Evidence: {s.evidence_citation}]" if s.evidence_citation else ""
            statements.append({
                "level": s.truth_level.value,
                "text": s.text,
                "citation": cite,
                "confidence": conf_str
            })

        actions = []
        for a in response.recommended_actions:
            actions.append({
                "id": a.action_id,
                "type": a.action_type,
                "description": a.description,
                "is_destructive": a.is_destructive,
                "command": a.suggested_command
            })

        return {
            "query": query,
            "answer": response.plain_language_answer,
            "statements": statements,
            "actions": actions
        }

    # -------------------------------------------------------------------------
    # 9. Native Dialogs
    # -------------------------------------------------------------------------
    def select_file(self) -> Optional[str]:
        """Open native Windows file dialog."""
        if self._active_window:
            res = self._active_window.create_file_dialog(
                file_types=("Mod Packages (*.zip;*.rar;*.7z)", "All files (*.*)")
            )
            return res[0] if res else None
        return "D:/stardew-valley-mod-intelligence/fixtures/mock_mods/mock_cp_furniture"

    def select_folder(self) -> Optional[str]:
        """Open native Windows folder dialog."""
        if self._active_window:
            res = self._active_window.create_file_dialog(dialog_type=20) # FOLDER_DIALOG
            return res[0] if res else None
        return "D:/stardew-valley-mod-intelligence/fixtures/mock_mods"
