"""Wi-Fi Direct (P2P) fix module for SM-T113NU."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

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
from src.installers.wifi_p2p_installer import WifiP2PInstaller
from src.modules.base_module import BaseModule


class WifiP2PModule(BaseModule):
    """Wi-Fi Direct (P2P) diagnostic and fix module."""

    name = "wifi-p2p"
    description = "Wi-Fi Direct (P2P) interface and SELinux fixes"

    def __init__(self, adb: AdbClient, logger: Logger) -> None:
        super().__init__(adb, logger)
        self.backup_service = BackupService(adb=adb, logger=logger)
        self.restore_service = RestoreService(adb=adb, logger=logger)
        self.installer = WifiP2PInstaller(
            adb=adb, logger=logger,
            backup_service=self.backup_service, restore_service=self.restore_service,
        )

    def debug(self) -> bool:
        """Collect P2P diagnostic logs."""
        self.logger.step("Collecting Wi-Fi P2P diagnostics")
        self.logger.info("Checking P2P interface status")
        result = self.adb.shell("ip link show p2p0 2>/dev/null || echo 'p2p0 not found'")
        self.logger.info(result.stdout.strip() or "No output")
        self.logger.info("Checking wpa_supplicant process")
        result = self.adb.shell("ps | grep wpa_supplicant | grep -v grep || echo 'not running'")
        self.logger.info(result.stdout.strip() or "No output")
        return True

    def install(self, source_dir: Optional[Path] = None, dry_run: bool = False) -> bool:
        """Install Wi-Fi P2P fixes."""
        if source_dir is None:
            source_dir = Path("patches/wifi_p2p/wifi_configs")
        return self.installer.install(source_dir, dry_run=dry_run)

    def health_check(self) -> bool:
        """Verify P2P fix is working."""
        for remote in [DEVICE_WPA_SUPPLICANT_CONF, DEVICE_WPA_SUPPLICANT_OVERLAY, DEVICE_P2P_SUPPLICANT_OVERLAY]:
            result = self.adb.shell(f"test -f {remote} && echo OK")
            if "OK" not in result.stdout:
                self.logger.error(f"Missing after install: {remote}")
                return False
        return True

    def status(self) -> str:
        """Return P2P subsystem status."""
        result = self.adb.shell("ip link show p2p0 2>/dev/null | head -1")
        if "p2p0" in result.stdout:
            return "interface up"
        return "interface down"