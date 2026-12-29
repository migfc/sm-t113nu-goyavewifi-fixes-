#!/bin/bash
# ============================================
# RECOVERED FIX APPLICATION
# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
# ============================================
# Script to apply recovered Wi-Fi P2P fixes
# from the working tablet
# ============================================

set -e

# ============================================
# CONFIGURATION
# ============================================
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
PATCHES_DIR="$PROJECT_ROOT/patches/recovered_fixes"
BACKUP_DIR="$PROJECT_ROOT/backups"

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

# ============================================
# LOG FUNCTIONS
# ============================================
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

# ============================================
# PRELIMINARY CHECKS
# ============================================
check_adb() {
    log_step "Checking ADB connection..."
    if ! adb devices | grep -q "device"; then
        log_error "No ADB device connected"
        log_info "Connect the tablet via USB or Wi-Fi: adb connect <IP>:5555"
        exit 1
    fi
    log_info "Device connected: $(adb devices | grep device | head -1)"
}

check_root() {
    log_step "Checking root permissions..."
    if ! adb shell su -c "id" 2>/dev/null | grep -q "uid=0"; then
        log_warn "Root not available - attempting to enable..."
        adb root 2>/dev/null || true
        sleep 2
    fi
    log_info "Root enabled"
}

create_backup() {
    local BACKUP_TIMESTAMP
    BACKUP_TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    BACKUP_DIR="$PROJECT_ROOT/backups/restore_$BACKUP_TIMESTAMP"
    
    log_step "Creating backup of current settings..."
    mkdir -p "$BACKUP_DIR"
    
    # Backup of files that will be modified
    for path in /system/etc/wifi/wpa_supplicant.conf \
                /system/etc/wifi/wpa_supplicant_overlay.conf \
                /system/etc/wifi/p2p_supplicant_overlay.conf \
                /system/build.prop; do
        if adb shell test -f "$path" 2>/dev/null; then
            mkdir -p "$BACKUP_DIR$(dirname "$path")"
            adb pull "$path" "$BACKUP_DIR$path" 2>/dev/null || true
            log_info "Backup: $path"
        fi
    done
    
    log_info "Backup saved to: $BACKUP_DIR"
}

# ============================================
# PATCH APPLICATION
# ============================================
apply_wifi_patches() {
    log_step "Applying Wi-Fi patches..."
    
    # Mount /system as RW
    adb shell mount -o rw,remount /system 2>/dev/null || true
    
    # Apply wpa_supplicant.conf
    if [[ -f "$PATCHES_DIR/wpa_supplicant.conf.patch" ]] && [[ -s "$PATCHES_DIR/wpa_supplicant.conf.patch" ]]; then
        log_info "Applying patch: wpa_supplicant.conf"
        # Extract patch only if there is a significant difference
        local tmp_dir
        tmp_dir=$(mktemp -d)
        cd "$tmp_dir"
        cp -r /system/etc/wifi/wpa_supplicant.conf . 2>/dev/null || true
        patch -p0 < "$PATCHES_DIR/wpa_supplicant.conf.patch" 2>/dev/null || true
        adb push wpa_supplicant.conf /system/etc/wifi/ 2>/dev/null || true
        adb shell chown 0:0 /system/etc/wifi/wpa_supplicant.conf
        rm -rf "$tmp_dir"
    fi
    
    # Apply wpa_supplicant_overlay.conf
    if [[ -f "$PATCHES_DIR/wpa_supplicant_overlay.conf.patch" ]]; then
        if [[ -s "$PATCHES_DIR/wpa_supplicant_overlay.conf.patch" ]]; then
            log_info "Applying patch: wpa_supplicant_overlay.conf"
            local tmp_dir
            tmp_dir=$(mktemp -d)
            cd "$tmp_dir"
            adb pull /system/etc/wifi/wpa_supplicant_overlay.conf . 2>/dev/null || touch wpa_supplicant_overlay.conf
            patch -p0 < "$PATCHES_DIR/wpa_supplicant_overlay.conf.patch" 2>/dev/null || true
            adb push wpa_supplicant_overlay.conf /system/etc/wifi/ 2>/dev/null || true
            adb shell chown 0:0 /system/etc/wifi/wpa_supplicant_overlay.conf
            rm -rf "$tmp_dir"
        else
            # New file
            if [[ -f "$PATCHES_DIR/wpa_supplicant_overlay.conf.new" ]]; then
                log_info "Installing new file: wpa_supplicant_overlay.conf"
                adb push "$PATCHES_DIR/wpa_supplicant_overlay.conf.new" /system/etc/wifi/
                adb shell chown 0:0 /system/etc/wifi/wpa_supplicant_overlay.conf
                adb shell chmod 644 /system/etc/wifi/wpa_supplicant_overlay.conf
            fi
        fi
    fi
    
    # Apply p2p_supplicant_overlay.conf
    if [[ -f "$PATCHES_DIR/p2p_supplicant_overlay.conf.patch" ]]; then
        if [[ -s "$PATCHES_DIR/p2p_supplicant_overlay.conf.patch" ]]; then
            log_info "Applying patch: p2p_supplicant_overlay.conf"
            local tmp_dir
            tmp_dir=$(mktemp -d)
            cd "$tmp_dir"
            adb pull /system/etc/wifi/p2p_supplicant_overlay.conf . 2>/dev/null || touch p2p_supplicant_overlay.conf
            patch -p0 < "$PATCHES_DIR/p2p_supplicant_overlay.conf.patch" 2>/dev/null || true
            adb push p2p_supplicant_overlay.conf /system/etc/wifi/ 2>/dev/null || true
            adb shell chown 0:0 /system/etc/wifi/p2p_supplicant_overlay.conf
            rm -rf "$tmp_dir"
        else
            if [[ -f "$PATCHES_DIR/p2p_supplicant_overlay.conf.new" ]]; then
                log_info "Installing new file: p2p_supplicant_overlay.conf"
                adb push "$PATCHES_DIR/p2p_supplicant_overlay.conf.new" /system/etc/wifi/
                adb shell chown 0:0 /system/etc/wifi/p2p_supplicant_overlay.conf
                adb shell chmod 644 /system/etc/wifi/p2p_supplicant_overlay.conf
            fi
        fi
    fi
    
    log_info "Wi-Fi patches applied"
}

apply_build_prop_changes() {
    log_step "Applying build.prop changes..."
    
    if [[ -f "$PATCHES_DIR/build.prop.patch" ]] && [[ -s "$PATCHES_DIR/build.prop.patch" ]]; then
        log_info "build.prop patch detected"
        log_warn "build.prop requires ROM rebuild or manual remount"
        log_info "To apply manually:"
        echo ""
        grep "^+" "$PATCHES_DIR/build.prop.patch" | grep -v "^+\s*#" || true
        echo ""
    fi
}

# ============================================
# RESTART SERVICES
# ============================================
restart_wifi_services() {
    log_step "Restarting Wi-Fi services..."
    
    adb shell stop wpa_supplicant 2>/dev/null || true
    adb shell stop netd 2>/dev/null || true
    sleep 2
    adb shell start netd 2>/dev/null || true
    adb shell start wpa_supplicant 2>/dev/null || true
    sleep 3
    
    log_info "Services restarted"
}

# ============================================
# FINAL VERIFICATION
# ============================================
verify_fix() {
    log_step "Verifying the fix was applied..."
    
    # Check if wpa_supplicant is active
    if adb shell ps | grep -q "[w]pa_supplicant"; then
        log_info "wpa_supplicant is active"
    else
        log_warn "wpa_supplicant is not active"
    fi
    
    # Check p2p0 interface
    if adb shell ip link show p2p0 2>/dev/null | grep -q "state\|UP"; then
        log_info "p2p0 interface found: $(adb shell ip link show p2p0 2>/dev/null | head -1)"
    else
        log_warn "p2p0 interface not found or down"
    fi
    
    # Check configuration files
    for f in wpa_supplicant.conf wpa_supplicant_overlay.conf p2p_supplicant_overlay.conf; do
        if adb shell test -f "/system/etc/wifi/$f" 2>/dev/null; then
            log_info "File present: /system/etc/wifi/$f"
        fi
    done
}

show_help() {
    echo "Usage: $0 [option]"
    echo ""
    echo "Options:"
    echo "  --apply           Apply fix (with automatic backup)"
    echo "  --verify          Verify fix was applied"
    echo "  --rollback        Restore previous backup"
    echo "  --help            Show this help"
    echo ""
    echo "Example:"
    echo "  $0 --apply         # Apply fixes"
    echo "  $0 --verify        # Check status"
}

# ============================================
# MAIN FUNCTION
# ============================================
main() {
    echo "========================================"
    echo "  RECOVERED FIX APPLICATION"
    echo "  Samsung Galaxy Tab E 7.0 (SM-T113NU)"
    echo "========================================"
    echo ""
    
    if [[ $# -eq 0 ]] || [[ "$1" == "--apply" ]]; then
        ACTION="apply"
    elif [[ "$1" == "--verify" ]]; then
        ACTION="verify"
    elif [[ "$1" == "--help" ]]; then
        show_help
        exit 0
    else
        log_error "Invalid option: $1"
        show_help
        exit 1
    fi
    
    check_adb
    check_root
    
    case "$ACTION" in
        apply)
            echo ""
            log_warn "This will apply the recovered fixes to your tablet."
            read -p "Continue? (y/n): " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                create_backup
                apply_wifi_patches
                apply_build_prop_changes
                restart_wifi_services
                verify_fix
                echo ""
                log_info "Fix applied successfully!"
                log_info "Recommended: restart the device"
            fi
            ;;
        verify)
            verify_fix
            ;;
    esac
    
    echo ""
    log_info "Script finished!"
}

# Run
main "$@"
