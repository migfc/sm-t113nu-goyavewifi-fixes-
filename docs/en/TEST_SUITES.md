# Test Suite Guide

## Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)

A comprehensive automated test suite for validating scripts, patches, and hardware functionality.

---

## Running Tests

### Run All Tests
```bash
python3 tests/run_all_tests.py
```

### Run by Category
```bash
# Unit and Static Tests (no device needed)
python3 tests/run_all_tests.py --unit

# Integration Tests (requires device connection)
python3 tests/run_all_tests.py --integration

# Hardware Functional Tests
python3 tests/run_all_tests.py --hardware

# Stress and Regression Tests
python3 tests/run_all_tests.py --stress

# Quick Test (exclude stress)
python3 tests/run_all_tests.py --quick
```

---

## Test Categories

### 1. Static & Unit Tests (`tests/test_static_and_unit.py`)

Runs completely offline, no device required.

**Tests:**
- Bash script syntax (`bash -n`)
- Shellcheck (if installed)
- Python syntax check
- CRLF line ending detection
- Duplicate key detection in config files
- .gitignore coverage verification
- wpa_supplicant compatibility check
- Backup tool structure validation
- Manifest generation test

### 2. Integration Tests (`tests/test_integration.py`)

Tests ADB connection and recovery workflow.

**Tests:**
- ADB device connection
- Root access verification
- Partition mount status (/system, /data)
- Complete backup/restore cycle
- Wi-Fi service status

### 3. Hardware Functional Tests (`tests/test_hardware_functional.py`)

Tests actual hardware functionality via ADB.

**Tests:**
- wlan0 interface IP address
- P2P interface status (p2p0, p2p-dev-wlan0)
- wpa_supplicant error detection
- SELinux AVC denial check
- SSL certificate presence
- ZRAM configuration
- Power management (wakelocks)
- Sensor service status
- Audio subsystem
- Storage accessibility

### 4. Stress & Regression Tests (`tests/test_stress_and_regression.py`)

Tests system stability under stress.

**Tests:**
- Wi-Fi enable/disable cycles (5x)
- Memory pressure handling
- Kernel error detection (dmesg)
- SELinux AVC regression
- P2P interface stability

---

## Installing Git Hooks

```bash
./scripts/install_git_hooks.sh
```

This installs:
- **Pre-commit hook:** Runs syntax checks before each commit
- **Post-commit hook:** Runs unit tests after each commit

---

## Test Report

After running tests, check:
- `logs/test_report.md` - Markdown report
- `logs/test_results.json` - JSON results

---

## Quick Start

```bash
# 1. Install git hooks (optional)
./scripts/install_git_hooks.sh

# 2. Run static tests (always pass)
python3 tests/run_all_tests.py --unit

# 3. Run hardware tests (requires device)
python3 tests/run_all_tests.py --hardware

# 4. Review report
cat logs/test_report.md
```