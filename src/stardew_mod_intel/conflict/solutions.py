# -*- coding: utf-8 -*-
"""Automated remediation and solution generator for detected conflicts."""
from typing import List
from stardew_mod_intel.conflict.types import ConflictType, DetailedConflictRecord

class ConflictSolutionGenerator:
    """Generates ranked, actionable solutions for any conflict."""

    @classmethod
    def generate_solutions(
        cls, 
        conflict_type: ConflictType, 
        involved_mods: List[str], 
        affected_asset: str
    ) -> List[str]:
        solutions = []
        mod_a = involved_mods[0] if len(involved_mods) > 0 else "Mod A"
        mod_b = involved_mods[1] if len(involved_mods) > 1 else "Mod B"

        if conflict_type == ConflictType.HARD_CONFLICT:
            solutions.append(f"Disable either '{mod_a}' or '{mod_b}' as they cannot run simultaneously.")
            solutions.append("Check if an official compatibility patch or bridge mod exists.")

        elif conflict_type == ConflictType.MAP_CONFLICT:
            solutions.append(f"Choose which map to use: set Content Patcher priority higher for preferred mod.")
            solutions.append(f"Check if '{mod_a}' or '{mod_b}' provides a modular config toggle in config.json to disable its map edit.")

        elif conflict_type == ConflictType.VISUAL_CONFLICT:
            solutions.append(f"If one mod is an Alternative Textures pack, use the Paint Bucket in-game to select textures dynamically.")
            solutions.append(f"Adjust load order in manifest dependencies so the desired texture loads last.")

        elif conflict_type == ConflictType.DATA_CONFLICT:
            solutions.append(f"Rename the colliding dictionary key if you are the author.")
            solutions.append(f"Inspect mod config.json to disable the conflicting crop/item in one of the mods.")

        elif conflict_type == ConflictType.OVERRIDE:
            solutions.append(f"If this override is intentional, no action is required.")
            solutions.append(f"To restore vanilla, disable '{mod_a}' or adjust the vanilla preservation posture.")

        elif conflict_type == ConflictType.DEPENDENCY_CONFLICT:
            solutions.append(f"Install the missing prerequisite mod: '{affected_asset}'.")
            solutions.append("Verify your game version and SMAPI meet the minimum version constraints.")

        elif conflict_type == ConflictType.CONFIGURATION_CONFLICT:
            solutions.append("Adjust settings in config.json to resolve mutually exclusive options.")

        elif conflict_type == ConflictType.POTENTIAL_CONFLICT:
            solutions.append("Monitor in-game behavior: this patch is conditional and may only trigger under specific game events.")

        elif conflict_type == ConflictType.REDUNDANCY:
            solutions.append(f"Remove one of the redundant mods to improve loading times and reduce disk usage.")

        if not solutions:
            solutions.append("Review mod documentation for compatibility guidelines.")

        return solutions
