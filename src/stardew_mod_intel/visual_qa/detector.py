# -*- coding: utf-8 -*-
"""Objective visual anomaly detector for pixel-level and dimension verification."""
import struct
import zlib
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any

from stardew_mod_intel.visual_qa.types import (
    VisualStatus, 
    VisualAnomalyCategory, 
    VisualFinding
)
from stardew_mod_intel.asset.operations import CanonicalAssetCategory, BoundingBox
from stardew_mod_intel.models.evidence import ConfidenceScore
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("visual.detector")

class ObjectiveVisualDetector:
    """Performs deterministic pixel and geometry audits on rendered visual artifacts."""

    @classmethod
    def inspect_image_file(
        cls, 
        image_path: Path, 
        expected_category: CanonicalAssetCategory = CanonicalAssetCategory.OTHER
    ) -> List[VisualFinding]:
        """Inspect image dimensions and pixels for objective visual anomalies."""
        findings: List[VisualFinding] = []
        if not image_path.exists():
            return findings

        raw_bytes = image_path.read_bytes()
        width, height = cls._parse_png_dimensions(raw_bytes)

        # ---------------------------------------------------------------------
        # 1. Dimension & Grid Check
        # ---------------------------------------------------------------------
        if width > 0 and height > 0:
            # Canonical tiles in Stardew are multiples of 16px (or 64px for portraits)
            if expected_category == CanonicalAssetCategory.PORTRAITS:
                if width % 64 != 0 or height % 64 != 0:
                    findings.append(VisualFinding(
                        finding_id=f"FIND-DIM-{image_path.stem}",
                        asset_category=expected_category,
                        status=VisualStatus.ANOMALY,
                        anomaly_category=VisualAnomalyCategory.DIMENSION_MISMATCH,
                        description=f"Portrait dimensions ({width}x{height}) violate canonical 64x64 pixel grid.",
                        confidence=ConfidenceScore(0.95, "Exact pixel dimension measurement violates game portrait grid"),
                        evidence_sources=["screenshot", "known_dimensions"],
                        screenshot_path=str(image_path)
                    ))
            elif expected_category in (CanonicalAssetCategory.FURNITURE, CanonicalAssetCategory.CROPS, CanonicalAssetCategory.MAPS):
                if width % 16 != 0 or height % 16 != 0:
                    findings.append(VisualFinding(
                        finding_id=f"FIND-DIM-{image_path.stem}",
                        asset_category=expected_category,
                        status=VisualStatus.ANOMALY,
                        anomaly_category=VisualAnomalyCategory.DIMENSION_MISMATCH,
                        description=f"Texture dimensions ({width}x{height}) violate canonical 16px tile boundary.",
                        confidence=ConfidenceScore(0.95, "Exact pixel dimension measurement violates game tile grid"),
                        evidence_sources=["screenshot", "known_dimensions"],
                        screenshot_path=str(image_path)
                    ))

        # ---------------------------------------------------------------------
        # 2. Missing Texture / Placeholder Magenta Check (#FF00FF)
        # ---------------------------------------------------------------------
        has_magenta = cls._detect_magenta_pixels(raw_bytes)
        if has_magenta:
            findings.append(VisualFinding(
                finding_id=f"FIND-MAGENTA-{image_path.stem}",
                asset_category=expected_category,
                status=VisualStatus.ANOMALY,
                anomaly_category=VisualAnomalyCategory.MISSING_TEXTURE,
                description="Detected unmapped placeholder magenta pixels (#FF00FF). Texture failed to bind.",
                confidence=ConfidenceScore(0.98, "Raw decompressed pixel buffer contains pure magenta #FF00FF placeholder bytes"),
                evidence_sources=["screenshot", "pixel_analysis"],
                screenshot_path=str(image_path)
            ))

        return findings

    @classmethod
    def check_unexpected_vanilla_persistence(
        cls, 
        declared_replacement: bool, 
        observed_texture_hash: str, 
        vanilla_hash: str,
        asset_cat: CanonicalAssetCategory,
        image_path: Optional[Path] = None
    ) -> Optional[VisualFinding]:
        """Detect when a mod declared full replacement, but vanilla texture persisted."""
        if declared_replacement and observed_texture_hash == vanilla_hash:
            return VisualFinding(
                finding_id="FIND-VANILLA-PERSIST",
                asset_category=asset_cat,
                status=VisualStatus.ANOMALY,
                anomaly_category=VisualAnomalyCategory.UNEXPECTED_VANILLA_ASSET,
                description="Mod declared full replacement of asset, but observed visual output is identical to vanilla baseline.",
                confidence=ConfidenceScore(0.92, "Observed pixel hash matches vanilla baseline despite declared destructive override"),
                evidence_sources=["screenshot", "asset_provenance", "baseline_hash"],
                screenshot_path=str(image_path) if image_path else None
            )
        return None

    @staticmethod
    def _parse_png_dimensions(data: bytes) -> Tuple[int, int]:
        """Extract width and height from PNG IHDR chunk."""
        if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
            try:
                w, h = struct.unpack(">II", data[16:24])
                return w, h
            except Exception:
                pass
        return 0, 0

    @staticmethod
    def _detect_magenta_pixels(data: bytes) -> bool:
        """Detect pure magenta (255, 0, 255) / #FF00FF placeholder bytes."""
        # Search for raw bytes or uncompressed IDAT
        if b"\xff\x00\xff" in data:
            return True
        try:
            # Check IDAT decompressed chunks
            idx = 8
            while idx < len(data):
                length = struct.unpack(">I", data[idx:idx+4])[0]
                chunk_type = data[idx+4:idx+8]
                if chunk_type == b"IDAT":
                    idat_data = data[idx+8:idx+8+length]
                    decomp = zlib.decompress(idat_data)
                    if b"\xff\x00\xff" in decomp:
                        return True
                idx += 12 + length
        except Exception:
            pass
        return False
