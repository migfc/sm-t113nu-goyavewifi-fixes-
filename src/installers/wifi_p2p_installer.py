"""Wi-Fi P2P fix installer orchestrating backup -> push -> health check."""

from __future__ import annotations

from pathlib import Path
from typing import List

from src.core.adb_client import AdbClient
from src.core.constants import (
    DEVICE_P2P_SUPPLICANT_OVERLAY,
    DEVICE_SYSTEM_ETC_WIFI,
    DEVICE_WPA_SUPPLICANT_CONF,
    DEVICE_WPA_SUPPLICANT_OVERLAY,
)
from src.core.logger import Logger
from src.backup.backup_service import BackupService
from src.backup.restore_service import RestoreService


class WifiP2PInstaller:
    """Orchestrates installation of Wi-Fi P2P fixes on the device."""

    def __init__(
        self,
        adb: AdbClient,
        logger: Logger,
        backup_service: BackupService,
        restore_service: RestoreService,
    ) -> None:
        self.adb = adb
        self.logger = logger
        self.backup_service = backup_service
        self.restore_service = restore_service

    def _critical_files(self) -> List[str]:
        return [
            DEVICE_WPA_SUPPLICANT_CONF,
            DEVICE_WPA_SUPPLICANT_OVERLAY,
            DEVICE_P2P_SUPPLICANT_OVERLAY,
        ]

    def install(
        self,
        source_dir: Path,
        backup_tag: str = "pre-p2p-fix",
        dry_run: bool = False,
    ) -> bool:
        """Install fixes from ``source_dir`` onto the device.

        Steps: backup -> push -> chmod/chown -> health check -> rollback on failure.
        """
        if not self.adb.is_connected():
            self.logger.error("No device connected")
            return False

        # 1. Backup
        self.logger.step("Creating pre-install backup")
        backup_dir = self.backup_service.backup_files(
            self._critical_files(), tag=backup_tag
        )

        # 2. Push
        self.logger.step("Pushing fix files")
        pushed: List[Path] = []
        for src_file in sorted(source_dir.glob("*.conf")):
            remote = f"{DEVICE_SYSTEM_ETC_WIFI}/{src_file.name}"
            if dry_run:
                self.logger.info(f"[dry-run] Would push {src_file} -> {remote}")
                continue
            result = self.adb.push(str(src_file), remote)
            if not result.ok:
                self.logger.error(f"Push failed for {src_file.name}: {result.output}")
                self.logger.warn("Rolling back")
                self.restore_service.restore_from(backup_dir)
                return False
            pushed.append(src_file)
            self.logger.success(f"Pushed {src_file.name}")

        # 3. Health check
        if not dry_run:
            self.logger.step("Running health check")
            if not self._health_check():
                self.logger.error("Health check failed; rolling back")
                self.restore_service.restore_from(backup_dir)
                return False

        self.logger.success("Installation completed successfully")
        return True

    def _health_check(self) -> bool:
        """Basic post-install validation."""
        for remote in self._critical_files():
            result = self.adb.shell(f"test -f {remote} && echo OK")
            if "OK" not in result.stdout:
                self.logger.error(f"Missing after install: {remote}")
                return False
        return True