# -*- coding: utf-8 -*-
"""Transactional 8-stage installation pipeline with CAS backup and rollback."""
import os
import shutil
import uuid
from pathlib import Path
from typing import List, Optional, Dict, Tuple
from datetime import datetime, timezone

from stardew_mod_intel.interfaces.installation_handler import IInstallationHandler
from stardew_mod_intel.core.config import get_config
from stardew_mod_intel.core.errors import (
    StorageError, 
    ValidationError, 
    RollbackFailedError
)
from stardew_mod_intel.models.mod import ModManifest, InstallationType
from stardew_mod_intel.models.installation import (
    InstallationPlan, 
    FileOperation, 
    FileAction, 
    RollbackJournal
)
from stardew_mod_intel.models.analysis import ModAnalysis
from stardew_mod_intel.storage.cas_vault import CASVault
from stardew_mod_intel.storage.database import get_db_manager
from stardew_mod_intel.storage.repositories import ModRepository
from stardew_mod_intel.forensics.analyzer import ModForensicsAnalyzer
from stardew_mod_intel.installer.router import DestinationRouter
from stardew_mod_intel.installer.ownership import FileOwnershipTracker
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("installer.pipeline")

class InstallationPipeline(IInstallationHandler):
    """Orchestrates the 8-stage safe installation transaction."""

    def __init__(self, game_root: Path, vault: Optional[CASVault] = None):
        config = get_config()
        config.validate_disk_d_path(game_root)
        self.game_root = game_root
        self.vault = vault or CASVault()
        self.ownership = FileOwnershipTracker()
        self.mod_repo = ModRepository()

    # -------------------------------------------------------------------------
    # Stage 1: SCAN
    # -------------------------------------------------------------------------
    def scan(self, source_path: Path) -> ModAnalysis:
        analyzer = ModForensicsAnalyzer()
        return analyzer.analyze(source_path)

    # -------------------------------------------------------------------------
    # Stage 2: PLAN
    # -------------------------------------------------------------------------
    def create_plan(self, manifest_or_analysis: any) -> InstallationPlan:
        """Formulate an installation plan specifying every file operation."""
        if isinstance(manifest_or_analysis, ModAnalysis):
            analysis = manifest_or_analysis
            manifest = analysis.manifest
            source_root = analysis.mod_root
            inst_type = analysis.installation_mechanism
        elif isinstance(manifest_or_analysis, ModManifest):
            manifest = manifest_or_analysis
            source_root = Path(manifest_or_analysis.files[0].relative_path).parent if manifest_or_analysis.files else Path(".")
            inst_type = manifest.installation_type
        else:
            raise ValidationError("Expected ModAnalysis or ModManifest to formulate plan")

        mod_id = manifest.unique_id if manifest else source_root.name
        operations: List[FileOperation] = []
        total_size = 0
        requires_backup = False

        # Special handling for MANUAL_XNB targeting Content/
        if inst_type == InstallationType.MANUAL_XNB:
            content_sub = source_root / "Content"
            scan_dir = content_sub if content_sub.exists() else source_root
            dest_dir = self.game_root / "Content"

            for root, _, files in os.walk(scan_dir):
                for file in files:
                    src_file = Path(root) / file
                    if not src_file.suffix.lower() == ".xnb":
                        continue  # Skip non-XNB files (docs/notes) for direct Content overwrites
                    
                    rel = src_file.relative_to(scan_dir)
                    dst_file = dest_dir / rel
                    total_size += src_file.stat().st_size
                    src_hash = FileOwnershipTracker.compute_sha256(src_file)

                    if dst_file.exists():
                        action = FileAction.OVERWRITE
                        orig_hash = FileOwnershipTracker.compute_sha256(dst_file)
                        requires_backup = True
                    else:
                        action = FileAction.CREATE
                        orig_hash = None

                    op = FileOperation(
                        source_path=str(src_file),
                        destination_path=str(dst_file),
                        action=action,
                        original_file_sha256=orig_hash,
                        written_sha256=src_hash
                    )
                    operations.append(op)

        else:
            # Standard Mods/ routing
            dest_root = DestinationRouter.resolve_destination_root(
                self.game_root, inst_type, manifest, source_root.name
            )

            for root, _, files in os.walk(source_root):
                for file in files:
                    src_file = Path(root) / file
                    rel = src_file.relative_to(source_root)
                    dst_file = dest_root / rel
                    total_size += src_file.stat().st_size
                    src_hash = FileOwnershipTracker.compute_sha256(src_file)

                    if dst_file.exists():
                        action = FileAction.OVERWRITE
                        orig_hash = FileOwnershipTracker.compute_sha256(dst_file)
                        requires_backup = True
                    else:
                        action = FileAction.CREATE
                        orig_hash = None

                    op = FileOperation(
                        source_path=str(src_file),
                        destination_path=str(dst_file),
                        action=action,
                        original_file_sha256=orig_hash,
                        written_sha256=src_hash
                    )
                    operations.append(op)

        plan = InstallationPlan(
            plan_id=str(uuid.uuid4()),
            mod_unique_id=mod_id,
            operations=operations,
            required_disk_space_bytes=total_size,
            requires_backup=requires_backup,
            is_dry_run_verified=False
        )
        return plan

    # -------------------------------------------------------------------------
    # Stage 3: DRY RUN (Pre-flight audit & Unknown Modification Shield)
    # -------------------------------------------------------------------------
    def dry_run(self, plan: InstallationPlan) -> Tuple[bool, List[str]]:
        """Pre-flight security and conflict audit without touching files."""
        issues = []

        # Check required disk space
        usage = shutil.disk_usage(self.game_root)
        if usage.free < (plan.required_disk_space_bytes + 50 * 1024 * 1024):
            issues.append(f"Insufficient disk space: Need {plan.required_disk_space_bytes} bytes, free: {usage.free} bytes.")

        # Inspect destination targets for unknown modifications
        for op in plan.operations:
            dst = Path(op.destination_path)
            if op.action == FileAction.OVERWRITE:
                rel_to_game = str(dst.relative_to(self.game_root)).replace("\\", "/")
                # Check if it is a vanilla file in Content/
                if "content/" in rel_to_game.lower():
                    baseline_hash = self.ownership.get_vanilla_baseline(rel_to_game)
                    current_owner = self.ownership.get_ownership(rel_to_game)

                    # Case 1: Unowned file that differs from vanilla baseline
                    if not current_owner and baseline_hash and op.original_file_sha256 != baseline_hash:
                        issues.append(
                            f"UNKNOWN MODIFICATION SHIELD: Destination vanilla file '{rel_to_game}' has been modified "
                            f"by an untracked external tool or manual edit (Hash mismatch: {op.original_file_sha256[:12]} vs baseline {baseline_hash[:12]}). "
                            f"Refusing to silently overwrite unknown user data."
                        )
                    # Case 2: Owned file that was externally tampered with
                    elif current_owner and current_owner.get("installed_sha256") and op.original_file_sha256 != current_owner["installed_sha256"]:
                        issues.append(
                            f"UNKNOWN MODIFICATION SHIELD: Tracked file '{rel_to_game}' was modified externally "
                            f"after installation by '{current_owner['owner_mod_unique_id']}'. "
                            f"Refusing to silently overwrite unknown user data."
                        )

        is_clean = (len(issues) == 0)
        plan.is_dry_run_verified = is_clean
        return is_clean, issues

    # -------------------------------------------------------------------------
    # Stage 5: BACKUP
    # -------------------------------------------------------------------------
    def create_backups(self, plan: InstallationPlan) -> Dict[str, str]:
        """Store all files that will be overwritten into the CAS vault."""
        backups: Dict[str, str] = {}
        for op in plan.operations:
            if op.action == FileAction.OVERWRITE:
                dst = Path(op.destination_path)
                blob = self.vault.store_file(dst)
                backups[op.destination_path] = blob.sha256
                logger.info(f"Backed up pre-existing file {dst.name} into CAS vault (SHA-256: {blob.sha256[:12]})")
        return backups

    # -------------------------------------------------------------------------
    # Stage 6 & 7: APPLY & VERIFY
    # -------------------------------------------------------------------------
    def execute_installation(self, plan: InstallationPlan) -> RollbackJournal:
        """Execute installation atomically with rollback journal recording."""
        if not plan.is_dry_run_verified:
            clean, issues = self.dry_run(plan)
            if not clean:
                raise ValidationError(f"Dry run pre-flight check failed: {'; '.join(issues)}")

        journal = RollbackJournal(
            transaction_id=str(uuid.uuid4()),
            timestamp=datetime.now(timezone.utc).isoformat(),
            executed_operations=[],
            is_committed=False,
            is_rolled_back=False
        )

        # 1. Backups
        backups = self.create_backups(plan)

        try:
            # 2. Apply operations
            for op in plan.operations:
                dst = Path(op.destination_path)
                src = Path(op.source_path)

                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                journal.executed_operations.append(op)

            # 3. Verify
            for op in plan.operations:
                dst = Path(op.destination_path)
                if not dst.exists():
                    raise StorageError(f"Verification failed: Expected file missing at '{dst}'")
                actual_hash = FileOwnershipTracker.compute_sha256(dst)
                if actual_hash != op.written_sha256:
                    raise StorageError(f"Verification hash mismatch at '{dst}': expected {op.written_sha256}, got {actual_hash}")

            # 4. Commit into Database
            for op in plan.operations:
                dst = Path(op.destination_path)
                rel_to_game = str(dst.relative_to(self.game_root))
                backup_digest = backups.get(op.destination_path)
                is_vanilla = "content" in rel_to_game.lower()

                self.ownership.record_ownership(
                    relative_path=rel_to_game,
                    owner_mod_id=plan.mod_unique_id,
                    installed_sha256=op.written_sha256,
                    original_sha256=op.original_file_sha256,
                    backup_blob_digest=backup_digest,
                    is_vanilla=is_vanilla
                )

            journal.is_committed = True
            logger.info(f"Installation transaction '{journal.transaction_id}' committed successfully for '{plan.mod_unique_id}'.")
            return journal

        except Exception as e:
            logger.error(f"Installation failed on '{plan.mod_unique_id}': {e}. Initiating automatic rollback...")
            self.rollback(journal)
            raise StorageError(f"Installation aborted and cleanly rolled back: {e}") from e

    # -------------------------------------------------------------------------
    # ROLLBACK: Reverses executed operations
    # -------------------------------------------------------------------------
    def rollback(self, journal: RollbackJournal) -> None:
        """Rollback executed operations in reverse order, restoring backups."""
        errors = []
        for op in reversed(journal.executed_operations):
            dst = Path(op.destination_path)
            try:
                if op.action == FileAction.CREATE:
                    if dst.exists():
                        dst.unlink(missing_ok=True)
                        try:
                            dst.parent.rmdir()
                        except OSError:
                            pass
                elif op.action == FileAction.OVERWRITE:
                    if op.original_file_sha256 and self.vault.has_blob(op.original_file_sha256):
                        self.vault.restore_file(op.original_file_sha256, dst)
            except Exception as e:
                errors.append(f"Failed to rollback {dst}: {e}")

        journal.is_rolled_back = True
        if errors:
            raise RollbackFailedError(f"Rollback encountered errors: {'; '.join(errors)}")
        logger.info(f"Rollback completed cleanly for transaction '{journal.transaction_id}'.")
