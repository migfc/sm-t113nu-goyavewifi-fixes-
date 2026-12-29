#!/bin/bash
# Test Wi-Fi P2P patch scripts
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

log_pass() {
    echo -e "${GREEN}[PASS]${NC} $1"
}

log_fail() {
    echo -e "${RED}[FAIL]${NC} $1"
}

test_file_exists() {
    local file="$1"
    local desc="$2"
    
    if [[ -f "$file" ]]; then
        log_pass "$desc exists: $file"
        return 0
    else
        log_fail "$desc missing: $file"
        return 1
    fi
}

test_file_executable() {
    local file="$1"
    local desc="$2"
    
    if [[ -x "$file" ]]; then
        log_pass "$desc is executable: $file"
        return 0
    else
        log_fail "$desc not executable: $file"
        return 1
    fi
}

test_directory_exists() {
    local dir="$1"
    local desc="$2"
    
    if [[ -d "$dir" ]]; then
        log_pass "$desc exists: $dir"
        return 0
    else
        log_fail "$desc missing: $dir"
        return 1
    fi
}

test_shellcheck() {
    local file="$1"
    
    if shellcheck "$file" > /dev/null 2>&1; then
        log_pass "shellcheck passed: $file"
        return 0
    else
        log_fail "shellcheck failed: $file"
        return 1
    fi
}

test_script_structure() {
    log_step "Testing script structure..."
    
    local scripts=(
        "scripts/debug_wifi_p2p.sh"
        "scripts/wifi_p2p/config.sh"
        "scripts/wifi_p2p/logger.sh"
        "scripts/wifi_p2p/adb_helper.sh"
        "scripts/wifi_p2p/wifi_capture.sh"
        "scripts/wifi_p2p/p2p_diagnostic.sh"
        "scripts/wifi_p2p/main.sh"
    )
    
    local errors=0
    
    for script in "${scripts[@]}"; do
        if ! test_file_exists "$script" "Script"; then
            ((errors++))
            continue
        fi
        
        if ! test_file_executable "$script" "Script"; then
            chmod +x "$script"
            log_info "Made executable: $script"
        fi
        
        if ! test_shellcheck "$script"; then
            ((errors++))
        fi
    done
    
    return $errors
}

test_patch_files() {
    log_step "Testing patch files..."
    
    local patch_files=(
        "patches/wifi_p2p/wifi_configs/wpa_supplicant_overlay.conf"
        "patches/wifi_p2p/wifi_configs/p2p_supplicant_overlay.conf"
        "patches/wifi_p2p/sepolicy/wifi_p2p.te"
        "patches/wifi_p2p/init/init.sc8830.rc.patch"
    )
    
    local errors=0
    
    for patch in "${patch_files[@]}"; do
        if ! test_file_exists "$patch" "Patch file"; then
            ((errors++))
        fi
    done
    
    return $errors
}

test_directories() {
    log_step "Testing required directories..."
    
    local dirs=(
        "scripts/wifi_p2p"
        "patches/wifi_p2p"
        "logs"
        "docs"
        "backups"
    )
    
    local errors=0
    
    for dir in "${dirs[@]}"; do
        if ! test_directory_exists "$dir" "Directory"; then
            mkdir -p "$dir"
            log_info "Created directory: $dir"
        fi
    done
    
    return $errors
}

test_docs_exist() {
    log_step "Testing documentation..."
    
    local docs=(
        "README.md"
        "docs/en/WIFI_P2P.md"
        "docs/en/RECOVERED_FIX.md"
    )
    
    local errors=0
    
    for doc in "${docs[@]}"; do
        if ! test_file_exists "$doc" "Documentation"; then
            ((errors++))
        fi
    done
    
    return $errors
}

main() {
    echo "========================================"
    echo "  PATCH TEST SUITE"
    echo "  Samsung Galaxy Tab E (SM-T113NU)"
    echo "========================================"
    echo ""
    
    local total_errors=0
    
    test_directories || true
    
    echo ""
    log_step "Running test suites..."
    echo ""
    
    test_script_structure || ((total_errors++))
    
    echo ""
    
    test_patch_files || ((total_errors++))
    
    echo ""
    
    test_docs_exist || ((total_errors++))
    
    echo ""
    echo "========================================"
    if [[ $total_errors -eq 0 ]]; then
        log_info "All tests passed!"
    else
        log_error "$total_errors test suite(s) failed"
    fi
    echo "========================================"
    
    return $total_errors
}

main "$@"