# -*- coding: utf-8 -*-
"""Central AI Modding Assistant coordinating natural language queries with deterministic engines."""
from pathlib import Path
from typing import Optional, List, Dict, Any

from stardew_mod_intel.assistant.types import AssistantResponse, EpistemicTruthLevel, GroundedStatement
from stardew_mod_intel.assistant.resolvers import AssistantQueryResolvers
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("assistant.agent")

class StardewModdingAssistant:
    """AI Modding Assistant using deterministic subsystems as ground truth."""

    def ask(
        self,
        query: str,
        mod_path: Optional[Path] = None,
        target_asset: Optional[str] = None
    ) -> AssistantResponse:
        """Route natural language query to the appropriate deterministic query resolver."""
        q_lower = query.lower()

        # 1. "What does this mod do?"
        if "what does this mod do" in q_lower or "what does it do" in q_lower or "explain this mod" in q_lower:
            return AssistantQueryResolvers.resolve_what_does_this_mod_do(mod_path, query)

        # 2. "Why is this mod conflicting?"
        if "why is this mod conflicting" in q_lower or "why conflicting" in q_lower or "conflict" in q_lower and "why" in q_lower:
            return AssistantQueryResolvers.resolve_why_conflicting(query)

        # 3. "Why does my farmhouse look broken?"
        if "farmhouse" in q_lower and ("broken" in q_lower or "wrong" in q_lower or "glitch" in q_lower):
            return AssistantQueryResolvers.resolve_why_farmhouse_broken(query)

        # 4. "Which mod changed this furniture?"
        if "furniture" in q_lower and ("which mod" in q_lower or "changed" in q_lower or "replaced" in q_lower):
            return AssistantQueryResolvers.resolve_which_mod_changed_furniture(query)

        # 5. "Which mod replaced my vanilla crop?"
        if "crop" in q_lower and ("vanilla" in q_lower or "replaced" in q_lower or "which mod" in q_lower):
            return AssistantQueryResolvers.resolve_which_mod_replaced_crop(query)

        # 6. "Should I use CP or Alternative Textures?"
        if ("cp" in q_lower or "content patcher" in q_lower) and ("alternative textures" in q_lower or "at" in q_lower or "should i use" in q_lower):
            return AssistantQueryResolvers.resolve_cp_vs_at(query)

        # 7. "What does this config setting mean?"
        if "config" in q_lower and ("mean" in q_lower or "setting" in q_lower or "what does" in q_lower):
            return AssistantQueryResolvers.resolve_what_config_means(query)

        # 8. "What dependencies am I missing?"
        if "dependenc" in q_lower and ("missing" in q_lower or "need" in q_lower or "what" in q_lower):
            return AssistantQueryResolvers.resolve_what_dependencies_missing(query)

        # 9. "Is this mod safe to install?"
        if "safe to install" in q_lower or "is it safe" in q_lower:
            return AssistantQueryResolvers.resolve_is_mod_safe_to_install(query)

        # 10. "What happened after my last update?"
        if "after my last update" in q_lower or "last update" in q_lower or "what happened" in q_lower:
            return AssistantQueryResolvers.resolve_what_happened_after_update(query)

        # 11. "What should I disable?"
        if "what should i disable" in q_lower or "disable" in q_lower and "should" in q_lower:
            return AssistantQueryResolvers.resolve_what_should_i_disable(query)

        # Fallback for unclassified general questions
        return AssistantResponse(
            query=query,
            plain_language_answer=(
                "I can analyze your Stardew Valley modding questions using verified deterministic systems. "
                "You can ask about what a mod does, why conflicts or broken visuals happen, missing dependencies, "
                "config settings, or which mod modified a specific asset."
            ),
            grounded_statements=[
                GroundedStatement(
                    text="General mod intelligence assistance active.",
                    truth_level=EpistemicTruthLevel.KNOWN,
                    evidence_citation="AssistantEngine:Ready"
                )
            ]
        )
