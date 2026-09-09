# -*- coding: utf-8 -*-
"""File tree walker, safe ZIP extractor, and multi-module bundle detector on Disk D."""
import os
import zipfile
import shutil
import hashlib
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from stardew_mod_intel.core.config import get_config
from stardew_mod_intel.core.errors import SandboxSecurityError, ValidationError
from stardew_mod_intel.models.mod import ModFile
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("forensics.scanner")

MAX_ZIP_RATIO = 100.0          # Max uncompressed / compressed ratio (zip bomb threshold)
MAX_ZIP_UNCOMPRESSED_BYTES = 5 * 1024 * 1024 * 1024  # 5 GB safety limit

class ModScanner:
    """Scans archives and directories on Disk D, cataloging files and detecting structure."""

    @classmethod
    def compute_sha256(cls, file_path: Path) -> str:
        sha = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                sha.update(chunk)
        return sha.hexdigest()

    @classmethod
    def extract_zip_safely(cls, zip_path: Path, destination_dir: Path) -> Path:
        """Extract archive with strict zip bomb and path traversal protection on Disk D."""
        config = get_config()
        config.validate_disk_d_path(zip_path)
        config.validate_disk_d_path(destination_dir)

        if not zip_path.exists() or not zipfile.is_zipfile(zip_path):
            raise ValidationError(f"Invalid or corrupt zip archive: '{zip_path}'")

        destination_dir.mkdir(parents=True, exist_ok=True)
        dest_canonical = str(destination_dir.resolve())

        total_uncompressed = 0
        total_compressed = 0

        with zipfile.ZipFile(zip_path, "r") as zf:
            # 1. Pre-flight security audit of headers
            for info in zf.infolist():
                # Detect directory traversal
                entry_name = info.filename
                if ".." in entry_name or entry_name.startswith(("/", "\\")) or ":" in entry_name:
                    raise SandboxSecurityError(f"Malicious archive header: Path traversal detected in '{entry_name}'")

                total_uncompressed += info.file_size
                total_compressed += info.compress_size

            # Check zip bomb thresholds
            if total_uncompressed > MAX_ZIP_UNCOMPRESSED_BYTES:
                raise SandboxSecurityError(
                    f"Security threshold exceeded: Uncompressed archive size {total_uncompressed} bytes > 5 GB limit"
                )

            if total_compressed > 0 and (total_uncompressed / total_compressed) > MAX_ZIP_RATIO:
                raise SandboxSecurityError(
                    f"Security threshold exceeded: Zip compression ratio {total_uncompressed / total_compressed:.1f}:1 exceeds 100:1 threshold"
                )

            # 2. Safe extraction
            for member in zf.infolist():
                target_path = Path(destination_dir) / member.filename
                # Ensure resolved path is strictly within destination_dir
                if not str(target_path.resolve()).startswith(dest_canonical):
                    raise SandboxSecurityError(f"Extraction path escape detected: {member.filename}")

                zf.extract(member, destination_dir)

        logger.info(f"Safely extracted archive {zip_path.name} to {destination_dir}")
        return destination_dir

    @classmethod
    def catalog_directory(cls, dir_path: Path) -> Tuple[Dict[str, List[ModFile]], List[Path]]:
        """Classify files by type and extract documentation files."""
        files_by_type: Dict[str, List[ModFile]] = {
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
        }
        docs: List[Path] = []

        doc_keywords = ("readme", "changelog", "license", "install", "instruction", "credit", "notes")
        doc_exts = {".txt", ".md", ".html", ".pdf", ".rtf"}

        for root, _, files in os.walk(dir_path):
            for file in files:
                p = Path(root) / file
                rel = str(p.relative_to(dir_path))
                name_lower = p.stem.lower()
                suffix_lower = p.suffix.lower()
                size = p.stat().st_size
                digest = cls.compute_sha256(p)

                mf = ModFile(relative_path=rel, sha256=digest, size_bytes=size)

                # Classify file category
                if p.name.lower() == "manifest.json":
                    files_by_type["manifests"].append(mf)
                elif p.name.lower() in ("content.json", "texture.json"):
                    files_by_type["content_packs"].append(mf)
                elif suffix_lower == ".dll":
                    files_by_type["dlls"].append(mf)
                elif suffix_lower == ".json":
                    if "config" in name_lower or "default" in name_lower:
                        files_by_type["configs"].append(mf)
                    else:
                        files_by_type["jsons"].append(mf)
                elif suffix_lower in (".png", ".bmp", ".jpg", ".jpeg"):
                    files_by_type["images"].append(mf)
                elif suffix_lower == ".xnb":
                    files_by_type["xnbs"].append(mf)
                elif suffix_lower in (".tbin", ".tmx"):
                    files_by_type["maps"].append(mf)
                elif any(k in name_lower for k in doc_keywords) and suffix_lower in doc_exts:
                    files_by_type["docs"].append(mf)
                    docs.append(p)
                else:
                    files_by_type["others"].append(mf)

        return files_by_type, docs

    @classmethod
    def find_mod_roots(cls, dir_path: Path) -> List[Path]:
        """Locate all mod roots (subfolders with manifest.json or root content packs)."""
        roots = []
        has_manifest_or_pack = False

        for root, _, files in os.walk(dir_path):
            p_root = Path(root)
            lower_files = [f.lower() for f in files]
            if "manifest.json" in lower_files:
                roots.append(p_root)
                has_manifest_or_pack = True
            elif "content.json" in lower_files or "texture.json" in lower_files:
                roots.append(p_root)
                has_manifest_or_pack = True

        # If manifests or content packs exist, return those roots (filtering nested children)
        if has_manifest_or_pack:
            filtered_roots = []
            for r in sorted(roots, key=lambda p: len(p.parts)):
                if not any(r != other and r.is_relative_to(other) for other in filtered_roots):
                    filtered_roots.append(r)
            return filtered_roots

        # If no manifest/pack exists (e.g. XNB mod or unknown folder), root is the top directory
        return [dir_path]
