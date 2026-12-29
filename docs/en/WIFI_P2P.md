# Wi-Fi P2P Technical Documentation

## Problem Statement

Wi-Fi Direct (P2P) interface (p2p0, p2p-dev-wlan0) not coming up on Samsung Galaxy Tab E SM-T113NU with Spreadtrum SC8830.

## Diagnostic Findings

### SELinux AVC Denial

```
avc: denied { sendto } for comm="wpa_supplicant" ...
```

**Root Cause:** SELinux socket permission issue for wpa_supplicant.

### Log Analysis

**Filtered Android Logs (`logs/wifi_p2p_debug.log`):**
- wpa_supplicant startup sequence
- P2P interface creation attempts
- Permission denials
- Interface state changes

**Kernel Logs (`logs/dmesg_wifi_p2p.log`):**
- Driver initialization
- Interface registration
- Hardware state

### Key Errors to Look For

1. `wpa_supplicant` failures
2. `p2p0` interface not created
3. `p2p-dev-wlan0` creation failure
4. SELinux `avc: denied` messages
5. Driver-specific errors

## Solution Components

### 1. Configuration Files

**File:** `patches/wifi_p2p/wifi_configs/wpa_supplicant_overlay.conf`
- Common Wi-Fi settings
- P2P-specific parameters
- Driver workarounds

**File:** `patches/wifi_p2p/wifi_configs/p2p_supplicant_overlay.conf`
- P2P-only configurations
- Group formation settings
- Peer discovery parameters

### 2. SELinux Policy

**File:** `patches/wifi_p2p/sepolicy/wifi_p2p.te`
- Grants wpa_supplicant network permissions
- Allows P2P socket operations
- Sets proper SELinux contexts

### 3. Init Script Patch

**File:** `patches/wifi_p2p/init/init.sc8830.rc.patch`
- Service startup order
- Permission setting
- Hardware initialization

## Diagnostic Process

### Step 1: Run Diagnostic Script

```bash
./scripts/debug_wifi_p2p.sh
```

### Step 2: Open Wi-Fi Direct Settings

During the script execution:
1. Open Settings > Wi-Fi > Advanced > Wi-Fi Direct
2. Attempt to enable Wi-Fi Direct
3. Press ENTER when done

### Step 3: Analyze Results

Review the generated logs in `logs/` directory.

## Testing

```bash
# Test connection
./scripts/test_connection.sh

# Test P2P interface
./scripts/wifi_p2p/install_patches.sh --test
```

## Next Steps

1. Review `logs/wifi_p2p_debug.log` for errors
2. Check SELinux denials
3. Verify P2P service status
4. Apply patches with `--install` flag