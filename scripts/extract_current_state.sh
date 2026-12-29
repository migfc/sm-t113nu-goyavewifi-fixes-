#!/bin/bash
# Extract current tablet state via ADB
# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
# Part of the Clean Code modular architecture

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
TABLET_DUMP="$PROJECT_ROOT/logs/tablet_dump"

# Colors
if [[ -t 1 ]]; then
    RED='\033[0;31m'
    GREEN='\033[0;32m'
    YELLOW='\033[1;33m'
    BLUE='\033[0;34m'
    NC='\033[0m'
else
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

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

check_adb() {
    log_step "Checking ADB connection..."
    if ! command -v adb &> /dev/null; then
        log_error "ADB not found. Please install Android SDK Platform Tools."
        exit 1
    fi
    
    if ! adb devices | grep -q "device"; then
        log_error "No device connected"
        log_info "Connect via USB or Wi-Fi: adb connect <IP>:5555"
        exit 1
    fi
    
    log_info "Device connected: $(adb devices | grep device | head -1 | awk '{print $1}')"
}

enable_root() {
    log_step "Enabling root access..."
    
    if adb shell su -c "id" 2>/dev/null | grep -q "uid=0"; then
        log_info "Root already available"
    else
        log_warn "Root not available, running adb root..."
        adb root 2>/dev/null || true
        sleep 2
    fi
}

create_directories() {
    log_step "Creating output directories..."
    
    mkdir -p "$TABLET_DUMP"
    mkdir -p "$TABLET_DUMP/system/etc/wifi"
    mkdir -p "$TABLET_DUMP/system/etc/permissions"
    mkdir -p "$TABLET_DUMP/system/etc/security/cacerts"
    mkdir -p "$TABLET_DUMP/data/misc/wifi"
    mkdir -p "$TABLET_DUMP/init"
    
    log_info "Output directory: $TABLET_DUMP"
}

extract_wifi_configs() {
    log_step "Extracting Wi-Fi configurations..."
    
    # /system/etc/wifi/
    if adb shell test -d /system/etc/wifi 2>/dev/null; then
        for f in wpa_supplicant.conf wpa_supplicant_overlay.conf p2p_supplicant_overlay.conf; do
            if adb shell test -f "/system/etc/wifi/$f" 2>/dev/null; then
                adb pull "/system/etc/wifi/$f" "$TABLET_DUMP/system/etc/wifi/" 2>/dev/null || true
                log_info "Extracted: /system/etc/wifi/$f"
            fi
        done
        
        adb shell "ls -la /system/etc/wifi/" > "$TABLET_DUMP/system/etc/wifi/wifi_dir_listing.txt" 2>/dev/null || true
    fi
    
    # /data/misc/wifi/
    if adb shell test -d /data/misc/wifi 2>/dev/null; then
        for f in wpa_supplicant.conf p2p_supplicant.conf wpa_supplicant.conf.tmp p2p_supplicant.conf.tmp; do
            if adb shell test -f "/data/misc/wifi/$f" 2>/dev/null; then
                adb pull "/data/misc/wifi/$f" "$TABLET_DUMP/data/misc/wifi/" 2>/dev/null || true
                log_info "Extracted: /data/misc/wifi/$f"
            fi
        done
    fi
}

extract_system_props() {
    log_step "Extracting system properties..."
    
    # build.prop
    if adb shell test -f /system/build.prop 2>/dev/null; then
        adb pull /system/build.prop "$TABLET_DUMP/system/" 2>/dev/null || true
        log_info "Extracted: /system/build.prop"
    fi
    
    # getprop dump
    adb shell getprop > "$TABLET_DUMP/getprop.txt" 2>/dev/null || true
    log_info "Extracted: getprop"
    
    # default.prop
    if adb shell test -f /default.prop 2>/dev/null; then
        adb pull /default.prop "$TABLET_DUMP/" 2>/dev/null || true
        log_info "Extracted: /default.prop"
    fi
}

extract_init_scripts() {
    log_step "Extracting init scripts..."
    
    # init.*.rc files from root
    for rc_file in init.rc init.goldfish.rc init.trustzone.rc; do
        if adb shell test -f "/$rc_file" 2>/dev/null; then
            adb pull "/$rc_file" "$TABLET_DUMP/init/" 2>/dev/null || true
            log_info "Extracted: /$rc_file"
        fi
    done
    
    # init.sc8830.rc specific
    if adb shell test -f "/init.sc8830.rc" 2>/dev/null; then
        adb pull "/init.sc8830.rc" "$TABLET_DUMP/init/" 2>/dev/null || true
        log_info "Extracted: /init.sc8830.rc"
    fi
    
    if adb shell test -f "/system/etc/init/hw/init.sc8830.rc" 2>/dev/null; then
        mkdir -p "$TABLET_DUMP/init/hw"
        adb pull "/system/etc/init/hw/init.sc8830.rc" "$TABLET_DUMP/init/hw/" 2>/dev/null || true
        log_info "Extracted: /system/etc/init/hw/init.sc8830.rc"
    fi
    
    adb shell "ls -la /system/etc/init/ 2>/dev/null || ls -la /init* 2>/dev/null" > "$TABLET_DUMP/init/init_files_listing.txt" 2>/dev/null || true
}

extract_permissions() {
    log_step "Extracting permissions..."
    
    if adb shell test -d /system/etc/permissions 2>/dev/null; then
        adb shell "su -c 'cp -r /system/etc/permissions/* /data/local/tmp/permissions_tmp 2>/dev/null'" 2>/dev/null || true
        adb pull /data/local/tmp/permissions_tmp "$TABLET_DUMP/system/etc/permissions/" 2>/dev/null || true
        adb shell "rm -rf /data/local/tmp/permissions_tmp" 2>/dev/null || true
        log_info "Extracted: /system/etc/permissions/"
    fi
}

extract_sepolicy() {
    log_step "Extracting SELinux policy..."
    
    # Try to extract sepolicy
    if adb shell test -f /sepolicy 2>/dev/null; then
        adb pull /sepolicy "$TABLET_DUMP/" 2>/dev/null || true
        log_info "Extracted: /sepolicy"
    else
        log_warn "/sepolicy not found (may be in ramdisk)"
    fi
    
    # SELinux status
    adb shell getenforce > "$TABLET_DUMP/selinux_enforce.txt" 2>/dev/null || echo "unknown" > "$TABLET_DUMP/selinux_enforce.txt"
    log_info "SELinux status: $(cat "$TABLET_DUMP/selinux_enforce.txt")"
}

extract_certificates() {
    log_step "Extracting certificates..."
    
    if adb shell test -d /system/etc/security/cacerts 2>/dev/null; then
        adb pull /system/etc/security/cacerts "$TABLET_DUMP/system/etc/security/" 2>/dev/null || true
        log_info "Extracted: /system/etc/security/cacerts/"
    fi
}

extract_zram_info() {
    log_step "Extracting ZRAM configuration..."
    
    if adb shell test -d /sys/block/zram0 2>/dev/null; then
        mkdir -p "$TABLET_DUMP/sys/block/zram0"
        for f in /sys/block/zram0/*; do
            local fname
            fname=$(basename "$f")
            adb shell "cat $f" > "$TABLET_DUMP/sys/block/zram0/$fname" 2>/dev/null || true
        done
        log_info "Extracted: ZRAM configuration"
    else
        log_warn "ZRAM not found at /sys/block/zram0"
    fi
}

extract_wifi_state() {
    log_step "Extracting Wi-Fi/P2P state..."
    
    # Interface states
    adb shell ip addr show wlan0 > "$TABLET_DUMP/wifi_wlan0_state.txt" 2>/dev/null || true
    adb shell ip addr show p2p0 > "$TABLET_DUMP/wifi_p2p0_state.txt" 2>/dev/null || true
    adb shell ip link show p2p0 > "$TABLET_DUMP/p2p0_link_state.txt" 2>/dev/null || true
    
    # wpa_supplicant version
    adb shell wpa_supplicant -v 2>&1 | head -1 > "$TABLET_DUMP/wpa_supplicant_version.txt" 2>/dev/null || true
    
    # Wi-Fi processes
    adb shell ps | grep -E "wpa|wifi|p2p" > "$TABLET_DUMP/wifi_processes.txt" 2>/dev/null || true
    
    # Recent kernel logs
    adb shell dmesg | tail -100 > "$TABLET_DUMP/dmesg_wifi_p2p.log" 2>/dev/null || true
    
    log_info "Wi-Fi state extracted"
}

create_summary() {
    log_step "Creating extraction summary..."
    
    cat > "$TABLET_DUMP/EXTRACTION_SUMMARY.txt" << EOF
========================================
EXTRACTION SUMMARY - SM-T113NU
Date: $(date)
========================================

Extracted from: $(adb devices | grep device | head -1 | awk '{print $1}')

Files extracted:
$(find "$TABLET_DUMP" -type f -name "*.conf" -o -name "*.txt" -o -name "*.rc" -o -name "*.prop" 2>/dev/null | sort | sed 's/^  - /  - /')

Total size: $(du -sh "$TABLET_DUMP" 2>/dev/null | cut -f1)

Next steps:
  1. Run: python3 scripts/analyze_diff.py
  2. Review: logs/diff_report.md
  3. Apply: patches/recovered_fix.patch

EOF
    
    log_info "Summary: $TABLET_DUMP/EXTRACTION_SUMMARY.txt"
}

main() {
    echo "========================================"
    echo "  EXTRACT TABLET STATE"
    echo "  Samsung Galaxy Tab E (SM-T113NU)"
    echo "========================================"
    echo ""
    
    check_adb
    enable_root
    create_directories
    
    echo ""
    log_info "Starting extraction..."
    echo ""
    
    extract_wifi_configs
    extract_system_props
    extract_init_scripts
    extract_permissions
    extract_certificates
    extract_zram_info
    extract_sepolicy
    extract_wifi_state
    
    create_summary
    
    echo ""
    echo "========================================"
    log_info "EXTRACTION COMPLETE!"
    echo "========================================"
    echo ""
    log_info "Output: $TABLET_DUMP"
    echo ""
    log_info "Next steps:"
    echo "  1. Run: ./scripts/analyze_diff.py"
    echo "  2. Review: logs/diff_report.md"
    echo ""
}

main "$@"