"""Centralized constants for the SM-T113NU P2P toolkit.

All device paths and magic values live here so that the rest of the codebase
never hardcodes them. This is the single source of truth for paths, commands
and thresholds.
"""

from pathlib import Path
from typing import Final

# --- Device identity -------------------------------------------------------
DEVICE_MODEL: Final[str] = "SM-T113NU"
DEVICE_CODENAME: Final[str] = "goyavewifi"
DEVICE_SOC: Final[str] = "Spreadtrum SC8830"
DEVICE_ANDROID_VERSION: Final[str] = "7.1"
DEVICE_KERNEL: Final[str] = "3.10.17"

# --- Device (Android) filesystem paths ------------------------------------
DEVICE_SYSTEM_DIR: Final[str] = "/system"
DEVICE_SYSTEM_ETC_WIFI: Final[str] = "/system/etc/wifi"
DEVICE_SYSTEM_SECURITY_CACERTS: Final[str] = "/system/etc/security/cacerts"
DEVICE_DATA_MISC_WIFI: Final[str] = "/data/misc/wifi"
DEVICE_DATA_LOCAL_TMP: Final[str] = "/data/local/tmp"

DEVICE_WPA_SUPPLICANT_CONF: Final[str] = "/system/etc/wifi/wpa_supplicant.conf"
DEVICE_WPA_SUPPLICANT_OVERLAY: Final[str] = "/system/etc/wifi/wpa_supplicant_overlay.conf"
DEVICE_P2P_SUPPLICANT_OVERLAY: Final[str] = "/system/etc/wifi/p2p_supplicant_overlay.conf"

DEVICE_SEPOLICY_DIR: Final[str] = "/system/etc/selinux"
DEVICE_INIT_RC: Final[str] = "/init.rc"

DEVICE_WLAN_INTERFACE: Final[str] = "wlan0"
DEVICE_P2P_INTERFACE: Final[str] = "p2p0"
DEVICE_P2P_DEV_INTERFACE: Final[str] = "p2p-dev-wlan0"

# --- Project (host) paths --------------------------------------------------
PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
LOGS_DIR: Final[Path] = PROJECT_ROOT / "logs"
BACKUPS_DIR: Final[Path] = PROJECT_ROOT / "backups"
PATCHES_DIR: Final[Path] = PROJECT_ROOT / "patches" / "wifi_p2p"
DOCS_DIR: Final[Path] = PROJECT_ROOT / "docs"

# --- Timeouts (seconds) ----------------------------------------------------
ADB_TIMEOUT_SHORT: Final[int] = 5
ADB_TIMEOUT_MEDIUM: Final[int] = 10
ADB_TIMEOUT_LONG: Final[int] = 30

# --- Wi-Fi toggle cycle defaults -------------------------------------------
WIFI_CYCLE_COUNT: Final[int] = 3
WIFI_CYCLE_SLEEP: Final[float] = 1.0

# --- Hashing ----------------------------------------------------------------
HASH_ALGORITHM: Final[str] = "sha256"