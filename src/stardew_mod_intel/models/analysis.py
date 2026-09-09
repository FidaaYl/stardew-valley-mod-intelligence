# -*- coding: utf-8 -*-
"""Structured ModAnalysis result model."""
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict, Optional
from stardew_mod_intel.models.mod import ModManifest, ModFile, InstallationType, ModCategory
from stardew_mod_intel.models.evidence import EvidenceRecord, ConfidenceScore

@dataclass
class ModAnalysis:
    """Complete forensic analysis report for an individual mod or bundle component."""
    target_path: Path
    mod_root: Path
    installation_mechanism: InstallationType
    manifest: Optional[ModManifest] = None
    categories: List[ModCategory] = field(default_factory=list)
    files_by_type: Dict[str, List[ModFile]] = field(default_factory=lambda: {
        "manifests": [],
        "content_packs": [],
        "dlls": [],
        "jsons": [],
        "configs": [],
        "images": [],
        "xnbs": [],
        "maps": [],
        "docs": [],
        "others": []
    })
    nested_components: List["ModAnalysis"] = field(default_factory=list)
    documentation_files: List[Path] = field(default_factory=list)
    installation_instructions: List[str] = field(default_factory=list)
    evidence_records: List[EvidenceRecord] = field(default_factory=list)
    confidence: Optional[ConfidenceScore] = None
    issues_found: List[str] = field(default_factory=list)

    @property
    def total_file_count(self) -> int:
        return sum(len(files) for files in self.files_by_type.values())

    @property
    def is_valid_mod(self) -> bool:
        return (
            self.manifest is not None or 
            self.installation_mechanism != InstallationType.UNKNOWN or
            len(self.nested_components) > 0
        )
