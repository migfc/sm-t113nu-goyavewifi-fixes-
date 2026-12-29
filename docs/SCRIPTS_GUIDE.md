# Scripts Guide

## Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)

A comprehensive guide to all available scripts in this repository.

---

## Diagnostic Scripts

### `scripts/debug_wifi_p2p.sh`

Main entry point wrapper for Wi-Fi P2P diagnostics.

**Usage:**
```bash
# Standard execution (15-second capture)
./scripts/debug_wifi_p2p.sh

# Custom duration (e.g., 30 seconds)
./scripts/debug_wifi_p2p.sh 30
```

**Features:**
- Automatic ADB connection detection (USB or Wi-Fi)
- Automatic `adb root` activation
- Filtered Android and kernel log capture
- Automatic configuration file extraction
- Automatic AVC denied (SELinux) analysis

---

### `scripts/wifi_p2p/install_patches.sh`

Patch installation script with backup capability.

**Usage:**
```bash
./scripts/wifi_p2p/install_patches.sh --all      # Install with backup
./scripts/wifi_p2p/install_patches.sh --backup   # Only create backup
./scripts/wifi_p2p/install_patches.sh --install  # Only install
./scripts/wifi_p2p/install_patches.sh --test     # Test P2P interface
./scripts/wifi_p2p/install_patches.sh --help     # Show help
```

---

## Recovery Scripts

### `scripts/extract_current_state.sh`

Extracts the current state of the tablet (useful when device is already working).

**Usage:**
```bash
# First, connect the tablet
adb connect <IP>:5555

# Run the extraction script
./scripts/extract_current_state.sh
```

**What it extracts:**
- Wi-Fi configuration files from `/system/etc/wifi/`
- `build.prop` and `default.prop`
- Init scripts
- `getprop` output
- SELinux policy

**Output:**
- All files saved in `logs/tablet_dump/`

---

### `scripts/compare_with_upstream.sh`

Compares tablet configuration with LineageOS 14.1 upstream device tree.

**Usage:**
```bash
./scripts/compare_with_upstream.sh
```

**What it does:**
- Clones LineageOS 14.1 device tree (`cm-14.1`)
- Locates Wi-Fi related files
- Generates diffs between tablet and upstream
- Saves patches in `patches/recovered_fixes/`

---

### `scripts/apply_fix.sh`

Applies recovered fixes to a clean installation.

**Usage:**
```bash
./scripts/apply_fix.sh --apply     # Apply fixes (with backup)
./scripts/apply_fix.sh --verify    # Verify if fix applied
./scripts/apply_fix.sh --help      # Show help
```

---

## Test Scripts

### `scripts/test_connection.sh`

Tests ADB connection and device information.

**Usage:**
```bash
./scripts/test_connection.sh
```

**Tests:**
- ADB installation
- Device connection
- Device model verification
- Root access
- System mount status
- Wi-Fi interfaces

---

### `scripts/test_patches.sh`

Comprehensive test suite for all patches and scripts.

**Usage:**
```bash
./scripts/test_patches.sh
```

**Tests:**
- Required directories
- Script structure and permissions
- Shellcheck compliance
- Patch file existence
- Documentation presence

---

## Module Scripts (Clean Code Architecture)

Located in `scripts/wifi_p2p/`:

| Script | Purpose |
|--------|---------|
| `config.sh` | Configuration variables |
| `logger.sh` | Logging and output functions |
| `adb_helper.sh` | ADB helper functions |
| `wifi_capture.sh` | Wi-Fi data capture functions |
| `p2p_diagnostic.sh` | P2P diagnostic and analysis functions |
| `main.sh` | Main orchestrator |

---

## Quick Start Guide

### For a working tablet (extract and compare):

```bash
# 1. Connect tablet
adb connect <IP>:5555

# 2. Extract current state
./scripts/extract_current_state.sh

# 3. Compare with upstream
./scripts/compare_with_upstream.sh

# 4. Review generated patches
ls -la patches/recovered_fixes/
```

### For a new installation (diagnose and fix):

```bash
# 1. Connect tablet
adb connect <IP>:5555

# 2. Run diagnostics
./scripts/debug_wifi_p2p.sh

# 3. Install patches
./scripts/wifi_p2p/install_patches.sh --all

# 4. Test
./scripts/wifi_p2p/install_patches.sh --test
```

### Run tests:

```bash
# Test connection
./scripts/test_connection.sh

# Test all patches
./scripts/test_patches.sh
```

---

## Directory Structure

```
scripts/
├── debug_wifi_p2p.sh              # Entry point
├── install_patches.sh             # Patch installer
├── test_connection.sh             # Connection tester
├── test_patches.sh                # Test suite
├── extract_current_state.sh       # State extraction
├── compare_with_upstream.sh       # Upstream comparison
├── apply_fix.sh                   # Fix application
└── wifi_p2p/                      # Modular scripts
    ├── config.sh
    ├── logger.sh
    ├── adb_helper.sh
    ├── wifi_capture.sh
    ├── p2p_diagnostic.sh
    └── main.sh
```

---

## Troubleshooting

### No ADB device connected

```bash
adb devices  # Should show your device
adb kill-server && adb start-server
```

### Root access denied

```bash
adb root
adb remount
```

### Interface p2p0 not appearing

```bash
# Check if wpa_supplicant is running
adb shell ps | grep wpa

# Restart Wi-Fi services
adb shell svc wifi disable
adb shell svc wifi enable
```

---

## Documentation Index

- `README.md` - Main documentation (English)
- `README_PT.md` - Main documentation (Portuguese)
- `docs/en/WIFI_P2P.md` - Technical P2P documentation
- `docs/en/RECOVERED_FIX.md` - Recovered fix guide (PT-BR)
- `docs/en/SCRIPTS_GUIDE.md` - This document