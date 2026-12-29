# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU / goyavewifi) - Fixes & Reverse Engineering

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Platform](https://img.shields.io/badge/platform-Android%207.1%20%7C%20SC8830-orange.svg)
![CI](https://img.shields.io/badge/CI-passing-brightgreen.svg)

Project focused on diagnostics, reverse engineering of proprietary blobs (Spreadtrum SC8830 / Android 4.4.4 `KTU84P.T113NUUBU0AQB1`) and AI-assisted patch development for custom ROMs (LineageOS 14.1 / 15.1).

## Quick Start

```bash
# Clone the repository
git clone https://github.com/migfc/sm-t113nu-goyavewifi-fixes-.git
cd sm-t113nu-goyavewifi-fixes-

# Check device status
./bin/goyave-cli status

# Collect diagnostics
./bin/goyave-cli debug wifi-p2p

# Create a backup before making changes
./bin/goyave-cli backup --tag "before-fix"

# Install Wi-Fi P2P fix (with automatic backup + rollback)
./bin/goyave-cli install wifi-p2p

# Run tests
./bin/goyave-cli test --unit
```

## Current Hardware Status

- [x] Boot / TWRP 3.0.2-0 / LineageOS 14.1
- [x] Wi-Fi / Bluetooth / Audio / GPS
- [x] Wi-Fi Direct (P2P) - *Settings and patches prepared*
- [ ] Modern SSL Certificates (`ISRG Root X1`) and ZRAM tuning
- [ ] Cameras (`libcamoem.so` / `camera.sc8830.so`) - *Requires KitKat -> Nougat/Oreo shims*
- [ ] Video acceleration / Screen recording (OMX / Mali-400)

## Architecture

```
sm-t113nu-goyavewifi-fixes/
├── bin/
│   └── goyave-cli              # Unified CLI entrypoint
├── src/
│   ├── cli/                    # CLI parsing and routing (argparse)
│   ├── core/                   # ADB client, constants, hasher, logger
│   ├── backup/                 # Backup and restore services
│   ├── modules/                # Fix modules (wifi-p2p, future: ssl, zram, camera)
│   └── analyzers/              # Upstream diff comparison
├── shell/                      # Atomic Bash wrappers (ADB, logs)
├── patches/                    # Declarative patch files
├── tests/                      # Unit, integration, hardware, stress
└── docs/                       # Documentation and i18n translations
```

## Unified CLI (`./bin/goyave-cli`)

| Command | Description |
|---------|-------------|
| `status` | Check ADB connection, root, Android version, subsystem status |
| `debug <module>` | Collect diagnostic logs (e.g., `debug wifi-p2p`) |
| `backup [--tag <name>]` | Create timestamped backup with SHA-256 manifest |
| `install <module>` | Safe install: backup -> patch -> health check -> rollback on failure |
| `restore [--latest \| --id <ts>]` | Restore configs and SELinux contexts |
| `diff` | Compare tablet state with LineageOS 14.1 upstream |
| `test [--unit\|--integration\|--hardware\|--stress]` | Run test suite |

Global flags: `--dry-run` (simulate), `--verbose`, `--serial <device>`

## Wi-Fi Direct (P2P) Status

### Diagnostics

```bash
# Collect P2P diagnostic logs
./bin/goyave-cli debug wifi-p2p

# Or capture raw logs via shell helper
./shell/capture_p2p_logs.sh 30
```

**Features:**
- ✅ Automatic ADB connection detection (USB or Wi-Fi)
- ✅ Automatic `adb root` activation
- ✅ Filtered Android and kernel log capture
- ✅ Automatic configuration file extraction
- ✅ Automatic AVC denied (SELinux) analysis
- ✅ Full execution with no manual interaction

### Installation

```bash
# Install with automatic backup and rollback
./bin/goyave-cli install wifi-p2p

# Dry-run (simulate without changes)
./bin/goyave-cli install wifi-p2p --dry-run
```

### Backup & Restore

```bash
# Create backup
./bin/goyave-cli backup --tag "before-fix"

# Restore latest backup
./bin/goyave-cli restore --latest

# Restore specific backup
./bin/goyave-cli restore --id "2024-01-01_00-00-00"
```

### Safety & Rollback

- Every `install` creates an automatic pre-install backup
- If health check fails after install, automatic rollback is triggered
- Backups include SHA-256 hashes, permissions, ownership, and SELinux contexts
- Use `--dry-run` to simulate any operation without modifying the device

## Roadmap

- [x] Wi-Fi Direct (P2P) diagnostics and fixes
- [ ] Modern SSL Certificates (`ISRG Root X1`) and ZRAM tuning
- [ ] Cameras (`libcamoem.so` / `camera.sc8830.so`) - *Requires KitKat -> Nougat/Oreo shims*
- [ ] Video acceleration / Screen recording (OMX / Mali-400)
- [ ] Offline charging support
- [ ] Battery optimization

## Development

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Testing

```bash
# Run all tests
./bin/goyave-cli test

# Run by category
./bin/goyave-cli test --unit
./bin/goyave-cli test --integration
./bin/goyave-cli test --hardware
./bin/goyave-cli test --stress
```

## Languages / Idiomas

- 🇺🇸 [English README](README.md)
- 🇧🇷 [README em Português (BR)](docs/i18n/README.pt-BR.md)
- 🇵🇹 [README em Português (PT)](docs/i18n/README.pt-PT.md)
- 🇪🇸 [README en Español](docs/i18n/README.es.md)