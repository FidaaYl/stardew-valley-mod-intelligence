# -*- coding: utf-8 -*-
"""Typed Data Transfer Objects and Error Models for the Headless Service Layer."""
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

class ExecutionPurity(str, Enum):
    """Explicit classification of whether a test result was natively observed or simulated."""
    NATIVE_VERIFIED = "NATIVE_VERIFIED"  # Truly executed against game binary or headless runner
    SIMULATED = "SIMULATED"              # Synthetically generated in mock test / CI harness

@dataclass
class StructuredAppError(Exception):
    """Structured application error cleanly separating user-facing messaging from technical details."""
    error_code: str
    user_message: str
    technical_diagnostic: str
    recoverable: bool = True
    fatal: bool = False
    suggested_action: Optional[str] = None

    def __str__(self) -> str:
        return f"[{self.error_code}] {self.user_message} (Diagnostic: {self.technical_diagnostic})"

@dataclass
class ModScanResultDTO:
    mod_id: str
    name: str
    version: str
    author: str
    description: str
    mechanism: str
    categories: List[str] = field(default_factory=list)
    file_count: int = 0
    purity: ExecutionPurity = ExecutionPurity.NATIVE_VERIFIED

@dataclass
class DependencyAnalysisDTO:
    total_dependencies: int
    missing_dependencies: List[str] = field(default_factory=list)
    outdated_dependencies: List[str] = field(default_factory=list)
    load_order: List[str] = field(default_factory=list)
    has_circular_dependencies: bool = False
    purity: ExecutionPurity = ExecutionPurity.NATIVE_VERIFIED

@dataclass
class AssetAnalysisDTO:
    mod_id: str
    patch_count: int
    modified_categories: List[str] = field(default_factory=list)
    target_assets: List[str] = field(default_factory=list)
    purity: ExecutionPurity = ExecutionPurity.NATIVE_VERIFIED

@dataclass
class ConflictAnalysisDTO:
    total_conflicts: int
    critical_conflicts: int
    warning_conflicts: int
    conflicts_summary: List[Dict[str, Any]] = field(default_factory=list)
    purity: ExecutionPurity = ExecutionPurity.NATIVE_VERIFIED

@dataclass
class InstallationResultDTO:
    mod_id: str
    status: str  # PREVIEW, INSTALLED, BLOCKED, ROLLED_BACK
    files_affected: int
    backup_created: bool
    requires_confirmation: bool = False
    details: str = ""
    purity: ExecutionPurity = ExecutionPurity.NATIVE_VERIFIED

@dataclass
class ProfileSwitchResultDTO:
    profile_id: str
    deployed_mods_count: int
    total_files_virtualized: int
    elapsed_ms: int
    status: str = "SUCCESS"
    purity: ExecutionPurity = ExecutionPurity.NATIVE_VERIFIED

@dataclass
class RuntimeTestResultDTO:
    startup_passed: bool
    save_load_passed: bool
    smapi_errors_count: int
    missing_assets_count: int
    crash_detected: bool
    exit_code: int
    summary_card: str
    purity: ExecutionPurity = ExecutionPurity.NATIVE_VERIFIED

@dataclass
class VisualTestResultDTO:
    status: str  # EXPECTED, ANOMALY, UNKNOWN
    anomalies_count: int
    findings: List[str] = field(default_factory=list)
    purity: ExecutionPurity = ExecutionPurity.NATIVE_VERIFIED
