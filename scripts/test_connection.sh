#!/bin/bash
# Test ADB connection and basic device info
# Part of the Wi-Fi P2P diagnostic toolkit

set -e

# shellcheck disable=SC2034
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Colors - dynamic assignment, shellcheck needs to know they're used
RED='\033[0;31m'
GREEN='\033[0;32m'
# shellcheck disable=SC2034
YELLOW='\033[1;33m'
# shellcheck disable=SC2034
BLUE='\033[0;34m'
NC='\033[0m'

# Reset colors for non-terminal
if [[ ! -t 1 ]]; then
    RED=''
    GREEN=''
    YELLOW=''
    BLUE=''
    NC=''
fi

# Mark YELLOW as used (for shellcheck in non-terminal mode)
# shellcheck disable=SC2034
_YELLOW_USED="${YELLOW}"

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

test_adb_connection() {
    log_step "Testing ADB connection..."
    
    if ! command -v adb &> /dev/null; then
        log_error "ADB not found. Please install Android SDK Platform Tools."
        return 1
    fi
    
    adb version || return 1
    
    if adb devices | grep -q "device"; then
        local device_id
        device_id=$(adb devices | grep device | head -1 | awk '{print $1}')
        log_info "Device connected: $device_id"
        return 0
    else
        log_error "No device connected"
        return 1
    fi
}

test_device_info() {
    log_step "Getting device information..."
    
    local model
    local build
    local sdk
    
    model=$(adb shell getprop ro.product.model 2>/dev/null || echo "unknown")
    build=$(adb shell getprop ro.build.version.release 2>/dev/null || echo "unknown")
    sdk=$(adb shell getprop ro.build.version.sdk 2>/dev/null || echo "unknown")
    
    echo ""
    echo "Device: $model"
    echo "Android: $build"
    echo "SDK: $sdk"
    echo ""
    
    if [[ "$model" == *"SM-T113"* ]]; then
        log_info "Target device detected: Samsung Galaxy Tab E 7.0"
        return 0
    else
        log_warn "Unexpected device: $model"
        return 1
    fi
}

test_root_access() {
    log_step "Testing root access..."
    
    if adb shell su -c "id" 2>/dev/null | grep -q "uid=0"; then
        log_info "Root access available"
        return 0
    else
        log_warn "Root not available (adb root may be needed)"
        return 1
    fi
}

test_system_mount() {
    log_step "Testing /system mount..."
    
    if adb shell mount | grep -q "/system.*rw"; then
        log_info "/system mounted read-write"
        return 0
    else
        log_warn "/system not mounted RW (may need adb remount)"
        return 1
    fi
}

test_wifi_interfaces() {
    log_step "Testing Wi-Fi interfaces..."
    
    local interfaces
    interfaces=$(adb shell ip link show 2>/dev/null | grep -E "wlan|p2p" | grep -v LOOPBACK || true)
    
    if [[ -n "$interfaces" ]]; then
        echo ""
        echo "$interfaces"
        echo ""
        return 0
    else
        log_warn "No Wi-Fi/P2P interfaces found"
        return 1
    fi
}

main() {
    echo "========================================"
    echo "  CONNECTION TEST"
    echo "  Samsung Galaxy Tab E (SM-T113NU)"
    echo "========================================"
    echo ""
    
    local errors=0
    
    test_adb_connection || ((errors++))
    test_device_info || ((errors++))
    test_root_access || true
    test_system_mount || true
    test_wifi_interfaces || true
    
    echo ""
    echo "========================================"
    if [[ $errors -eq 0 ]]; then
        log_info "All tests passed!"
    else
        log_error "$errors test(s) failed"
    fi
    echo "========================================"
    
    return $errors
}

main "$@"