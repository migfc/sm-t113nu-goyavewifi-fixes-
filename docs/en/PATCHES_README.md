# Wi-Fi P2P Patches

This directory contains patches to fix Wi-Fi Direct (P2P) on Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU).

## Structure

```
patches/wifi_p2p/
├── wifi_configs/
│   ├── wpa_supplicant_overlay.conf
│   ├── p2p_supplicant_overlay.conf
│   └── README_configs.md              # Configuration documentation
├── sepolicy/
│   └── wifi_p2p.te                    # SELinux policies
└── init/
    └── init.sc8830.rc.patch           # Init script patches
```

## Applying Patches

### Wi-Fi Configuration

```bash
# Push configuration files to device
adb push patches/wifi_p2p/wifi_configs/wpa_supplicant_overlay.conf /system/etc/wifi/
adb push patches/wifi_p2p/wifi_configs/p2p_supplicant_overlay.conf /system/etc/wifi/
adb shell chown 0:0 /system/etc/wifi/*.conf
adb shell chmod 644 /system/etc/wifi/*.conf
```

### SELinux Policy

```bash
# For production: compile and apply policy
# See Step 5 below
adb shell setenforce 0  # Temporary test mode
```

## Status

- [x] wpa_supplicant_overlay.conf - Configuration based on analysis
- [x] p2p_supplicant_overlay.conf - P2P-specific settings
- [x] wifi_p2p.te - SELinux policies
- [x] init.sc8830.rc.patch - Init script patches

---

## How to Apply Patches

### Step 1: Prepare Device

```bash
# Connect via ADB (USB or Wi-Fi)
adb connect <IP>:5555

# Verify connection
adb devices

# Enable root (if needed)
adb root
sleep 2

# Remount /system as RW
adb remount
# Alternative:
adb shell setenforce 0
```

### Step 2: Apply Wi-Fi Configs

```bash
# Apply wpa_supplicant_overlay.conf
adb push patches/wifi_p2p/wifi_configs/wpa_supplicant_overlay.conf /system/etc/wifi/
adb shell chown 0:0 /system/etc/wifi/wpa_supplicant_overlay.conf
adb shell chmod 644 /system/etc/wifi/wpa_supplicant_overlay.conf

# Apply p2p_supplicant_overlay.conf
adb push patches/wifi_p2p/wifi_configs/p2p_supplicant_overlay.conf /system/etc/wifi/
adb shell chown 0:0 /system/etc/wifi/p2p_supplicant_overlay.conf
adb shell chmod 644 /system/etc/wifi/p2p_supplicant_overlay.conf
```

### Step 3: Test SELinux Temporarily

```bash
# Disable SELinux temporarily (for testing)
adb shell setenforce 0

# Check if P2P interface appears
adb shell ip link show p2p0
```

### Step 4: Test Service Restart

```bash
# Restart Wi-Fi services
adb shell stop wpa_supplicant
adb shell stop netd
sleep 2
adb shell start netd
adb shell start wpa_supplicant
sleep 3

# Check status
adb shell ip addr show wlan0
adb shell ip link show p2p0
```

### Step 5: Production - Compile SELinux Policy

For a permanent solution, compile and apply SELinux policies:

```bash
# In LineageOS build environment:
# 1. Add wifi_p2p.te to sepolicy directory
# 2. Compile:
source build/envsetup.sh
lunch lineage_goyave_userdebug
make sepolicy

# 3. Apply:
adb push out/target/product/goyave/system/etc/selinux/plat_sepolicy.cil /system/etc/selinux/
adb shell restorecon -R /system/etc/selinux/
adb shell reboot
```