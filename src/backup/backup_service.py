"""Snapshot creation service for device configurations."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import List

from src.core.adb_client import AdbClient
from src.core.constants import BACKUPS_DIR
from src.core.logger import Logger
from .manifest import Manifest, ManifestEntry, create_manifest, save_manifest


class BackupService:
    """Creates timestamped backups of device files via ADB."""

    def __init__(self, adb: AdbClient, logger: Logger, backup_root: Path = BACKUPS_DIR) -> None:
        self.adb = adb
        self.logger = logger
        self.backup_root = backup_root

    def _backup_dir(self, tag: str) -> Path:
        return self.backup_root / f"{tag}_{self._timestamp()}"

    @staticmethod
    def _timestamp() -> str:
        from datetime import datetime

        return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    def backup_files(
        self,
        remote_paths: List[str],
        tag: str = "manual",
        device: str = "SM-T113NU",
    ) -> Path:
        """Pull ``remote_paths`` from the device into a new backup directory.

        Returns the path of the created backup directory.
        """
        backup_dir = self._backup_dir(tag)
        backup_dir.mkdir(parents=True, exist_ok=True)

        entries: List[ManifestEntry] = []
        for remote in remote_paths:
            local_name = Path(remote).name
            local_path = backup_dir / local_name
            result = self.adb.pull(remote, str(local_path))
            if not result.ok:
                self.logger.warn(f"Could not pull {remote}: {result.output}")
                continue
            self.logger.success(f"Backed up {remote}")
            entries.append(
                ManifestEntry(
                    remote_path=remote,
                    local_filename=local_name,
                    description=f"Backup of {remote}",
                )
            )

        manifest = create_manifest(tag=tag, device=device, entries=entries)
        save_manifest(manifest, backup_dir / "manifest.json")
        self.logger.info(f"Backup saved to {backup_dir}")
        return backup_dir