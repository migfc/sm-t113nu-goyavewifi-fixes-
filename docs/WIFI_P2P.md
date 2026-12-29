# Wi-Fi Direct (P2P) Fix

## Problem

Wi-Fi Direct (P2P) on the SM-T113NU running LineageOS 14.1/15.1 fails to create P2P connections due to:

1. **SELinux denials** on `/system/etc/wifi/p2p_supplicant_overlay.conf`
2. **Missing p2p0 interface** creation
3. **Incorrect supplicant config** for Spreadtrum SC8830

## Solution

### 1. Extract Current State

```bash
./bin/goyave-cli debug wifi-p2p
```

### 2. Apply Fix with Automatic Backup

```bash
# Create backup first (automatic during install)
./bin/goyave-cli backup --tag "pre-p2p-fix"

# Install fix (backup + patch + health check + rollback on failure)
./bin/goyave-cli install wifi-p2p
```

### 3. Verify

```bash
./bin/goyave-cli status
```

## SELinux Context

Files must have correct context:

```bash
chcon u:object_r:system_file:s0 /system/etc/wifi/p2p_supplicant_overlay.conf
```

## Rollback

If anything goes wrong:

```bash
./bin/goyave-cli restore --latest
```

The install process automatically creates a pre-install backup. If health check fails, rollback happens automatically.