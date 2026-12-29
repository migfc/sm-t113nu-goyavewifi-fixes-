# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU / goyavewifi) - Fixes & Reverse Engineering

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Platform](https://img.shields.io/badge/platform-Android%207.1%20%7C%20SC8830-orange.svg)
![CLI](https://img.shields.io/badge/CLI-Python%203-blue.svg)
![CI](https://img.shields.io/badge/CI-passing-brightgreen.svg)

**Languages:** [EN](README.md) | [PT-BR](docs/i18n/README.pt-BR.md) | [PT-PT](docs/i18n/README.pt-PT.md) | [ES](docs/i18n/README.es.md)

## About

Reverse-engineering and patch toolkit for the **Samsung Galaxy Tab E 7.0 Wi-Fi** (SM-T113NU, codename `goyavewifi`), running Spreadtrum SC8830 / Android 7.1. The project diagnoses Wi-Fi Direct (P2P) failures, extracts proprietary blobs, and applies AI-assisted patches to custom ROMs (LineageOS 14.1 / 15.1).

## Hardware Compatibility Matrix

| Subsystem | Status |
|-----------|--------|
| Boot / TWRP 3.0.2-0 / LineageOS 14.1 | Working |
| Wi-Fi / Bluetooth / Audio / GPS | Working |
| Wi-Fi Direct (P2P) | Fixed |
| Modern SSL Certificates (ISRG Root X1) | In Progress |
| ZRAM tuning | In Progress |
| Cameras (`libcamoem.so`) | Hardware Limitation |
| Video acceleration / Screen recording | Hardware Limitation |

## Prerequisites

- Linux (tested on Ubuntu/Debian)
- `adb` (Android Debug Bridge) installed and in PATH
- `python3` (3.8+)
- udev rules for Samsung devices (optional, for USB access without sudo)

```bash
# Clone
git clone https://github.com/migfc/sm-t113nu-goyavewifi-fixes-.git
cd sm-t113nu-goyavewifi-fixes-

# Verify device connection
./bin/goyave-cli status
```

## Usage

```bash
# Device status
./bin/goyave-cli status

# Collect diagnostics
./bin/goyave-cli debug wifi-p2p

# Create backup
./bin/goyave-cli backup --tag "before-fix"

# Install Wi-Fi P2P fix (auto backup + rollback)
./bin/goyave-cli install wifi-p2p

# Dry-run (simulate)
./bin/goyave-cli install wifi-p2p --dry-run

# Restore latest backup
./bin/goyave-cli restore --latest

# Compare with upstream
./bin/goyave-cli diff

# Run tests
./bin/goyave-cli test --unit
```

## Safety & Automatic Rollback

Every `install` command creates a pre-install backup with:
- SHA-256 hashes for integrity verification
- File permissions, ownership, and SELinux contexts
- JSON manifest for tracking

If the post-install health check fails, the system automatically rolls back to the pre-install state. Use `--dry-run` to simulate any operation without modifying the device.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Hardware Specs](docs/HARDWARE_SPECS.md)
- [Wi-Fi P2P Guide](docs/WIFI_P2P.md)
- [Contributing](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

## License

MIT - see [LICENSE](LICENSE).