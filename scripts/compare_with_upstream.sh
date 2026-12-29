#!/bin/bash
# ============================================
# UPSTREAM TREE COMPARISON
# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
# ============================================
# Script to compare tablet configurations
# with the LineageOS 14.1 device tree
# ============================================

set -e

# ============================================
# CONFIGURATION
# ============================================
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
TABLET_DUMP="$PROJECT_ROOT/logs/tablet_dump"
UPSTREAM_DIR="$PROJECT_ROOT/logs/upstream_tree"
PATCHES_DIR="$PROJECT_ROOT/patches/recovered_fixes"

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
# CLONE UPSTREAM TREE
# ============================================
clone_upstream() {
    log_step "Cloning LineageOS 14.1 device tree..."
    
    mkdir -p "$UPSTREAM_DIR"
    
    # Clone device tree
    if [[ ! -d "$UPSTREAM_DIR/android_device_samsung_goyavewifi/.git" ]]; then
        log_info "Cloning android_device_samsung_goyavewifi..."
        git clone --depth 1 -b cm-14.1 \
            https://github.com/LineageOS/android_device_samsung_goyavewifi.git \
            "$UPSTREAM_DIR/android_device_samsung_goyavewifi" 2>/dev/null || \
        log_warn "Failed to clone device tree (possibly does not exist)"
    fi
    
    # Clone vendor tree
    if [[ ! -d "$UPSTREAM_DIR/android_vendor_samsung_goyavewifi/.git" ]]; then
        log_info "Cloning android_vendor_samsung_goyavewifi..."
        git clone --depth 1 -b cm-14.1 \
            https://github.com/LineageOS/android_vendor_samsung_goyavewifi.git \
            "$UPSTREAM_DIR/android_vendor_samsung_goyavewifi" 2>/dev/null || \
        log_warn "Failed to clone vendor tree (possibly does not exist)"
    fi
    
    # Clone kernel (if available)
    if [[ ! -d "$UPSTREAM_DIR/kernel_sprd/.git" ]]; then
        log_info "Cloning Spreadtrum kernel..."
        git clone --depth 1 -b cm-14.1 \
            https://github.com/LineageOS/kernel_sprd.git \
            "$UPSTREAM_DIR/kernel_sprd" 2>/dev/null || \
        log_warn "Failed to clone kernel (possibly does not exist)"
    fi
    
    log_info "Clone completed"
}

# ============================================
# LOCATE CRITICAL FILES IN UPSTREAM
# ============================================
find_upstream_wifi_files() {
    log_step "Locating Wi-Fi files in upstream tree..."
    
    mkdir -p "$UPSTREAM_DIR/wifi_configs"
    
    # Search for configuration files
    find "$UPSTREAM_DIR" -name "*wpa_supplicant*.conf" -type f 2>/dev/null | while read -r f; do
        cp "$f" "$UPSTREAM_DIR/wifi_configs/" 2>/dev/null || true
        log_info "Copied: $(basename "$f")"
    done
    
    find "$UPSTREAM_DIR" -name "*p2p*.conf" -type f 2>/dev/null | while read -r f; do
        cp "$f" "$UPSTREAM_DIR/wifi_configs/" 2>/dev/null || true
        log_info "Copied: $(basename "$f")"
    done
    
    find "$UPSTREAM_DIR" -name "*.rc" -type f 2>/dev/null | while read -r f; do
        mkdir -p "$UPSTREAM_DIR/init"
        cp "$f" "$UPSTREAM_DIR/init/" 2>/dev/null || true
    done
    
    find "$UPSTREAM_DIR" -name "build.prop" -type f 2>/dev/null | while read -r f; do
        mkdir -p "$UPSTREAM_DIR/system"
        cp "$f" "$UPSTREAM_DIR/system/" 2>/dev/null || true
    done
    
    log_info "Search completed"
}

# ============================================
# GENERATE DIFFS
# ============================================
generate_diffs() {
    log_step "Generating diffs..."
    
    mkdir -p "$PATCHES_DIR"
    
    # Comparar wpa_supplicant.conf
    if [[ -f "$TABLET_DUMP/system/etc/wifi/wpa_supplicant.conf" ]]; then
        if [[ -f "$UPSTREAM_DIR/wifi_configs/wpa_supplicant.conf" ]]; then
            diff -u "$UPSTREAM_DIR/wifi_configs/wpa_supplicant.conf" \
                  "$TABLET_DUMP/system/etc/wifi/wpa_supplicant.conf" \
                  > "$PATCHES_DIR/wpa_supplicant.conf.patch" 2>/dev/null || true
            log_info "Generated: wpa_supplicant.conf.patch"
        fi
    fi
    
    # Comparar wpa_supplicant_overlay.conf
    if [[ -f "$TABLET_DUMP/system/etc/wifi/wpa_supplicant_overlay.conf" ]]; then
        if [[ -f "$UPSTREAM_DIR/wifi_configs/wpa_supplicant_overlay.conf" ]]; then
            diff -u "$UPSTREAM_DIR/wifi_configs/wpa_supplicant_overlay.conf" \
                  "$TABLET_DUMP/system/etc/wifi/wpa_supplicant_overlay.conf" \
                  > "$PATCHES_DIR/wpa_supplicant_overlay.conf.patch" 2>/dev/null || true
            log_info "Generated: wpa_supplicant_overlay.conf.patch"
        else
            # Copy as new file if it did not exist upstream
            cp "$TABLET_DUMP/system/etc/wifi/wpa_supplicant_overlay.conf" \
               "$PATCHES_DIR/wpa_supplicant_overlay.conf.new"
            log_info "New file: wpa_supplicant_overlay.conf (did not exist upstream)"
        fi
    fi
    
    # Comparar p2p_supplicant_overlay.conf
    if [[ -f "$TABLET_DUMP/system/etc/wifi/p2p_supplicant_overlay.conf" ]]; then
        if [[ -f "$UPSTREAM_DIR/wifi_configs/p2p_supplicant_overlay.conf" ]]; then
            diff -u "$UPSTREAM_DIR/wifi_configs/p2p_supplicant_overlay.conf" \
                  "$TABLET_DUMP/system/etc/wifi/p2p_supplicant_overlay.conf" \
                  > "$PATCHES_DIR/p2p_supplicant_overlay.conf.patch" 2>/dev/null || true
            log_info "Generated: p2p_supplicant_overlay.conf.patch"
        else
            cp "$TABLET_DUMP/system/etc/wifi/p2p_supplicant_overlay.conf" \
               "$PATCHES_DIR/p2p_supplicant_overlay.conf.new"
            log_info "New file: p2p_supplicant_overlay.conf (did not exist upstream)"
        fi
    fi
    
    # Comparar init scripts
    for rc_file in init.rc init.goldfish.rc init.trustzone.rc; do
        if [[ -f "$TABLET_DUMP/init/$rc_file" ]]; then
            if [[ -f "$UPSTREAM_DIR/init/$rc_file" ]]; then
                diff -u "$UPSTREAM_DIR/init/$rc_file" \
                      "$TABLET_DUMP/init/$rc_file" \
                      > "$PATCHES_DIR/${rc_file%.rc}.patch" 2>/dev/null || true
                log_info "Generated: ${rc_file%.rc}.patch"
            fi
        fi
    done
    
    # Comparar build.prop
    if [[ -f "$TABLET_DUMP/system/build.prop" ]] && [[ -f "$UPSTREAM_DIR/system/build.prop" ]]; then
        diff -u "$UPSTREAM_DIR/system/build.prop" \
              "$TABLET_DUMP/system/build.prop" \
              > "$PATCHES_DIR/build.prop.patch" 2>/dev/null || true
        log_info "Generated: build.prop.patch"
    fi
}

# ============================================
# ANALYZE SIGNIFICANT DIFFS
# ============================================
analyze_diffs() {
    log_step "Analyzing diffs..."
    
    echo ""
    echo "=== SIGNIFICANT DIFFS ==="
    echo ""
    
    for patch in "$PATCHES_DIR"/*.patch; do
        if [[ -f "$patch" ]] && [[ -s "$patch" ]]; then
            echo "--- $(basename "$patch") ---"
            # Show only added (+) lines that are not comments
            grep "^+\|^-" "$patch" | grep -v "^+\s*#" | grep -v "^-\s*#" | head -20
            echo ""
        fi
    done
}

# ============================================
# GENERATE FINAL REPORT
# ============================================
generate_report() {
    log_step "Generating final report..."
    
    cat > "$PATCHES_DIR/RECOVERED_FIX_SUMMARY.md" << 'REPORT_HEADER'
# Recovered Fix Report

## Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
## Spreadtrum SC8830 / Android 7.1 Nougat

---

## Summary

This report documents the recovered fixes from the tablet where the Wi-Fi Direct (P2P) issue was working.

---

## Modified Files

REPORT_HEADER

    # Add file section
    echo "### Wi-Fi Configuration Files" >> "$PATCHES_DIR/RECOVERED_FIX_SUMMARY.md"
    echo "" >> "$PATCHES_DIR/RECOVERED_FIX_SUMMARY.md"
    
    for conf_file in wpa_supplicant.conf wpa_supplicant_overlay.conf p2p_supplicant_overlay.conf; do
        if [[ -f "$PATCHES_DIR/$conf_file.patch" ]]; then
            echo "- **$conf_file**" >> "$PATCHES_DIR/RECOVERED_FIX_SUMMARY.md"
        fi
    done
    
    cat >> "$PATCHES_DIR/RECOVERED_FIX_SUMMARY.md" << 'REPORT_FOOTER'

### Init Files

- **build.prop** - System properties
- **init scripts** - Initialization scripts

---

## Next Steps

1. Review each patch in `patches/recovered_fixes/`
2. Test the fixes on a clean install
3. Document the reasons for changes

---

## Useful Commands

```bash
# Apply a specific patch
patch -p1 < patches/recovered_fixes/wpa_supplicant.conf.patch

# View detailed differences
diff -u logs/upstream_tree/... logs/tablet_dump/...
```
REPORT_FOOTER

    log_info "Report generated: $PATCHES_DIR/RECOVERED_FIX_SUMMARY.md"
}

# ============================================
# MAIN FUNCTION
# ============================================
main() {
    echo "========================================"
    echo "  UPSTREAM COMPARISON"
    echo "  Samsung Galaxy Tab E 7.0 (SM-T113NU)"
    echo "========================================"
    echo ""
    
    if [[ ! -d "$TABLET_DUMP" ]]; then
        log_error "Tablet dump directory not found"
        log_info "Run first: ./scripts/extract_current_state.sh"
        exit 1
    fi
    
    log_info "Tablet directory: $TABLET_DUMP"
    log_info "Upstream directory: $UPSTREAM_DIR"
    log_info "Output patches: $PATCHES_DIR"
    
    clone_upstream
    find_upstream_wifi_files
    generate_diffs
    analyze_diffs
    generate_report
    
    echo ""
    echo "========================================"
    log_info "COMPARISON COMPLETED!"
    echo "========================================"
    echo ""
    log_info "Patches saved in: $PATCHES_DIR"
    echo ""
    log_info "Review the generated .patch files"
    log_info "Update docs/en/RECOVERED_FIX.md with the details"
    echo ""
}

# Executar
main "$@"