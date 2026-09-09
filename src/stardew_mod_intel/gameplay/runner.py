# -*- coding: utf-8 -*-
"""Deterministic gameplay automation runner with screenshot & evidence persistence."""
import uuid
from pathlib import Path
from typing import List, Optional
from stardew_mod_intel.gameplay.types import (
    BaseScenario, 
    ScenarioExecutionContext, 
    ScenarioResult, 
    StepStatus
)
from stardew_mod_intel.gameplay.selector import ScenarioSelector
from stardew_mod_intel.sandbox.environment import SandboxEnvironment
from stardew_mod_intel.profile.manager import ProfileManager
from stardew_mod_intel.asset.analyzer import AssetAnalyzer
from stardew_mod_intel.forensics.analyzer import ModForensicsAnalyzer
from stardew_mod_intel.storage.repositories import EvidenceRepository
from stardew_mod_intel.core.config import get_config
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("gameplay.runner")

class GameplayTestRunner:
    """Orchestrates deterministic scenario execution in isolated sandbox on Disk D."""

    def __init__(self):
        self.config = get_config()
        self.selector = ScenarioSelector()
        self.sandbox_env = SandboxEnvironment()
        self.profile_mgr = ProfileManager()
        self.evidence_repo = EvidenceRepository()
        self.forensics = ModForensicsAnalyzer()
        self.asset_analyzer = AssetAnalyzer()

    def run_gameplay_tests(
        self,
        candidate_mod_path: Path,
        scenario_override: Optional[str] = None,
        simulate_assertion_failure: Optional[str] = None
    ) -> List[ScenarioResult]:
        """Select relevant scenarios, execute deterministic steps, and capture evidence."""
        run_id = f"GAMEPLAY-{uuid.uuid4().hex[:8].upper()}"
        
        # 1. Analyze candidate mod
        analysis = self.forensics.analyze(candidate_mod_path)
        patches = self.asset_analyzer.extract_patches(candidate_mod_path)
        mod_id = analysis.manifest.unique_id if analysis.manifest else candidate_mod_path.name

        # 2. Select relevant scenarios
        if scenario_override:
            selected = [s for s in self.selector._registry if s.scenario_id.lower() == scenario_override.lower() or s.name.lower() == scenario_override.lower()]
        else:
            selected = self.selector.select_relevant_scenarios(patches, analysis.categories)

        if not selected:
            logger.info(f"No specific gameplay scenarios matched for '{mod_id}'.")
            return []

        # 3. Provision ephemeral sandbox
        p = self.profile_mgr.create_profile(f"Gameplay_Test_{run_id}")
        instance_dir, plan = self.sandbox_env.provision_sandbox(p, candidate_mod_path)

        screenshots_dir = self.config.storage_dir / "evidence" / "screenshots" / run_id
        screenshots_dir.mkdir(parents=True, exist_ok=True)

        context = ScenarioExecutionContext(
            sandbox_dir=instance_dir,
            screenshots_dir=screenshots_dir,
            candidate_mod_id=mod_id,
            patches=patches,
            evidence_repo=self.evidence_repo,
            simulate_assertion_failure=simulate_assertion_failure
        )

        results: List[ScenarioResult] = []
        try:
            for sc in selected:
                logger.info(f"Executing deterministic scenario '{sc.name}' on '{mod_id}'...")
                res = sc.execute(context)
                results.append(res)
            return results

        finally:
            self.sandbox_env.cleanup(instance_dir)
            self.profile_mgr.delete_profile(p.profile_id)
