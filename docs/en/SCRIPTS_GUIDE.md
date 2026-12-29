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

---

### `scripts/clone_upstream.py`

Clones LineageOS 14.1 device tree.

**Usage:**
```bash
python3 scripts/clone_upstream.py
```

---

### `scripts/analyze_diff.py`

Compares tablet configuration with upstream and generates analysis.

**Usage:**
```bash
python3 scripts/analyze_diff.py
```

**Output:**
- `logs/diff_report.md` - Complete analysis report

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

---

### `scripts/test_patches.sh`

Comprehensive test suite for all patches and scripts.

**Usage:**
```bash
./scripts/test_patches.sh
```

---

## Module Scripts (Clean Code Architecture)

Located in `scripts/wifi_p2p/`:

| Script | Purpose |
|--------|---------|
| `config.sh` | Configuration variables |
| `logger.sh` | Logging and output functions |
| `adb_helper.sh` | ADB helper functions |
| `wifi_capture.sh` | Wi-Fi capture functions |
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

# 3. Clone upstream
python3 scripts/clone_upstream.py

# 4. Analyze differences
python3 scripts/analyze_diff.py

# 5. Review generated report
cat logs/diff_report.md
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