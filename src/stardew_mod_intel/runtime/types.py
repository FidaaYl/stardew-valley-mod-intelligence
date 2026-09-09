# -*- coding: utf-8 -*-
"""Domain models and structured results for Runtime Game Testing."""
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

class StartupStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    TIMEOUT = "TIMEOUT"

class SaveLoadStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    SKIPPED = "SKIPPED"
    CORRUPTED = "CORRUPTED"

@dataclass
class RuntimeDiagnosticEvent:
    timestamp: str
    level: str  # INFO, WARN, ERROR, FATAL, EXCEPTION
    category: str  # CRASH, EXCEPTION, MISSING_ASSET, MISSING_DEPENDENCY, INIT_FAILURE, SAVE_LOAD
    message: str
    mod_id: Optional[str] = None
    stack_trace: Optional[str] = None

@dataclass
class RuntimeVerificationResult:
    """Structured runtime verification outcome. Strictly separated from visual verification."""
    run_id: str
    game_startup: StartupStatus
    save_loading: SaveLoadStatus
    smapi_error_count: int
    missing_asset_count: int
    runtime_crash: bool
    abnormal_termination: bool = False
    exit_code: int = 0
    duration_ms: int = 0
    mod_init_failures: List[str] = field(default_factory=list)
    missing_dependencies: List[str] = field(default_factory=list)
    diagnostics: List[RuntimeDiagnosticEvent] = field(default_factory=list)
    visual_verification_status: str = "UNVERIFIED (Requires Level 8 Visual Inspection)"
    summary_verdict: str = ""

    def format_summary_card(self) -> str:
        """Render the exact structured test summary card requested by user."""
        lines = [
            f"Game startup: {self.game_startup.value}",
            f"Save loading: {self.save_loading.value}",
            f"SMAPI errors: {self.smapi_error_count}",
            f"Missing assets: {self.missing_asset_count}",
            f"Runtime crash: {'YES' if self.runtime_crash else 'NO'}",
            "",
            f"Visual Verification: {self.visual_verification_status}",
            f"Verdict: {self.summary_verdict}"
        ]
        return "\n".join(lines)
