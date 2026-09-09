# -*- coding: utf-8 -*-
"""Concrete forensic analyzer implementing IModAnalyzer."""
import shutil
from pathlib import Path
from typing import List, Optional
from datetime import datetime, timezone

from stardew_mod_intel.interfaces.mod_analyzer import IModAnalyzer
from stardew_mod_intel.core.config import get_config
from stardew_mod_intel.core.errors import ValidationError
from stardew_mod_intel.models.analysis import ModAnalysis
from stardew_mod_intel.models.mod import ModManifest, InstallationType, ModCategory
from stardew_mod_intel.models.evidence import EvidenceRecord, ConfidenceScore, EpistemicStatus
from stardew_mod_intel.models.testing import TestLevel
from stardew_mod_intel.forensics.scanner import ModScanner
from stardew_mod_intel.forensics.manifest_parser import ManifestParser
from stardew_mod_intel.forensics.classifier import ModClassifier
from stardew_mod_intel.forensics.pe_inspector import PEBinaryInspector
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("forensics.analyzer")

class ModForensicsAnalyzer(IModAnalyzer):
    """Performs deep forensic inspection on a ZIP archive or folder."""

    def analyze(self, target_path: Path) -> ModAnalysis:
        config = get_config()
        config.validate_disk_d_path(target_path)

        if not target_path.exists():
            raise ValidationError(f"Target mod path does not exist: '{target_path}'")

        # 1. Handle Archive vs Folder
        is_archive = target_path.is_file() and target_path.suffix.lower() in (".zip", ".rar", ".7z")
        working_dir = target_path
        cleanup_needed = False

        if is_archive:
            staging_dir = config.sandbox_dir / "staging" / target_path.stem
            shutil.rmtree(staging_dir, ignore_errors=True)
            staging_dir.mkdir(parents=True, exist_ok=True)
            working_dir = ModScanner.extract_zip_safely(target_path, staging_dir)
            cleanup_needed = True

        try:
            return self._analyze_directory(target_path, working_dir)
        finally:
            if cleanup_needed and working_dir.exists():
                shutil.rmtree(working_dir, ignore_errors=True)

    def _analyze_directory(self, original_path: Path, scan_dir: Path) -> ModAnalysis:
        mod_roots = ModScanner.find_mod_roots(scan_dir)

        # Multi-module bundle detection: More than 1 distinct mod root detected
        if len(mod_roots) > 1:
            logger.info(f"Multi-module bundle detected with {len(mod_roots)} components in {original_path.name}")
            sub_analyses = []
            for r in mod_roots:
                sub = self._analyze_single_root(r, r)
                sub_analyses.append(sub)

            overall_analysis = ModAnalysis(
                target_path=original_path,
                mod_root=scan_dir,
                installation_mechanism=InstallationType.FRAMEWORK_CUSTOM,
                nested_components=sub_analyses,
                confidence=ConfidenceScore(value=0.95, rationale="Multi-module bundle decomposed successfully.")
            )
            return overall_analysis

        # Single root
        root = mod_roots[0] if mod_roots else scan_dir
        return self._analyze_single_root(original_path, root)

    def _analyze_single_root(self, original_path: Path, root_path: Path) -> ModAnalysis:
        files_by_type, doc_paths = ModScanner.catalog_directory(root_path)

        # Parse manifest if present
        manifest: Optional[ModManifest] = None
        manifest_path = root_path / "manifest.json"
        manifest_evidence: Optional[EvidenceRecord] = None

        if manifest_path.exists():
            try:
                manifest = ManifestParser.parse_smapi_manifest(manifest_path)
                manifest_evidence = EvidenceRecord(
                    evidence_id=f"EVD-MAN-{manifest.unique_id}",
                    source="manifest_parser",
                    observation=f"Parsed valid SMAPI manifest for '{manifest.name}' ({manifest.version})",
                    test_level=TestLevel.LEVEL_1_STATIC,
                    status=EpistemicStatus.KNOWN,
                    confidence=ConfidenceScore(value=0.98),
                    affected_mods=[manifest.unique_id],
                    evidence_data={"manifest_path": str(manifest_path)}
                )
            except Exception as e:
                logger.warning(f"Manifest parse failure: {e}")

        # Inspect content.json if present
        content_info = {}
        content_path = root_path / "content.json"
        if content_path.exists():
            content_info = ManifestParser.inspect_content_json(content_path)

        # Inspect DLLs if present
        pe_assemblies = []
        for dll_file in files_by_type["dlls"]:
            pe_res = PEBinaryInspector.inspect_dll(root_path / dll_file.relative_path)
            pe_assemblies.extend(pe_res.get("referenced_assemblies", []))

        # Classify mechanism
        file_summary = {k: [f.relative_path for f in v] for k, v in files_by_type.items()}
        mechanism = ModClassifier.classify_mechanism(
            manifest=manifest,
            file_inventory=file_summary,
            folder_name=root_path.name
        )

        # Classify categories
        all_file_rel_paths = [f.relative_path for sub in files_by_type.values() for f in sub]
        categories = ModClassifier.classify_categories(
            target_assets=content_info.get("target_assets", []),
            file_paths=all_file_rel_paths,
            manifest_name=manifest.name if manifest else root_path.name,
            referenced_assemblies=pe_assemblies
        )

        if manifest:
            manifest.categories = categories
            manifest.files = [f for sub in files_by_type.values() for f in sub]

        evidence_list = []
        if manifest_evidence:
            evidence_list.append(manifest_evidence)

        # Status & Confidence
        if manifest and mechanism != InstallationType.UNKNOWN:
            confidence = ConfidenceScore(value=0.95, rationale="Manifest and framework evidence verified.")
        elif mechanism != InstallationType.UNKNOWN:
            confidence = ConfidenceScore(value=0.75, rationale="Mechanism inferred from file structure without manifest.")
        else:
            confidence = ConfidenceScore(value=0.30, rationale="Insufficient evidence: Mechanism is UNKNOWN.")

        analysis = ModAnalysis(
            target_path=original_path,
            mod_root=root_path,
            installation_mechanism=mechanism,
            manifest=manifest,
            categories=categories,
            files_by_type=files_by_type,
            documentation_files=doc_paths,
            evidence_records=evidence_list,
            confidence=confidence
        )
        return analysis
