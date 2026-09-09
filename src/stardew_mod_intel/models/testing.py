# -*- coding: utf-8 -*-
"""Domain models representing testing tiers, runs, and scenarios."""
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List

class TestLevel(str, Enum):
    LEVEL_1_STATIC = "Level 1 - Static"
    LEVEL_2_DEPENDENCY = "Level 2 - Dependency"
    LEVEL_3_ASSET = "Level 3 - Asset"
    LEVEL_4_CONFLICT = "Level 4 - Conflict"
    LEVEL_5_CONFIGURATION = "Level 5 - Configuration"
    LEVEL_6_RUNTIME = "Level 6 - Runtime"
    LEVEL_7_GAMEPLAY = "Level 7 - Gameplay"
    LEVEL_8_VISUAL = "Level 8 - Visual"
    LEVEL_9_ISOLATION = "Level 9 - Isolation"

class TestStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    CRASHED = "CRASHED"
    ANOMALY_DETECTED = "ANOMALY_DETECTED"

@dataclass
class TestRun:
    run_uuid: str
    test_level: TestLevel
    sandbox_path: str
    status: TestStatus = TestStatus.PENDING
    exit_code: Optional[int] = None
    duration_ms: Optional[int] = None
    started_at: Optional[str] = None
    finished_at: Optional[str] = None
    evidence_ids: List[str] = field(default_factory=list)
