# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU / goyavewifi) - Fixes & Reverse Engineering

Project focused on diagnostics, reverse engineering of proprietary blobs (Spreadtrum SC8830 / Android 4.4.4 `KTU84P.T113NUUBU0AQB1`) and AI-assisted patch development for custom ROMs (LineageOS 14.1 / 15.1).

## Current Hardware Status

- [x] Boot / TWRP 3.0.2-0 / LineageOS 14.1
- [x] Wi-Fi / Bluetooth / Audio / GPS
- [x] Wi-Fi Direct (P2P) - *Settings and patches prepared*
- [ ] Modern SSL Certificates (`ISRG Root X1`) and ZRAM tuning
- [ ] Cameras (`libcamoem.so` / `camera.sc8830.so`) - *Requires KitKat -> Nougat/Oreo shims*
- [ ] Video acceleration / Screen recording (OMX / Mali-400)

## Wi-Fi Direct (P2P) Status

### Diagnostic Script

The `scripts/debug_wifi_p2p.sh` script collects essential information to identify Wi-Fi Direct issues:

```bash
# Standard execution (15-second capture)
./scripts/debug_wifi_p2p.sh

# Custom duration (e.g., 30 seconds)
./scripts/debug_wifi_p2p.sh 30
```

**Features:**
- ✅ Automatic ADB connection detection (USB or Wi-Fi)
- ✅ Automatic `adb root` activation
- ✅ Filtered Android and kernel log capture
- ✅ Automatic configuration file extraction
- ✅ Automatic AVC denied (SELinux) analysis
- ✅ Full execution with no manual interaction

**During execution:**
- The script pauses for you to open Settings > Wi-Fi > Advanced > Wi-Fi Direct on the tablet
- After pressing ENTER, it automatically captures the logs

### Generated Output

After running the script:
- `logs/wifi_p2p_debug.log` - Filtered Android logs
- `logs/dmesg_wifi_p2p.log` - Kernel logs
- `logs/wifi_configs/` - Wi-Fi configuration files

### Automated Execution

1. Connect the tablet via USB or Wi-Fi:
   ```bash
   # USB
   adb connect <IP>:5555  # or connect via USB cable
   
   # Verify connection
   adb devices
   ```

2. Run the script:
   ```bash
   ./scripts/debug_wifi_p2p.sh
   ```

3. The script:
   - Automatically detects ADB connection
   - Activates root and remounts `/system`
   - Captures initial state
   - Pauses for you to enable Wi-Fi Direct (optional)
   - Captures logs for 15 seconds
   - Generates automatic analysis

### Patch Installation Script

The `scripts/wifi_p2p/install_patches.sh` script installs fixes with automatic backup:

```bash
# Install with automatic backup
./scripts/wifi_p2p/install_patches.sh --all

# Only create backup
./scripts/wifi_p2p/install_patches.sh --backup

# Only install (no backup)
./scripts/wifi_p2p/install_patches.sh --install

# Only test P2P interface
./scripts/wifi_p2p/install_patches.sh --test

# Show help
./scripts/wifi_p2p/install_patches.sh --help
```

**Recommendation:** Always run `--backup` first to preserve current settings.

### Recovery Scripts

If your tablet is already working and you want to extract the applied corrections:

1. **`scripts/extract_current_state.sh`** - Extracts current tablet state
   ```bash
   ./scripts/extract_current_state.sh
   ```

2. **`scripts/compare_with_upstream.sh`** - Compares with upstream device tree
   ```bash
   ./scripts/compare_with_upstream.sh
   ```

3. **`scripts/apply_fix.sh`** - Applies recovered corrections
   ```bash
   ./scripts/apply_fix.sh --apply
   ```

### Next Steps

1. **Check ADB connection:**
   ```bash
   adb devices
   ```

2. **Connect the tablet via USB or Wi-Fi:**
   ```bash
   adb connect <IP>:5555  # Wi-Fi
   # Or connect via USB cable
   ```

3. **Run the diagnostic script:**
   ```bash
   ./scripts/debug_wifi_p2p.sh
   ```

4. **Analyze results in `docs/WIFI_P2P.md`**
   - Identify AVC denied
   - Check wpa_supplicant errors
   - Analyze P2P interface status

5. **Apply fixes in `patches/wifi_p2p/`**
   - Configuration patches
   - SELinux policies
   - Init scripts

## Available Patch Files

| File | Description | Status |
|------|-------------|--------|
| `patches/wifi_p2p/wifi_configs/wpa_supplicant_overlay.conf` | Common Wi-Fi settings | ✅ Ready |
| `patches/wifi_p2p/wifi_configs/p2p_supplicant_overlay.conf` | P2P-specific settings | ✅ Ready |
| `patches/wifi_p2p/sepolicy/wifi_p2p.te` | SELinux policies | ✅ Ready |
| `patches/wifi_p2p/init/init.sc8830.rc.patch` | Init script patch | ✅ Ready |

> **Note:** Replace configurations based on your device logs after running the diagnostic script.

---

## Remaining Hardware Status
- [ ] Modern SSL Certificates (`ISRG Root X1`) and ZRAM tuning
- [ ] Cameras (`libcamoem.so` / `camera.sc8830.so`) - *Requires KitKat -> Nougat/Oreo shims*
- [ ] Video acceleration / Screen recording (OMX / Mali-400)

## Repository Structure

```
├── README.md                          # This file
├── README_EN.md                     # English documentation
├── README_PT.md                     # Portuguese documentation
├── LICENSE                            # MIT License
├── scripts/
│   ├── debug_wifi_p2p.sh              # Entry point (wrapper)
│   ├── install_patches.sh             # Patch installer with backup
│   ├── test_connection.sh             # Connection test script
│   ├── test_patches.sh                # Test suite script
│   ├── extract_current_state.sh       # Bash: Tablet state extraction
│   ├── clone_upstream.py              # Python: Upstream cloning
│   ├── analyze_diff.py                # Python: Diff analysis
│   ├── apply_fix.sh                   # Bash: Fix application
│   └── wifi_p2p/                      # Organized modules (Clean Code)
│       ├── config.sh                  # Configuration variables
│       ├── logger.sh                  # Logging functions
│       ├── adb_helper.sh              # ADB helper functions
│       ├── wifi_capture.sh            # Wi-Fi capture functions
│       ├── p2p_diagnostic.sh          # P2P diagnostic functions
│       └── main.sh                    # Main orchestrator
├── docs/
│   ├── WIFI_P2P.md                    # Technical P2P documentation
│   ├── RECOVERED_FIX.md               # Recovered fix guide (PT-BR)
│   ├── SCRIPTS_GUIDE.md               # Scripts documentation
├── patches/
│   ├── wifi_p2p/
│   │   ├── wifi_configs/
│   │   │   ├── wpa_supplicant_overlay.conf
│   │   │   ├── p2p_supplicant_overlay.conf
│   │   │   └── README_configs.md
│   │   ├── sepolicy/
│   │   │   └── wifi_p2p.te
│   │   ├── init/
│   │   │   └── init.sc8830.rc.patch
│   │   └── README.md
│   └── recovered_fixes/              # Recovered fixes (generated)
│       └── .gitkeep
├── logs/
│   ├── .gitkeep
│   ├── tablet_dump/                   # Tablet dump (generated)
│   ├── upstream_tree/                   # Upstream device tree (generated)
│   ├── wifi_configs/                   # Device configs extracted
│   ├── wifi_p2p_debug.log             # Generated logs
│   └── dmesg_wifi_p2p.log             # Kernel logs
├── backups/                            # Automatic backups (runtime)
│   └── .gitkeep
└── .gitkeep                           # Keeps empty directories
```

## Development

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## Recovery Workflow (Extract & Compare)

If your device is already working and you need to recover the applied fixes:

### Architecture

Following Clean Code principles, responsibilities are separated:

**Bash Scripts (for ADB operations):**
- `scripts/extract_current_state.sh` - Extracts tablet configuration via ADB
- `scripts/apply_fix.sh` - Applies recovered fixes via ADB

**Python Scripts (for analysis):**
- `scripts/clone_upstream.py` - Clones LineageOS 14.1 device tree
- `scripts/analyze_diff.py` - Compares and analyzes differences

### Workflow

```bash
# 1. Connect tablet and extract current state
./scripts/extract_current_state.sh

# 2. Clone upstream device tree (optional - requires git)
./scripts/clone_upstream.py

# 3. Analyze differences (requires gitpython for best results)
python3 scripts/analyze_diff.py

# 4. Review generated report
cat logs/diff_report.md

# 5. Apply recovered fixes (on a clean install)
./scripts/apply_fix.sh
```

---

*Made with ♥ for the Android modding community*

---

## Idiomas / Languages

- 🇺🇸 [English README](README.md)
- 🇧🇷 [README em Português](README_PT.md)