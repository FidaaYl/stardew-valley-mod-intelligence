# -*- coding: utf-8 -*-
"""Scenario framework and deterministic gameplay testing contracts."""
from enum import Enum
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Dict, Any

from stardew_mod_intel.asset.operations import CanonicalAssetCategory, AssetPatch
from stardew_mod_intel.models.evidence import EvidenceRecord
from stardew_mod_intel.storage.repositories import EvidenceRepository

class StepStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    WARNING = "WARNING"

@dataclass
class StepResult:
    """Outcome of an individual deterministic gameplay action."""
    step_index: int
    name: str
    action: str
    status: StepStatus
    assertion_text: str
    observed_text: str
    screenshot_path: Optional[str] = None
    evidence_id: Optional[str] = None
    duration_ms: int = 0

@dataclass
class ScenarioResult:
    """Overall result of executing a multi-step deterministic scenario."""
    scenario_id: str
    scenario_name: str
    target_category: CanonicalAssetCategory
    steps: List[StepResult] = field(default_factory=list)
    overall_status: StepStatus = StepStatus.PASS
    failure_reason: Optional[str] = None
    screenshots: List[str] = field(default_factory=list)
    evidence_records: List[EvidenceRecord] = field(default_factory=list)
    duration_ms: int = 0

    def format_step_audit_table(self) -> str:
        lines = [
            f"Scenario: {self.scenario_name} [{self.overall_status.value}] ({self.duration_ms}ms)",
            "=" * 70,
            f"{'#':<3} | {'Step Name':<24} | {'Status':<7} | {'Assertion & Observed'}",
            "-" * 70
        ]
        for s in self.steps:
            lines.append(f"{s.step_index:<3} | {s.name:<24} | {s.status.value:<7} | {s.assertion_text} -> {s.observed_text}")
        lines.append("=" * 70)
        if self.screenshots:
            lines.append(f"Captured {len(self.screenshots)} visual artifact(s):")
            for scr in self.screenshots:
                lines.append(f"  * {Path(scr).name}")
        return "\n".join(lines)

@dataclass
class ScenarioExecutionContext:
    """Context passed to each scenario during test execution."""
    sandbox_dir: Path
    screenshots_dir: Path
    candidate_mod_id: str
    patches: List[AssetPatch] = field(default_factory=list)
    evidence_repo: Optional[EvidenceRepository] = None
    simulate_assertion_failure: Optional[str] = None

class BaseScenario(ABC):
    """Abstract base for deterministic gameplay test scenarios."""
    scenario_id: str
    name: str
    category: CanonicalAssetCategory

    @abstractmethod
    def can_handle(self, patches: List[AssetPatch], categories: List[CanonicalAssetCategory]) -> bool:
        """Return True only if this scenario is relevant to what the mod modifies."""
        pass

    @abstractmethod
    def execute(self, context: ScenarioExecutionContext) -> ScenarioResult:
        """Execute deterministic steps and return structured scenario outcome."""
        pass

    def _generate_mock_screenshot(self, context: ScenarioExecutionContext, step_name: str) -> str:
        """Generate synthetic PNG screenshot artifact on Disk D."""
        safe_name = "".join(c for c in step_name if c.isalnum() or c in "_-").lower()
        scr_path = context.screenshots_dir / f"{context.candidate_mod_id}_{self.scenario_id}_{safe_name}.png"
        scr_path.parent.mkdir(parents=True, exist_ok=True)
        # 1x1 dummy PNG bytes
        png_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\nIDATx\x9cc`\x00\x00\x00\x02\x00\x01H\xaf\xa4q\x00\x00\x00\x00IEND\xaeB`\x82"
        scr_path.write_bytes(png_bytes)
        return str(scr_path)
