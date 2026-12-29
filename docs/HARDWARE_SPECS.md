# Hardware Specifications

## Device Overview

**Model:** Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)  
**Codename:** goyavewifi  
**SoC:** Spreadtrum SC8830 (Quad-core ARM Cortex-A7)  
**Android Version:** 7.1.2 (KitKat)  
**Kernel:** 3.10.17 (customized for device)  

## Partition Layout

```text
/mmcblk0 (14.8 GiB)
├── /system (1.5 GiB) - Read-only system partition
├── /data (6.5 GiB) - User data and application storage
├── /cache (512 MiB) - System cache
├── /persist (64 MiB) - Persistent storage for modem config
├── /recovery (128 MiB) - Recovery partition
├── /boot (16 MiB) - Boot image
└── /misc (16 MiB) - Miscellaneous partition
```

## Wi-Fi Direct (P2P) Configuration

- **Interface:** `p2p0` (virtual interface)
- **SELinux Context:** `u:object_r:system_file:s0`
- **Critical Files:**
  - `/system/etc/wifi/wpa_supplicant.conf`
  - `/system/etc/wifi/wpa_supplicant_overlay.conf`
  - `/system/etc/wifi/p2p_supplicant_overlay.conf`

## Hardware Limitations

- No hardware video decoding acceleration
- Camera subsystem requires proprietary shims for modern codecs
- Bluetooth 4.0 with limited range
- Wi-Fi 802.11n (2.4 GHz only)