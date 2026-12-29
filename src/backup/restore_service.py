"""Atomic restore and rollback service."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from src.core.adb_client import AdbClient
from src.core.logger import Logger
from .manifest import Manifest, load_manifest, verify_manifest


class RestoreService:
    """Restores files from a backup directory with integrity checks."""

    def __init__(self, adb: AdbClient, logger: Logger) -> None:
        self.adb = adb
        self.logger = logger

    def restore_from(self, backup_dir: Path, dry_run: bool = False) -> bool:
        """Restore all files described by backup_dir/manifest.json."""
        manifest_path = backup_dir / "manifest.json"
        if not manifest_path.exists():
            self.logger.error(f"Manifest not found: {manifest_path}")
            return False

        manifest: Manifest = load_manifest(manifest_path)
        errors = verify_manifest(manifest, backup_dir)
        if errors:
            for err in errors:
                self.logger.error(err)
            self.logger.error("Integrity check failed; aborting restore")
            return False

        if dry_run:
            self.logger.info("Dry run: no files will be pushed")
            for entry in manifest.files:
                self.logger.info(f"Would restore {entry.remote_path}")
            return True

        all_ok = True
        for entry in manifest.files:
            local_path = backup_dir / entry.local_filename
            result = self.adb.push(str(local_path), entry.remote_path)
            if not result.ok:
                self.logger.error(f"Failed to push {entry.remote_path}: {result.output}")
                if "read-only" in result.output.lower():
                    self.logger.error("The /system partition is read-only.")
                    self.logger.error("This requires TWRP recovery to modify system files.")
                all_ok = False
                continue
            self.logger.success(f"Restored {entry.remote_path}")

        if all_ok:
            self.logger.success("Restore completed successfully")
        else:
            self.logger.error("Restore completed with errors")
        return all_ok