"""Backup service implementation."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from src.core.adb_client import AdbClient
from src.core.constants import BACKUPS_DIR
from src.core.file_hasher import sha256_file
from src.core.logger import Logger
from .manifest import Manifest, ManifestEntry, create_manifest, save_manifest


class BackupService:
    """Creates timestamped backups of device files via ADB."""

    def __init__(self, adb: AdbClient, logger: Logger, backup_root: Path = BACKUPS_DIR) -> None:
        self.adb = adb
        self.logger = logger
        self.backup_root = backup_root

    def backup_files(self, remote_paths: List[str], tag: str = "manual", device: str = "SM-T113NU") -> Path:
        """Pull remote_paths from device into a new backup directory."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        backup_dir = self.backup_root / f"{tag}_{timestamp}"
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
            entries.append(ManifestEntry(remote_path=remote, local_filename=local_name, description=f"Backup of {remote}"))

        manifest = create_manifest(tag=tag, device=device, entries=entries)
        save_manifest(manifest, backup_dir / "manifest.json")
        self.logger.info(f"Backup saved to {backup_dir}")
        return backup_dir