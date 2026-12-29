# Recovery Guide (English)

## Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)

This document describes how to recover the fixes you applied to your tablet that were lost due to the accidental repository deletion.

---

## Step 1: Extract Current Tablet State

The tablet currently works with the applied corrections. Let's extract these configurations:

```bash
# Connect tablet via USB or Wi-Fi
adb connect <IP>:5555

# Run the extraction script
./scripts/extract_current_state.sh
```

**What this script does:**
- Saves `adb root` state
- Extracts Wi-Fi configuration files from `/system/etc/wifi/`
- Extracts `build.prop` and `default.prop`
- Extracts init scripts
- Extracts device `getprop` output
- Saves everything in `logs/tablet_dump/`

---

## Step 2: Compare with Upstream Device Tree

Now let's compare with the original LineageOS 14.1 version:

```bash
python3 scripts/clone_upstream.py
python3 scripts/analyze_diff.py
```

**What this script does:**
- Clones LineageOS 14.1 device tree (`cm-14.1`)
- Locates Wi-Fi related files
- Generates diffs between tablet and upstream
- Saves patches in `patches/recovered_fixes/`

---

## Step 3: Review Generated Patches

Check the generated patches:

```bash
ls -la patches/recovered_fixes/
```

Relevant files:
- `wpa_supplicant.conf.patch` - Changes to wpa_supplicant
- `wpa_supplicant_overlay.conf` - Configuration overlay
- `p2p_supplicant_overlay.conf` - P2P configurations
- `build.prop` - System properties

---

## Step 4: Apply Corrections

To test the fixes on a clean installation:

```bash
./scripts/apply_fix.sh --apply
```

**What this script does:**
- Creates automatic backup of current configurations
- Applies patches one by one
- Restarts Wi-Fi services
- Verifies P2P interface is working

---

## Script Options

### extract_current_state.sh

```bash
./scripts/extract_current_state.sh
```

### apply_fix.sh

```bash
./scripts/apply_fix.sh --apply     # Apply fixes (with backup)
./scripts/apply_fix.sh --verify    # Verify if correction applied
./scripts/apply_fix.sh --help      # Show help
```

---

## Generated Structure

```
logs/
├── tablet_dump/              # Extracted tablet state
│   ├── system/
│   │   ├── etc/wifi/
│   │   └── build.prop
│   ├── data/misc/wifi/
│   ├── getprop.txt
│   └── dmesg_wifi_p2p.log
├── upstream_tree/            # Upstream device tree
│   ├── android_device_samsung_goyavewifi/
│   └── android_vendor_samsung_goyavewifi/
└── diff_report.md           # Analysis report

patches/
└── wifi_p2p/
    ├── wifi_configs/
    │   ├── wpa_supplicant_overlay.conf
    │   └── p2p_supplicant_overlay.conf
    ├── sepolicy/
    │   └── wifi_p2p.te
    └── init/
        └── init.sc8830.rc.patch
```

---

## Tip: Save the Correction

After confirming patches work, save them:

```bash
# Review and copy to permanent patch folder
ls -la patches/recovered_fixes/
```

---

## Troubleshooting

### Tablet not connecting via ADB

1. Check USB cable
2. Enable "USB Debugging" in developer options
3. Try: `adb kill-server && adb start-server`

### Root not working

1. Verify ROM allows root
2. Try `adb root` before each command
3. In recovery mode, use `adb remount`

### P2P0 interface not coming up

1. Check logs: `adb logcat -d | grep -i p2p`
2. Restart wpa_supplicant: `./scripts/apply_fix.sh --apply`
3. Check SELinux: `adb shell getenforce` (should be permissive or enforcing with correct rules)

---

## Further Documentation

- `docs/en/WIFI_P2P.md` - Full technical documentation
- `patches/wifi_p2p/README.md` - Patch guide