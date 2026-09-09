# -*- coding: utf-8 -*-
"""Heuristic candidate pruner narrowing hundreds of mods down to suspects."""
from typing import List, Dict, Set, Any
from stardew_mod_intel.isolation.types import IsolationTarget
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("isolation.pruner")

class CandidatePruner:
    """Prunes large mod collections using asset targets, categories, and keywords."""

    @classmethod
    def prune_candidates(
        cls,
        all_mod_ids: List[str],
        mod_patch_map: Dict[str, List[str]],
        target: IsolationTarget
    ) -> List[str]:
        """Filter mod IDs to only those that touch the affected target or related systems."""
        target_tokens = set(t.lower() for t in target.affected_target.replace("/", " ").replace("_", " ").split())
        suspects: List[str] = []

        for m_id in all_mod_ids:
            patches = mod_patch_map.get(m_id, [])
            # Check if any patch target shares tokens with affected target
            matched = False
            for p in patches:
                p_lower = p.lower()
                if any(tok in p_lower for tok in target_tokens):
                    matched = True
                    break
            
            # Also check mod ID name if descriptive
            m_lower = m_id.lower()
            if any(tok in m_lower for tok in target_tokens):
                matched = True

            if matched:
                suspects.append(m_id)

        # Fallback: if no metadata match found, return entire set to avoid false negatives
        pruned = suspects if suspects else all_mod_ids
        logger.info(f"Pruned candidate pool from {len(all_mod_ids)} down to {len(pruned)} mods.")
        return pruned
