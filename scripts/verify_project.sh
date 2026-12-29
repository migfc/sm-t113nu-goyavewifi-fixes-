#!/bin/bash
# Verify project structure and run all tests
# Part of the Wi-Fi P2P diagnostic toolkit

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Colors
if [[ -t 1 ]]; then
    RED='\033[0;31m'
    GREEN='\033[0;32m'
    # shellcheck disable=SC2034
    YELLOW='\033[1;33m'
    # shellcheck disable=SC2034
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

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

check_structure() {
    log_step "Checking project structure..."
    
    local errors=0
    
    # Check required directories
    for dir in scripts/wifi_p2p patches/wifi_p2p/patches/wifi_p2p/wifi_configs patches/wifi_p2p/sepolicy patches/wifi_p2p/init docs logs backups; do
        local full_path="$PROJECT_ROOT/$dir"
        if [[ ! -d "$full_path" ]]; then
            log_error "Missing directory: $dir"
            ((errors++))
        fi
    done
    
    # Check required files
    for file in scripts/debug_wifi_p2p.sh scripts/wifi_p2p/config.sh scripts/wifi_p2p/logger.sh scripts/wifi_p2p/main.sh; do
        local full_path="$PROJECT_ROOT/$file"
        if [[ ! -f "$full_path" ]]; then
            log_error "Missing file: $file"
            ((errors++))
        fi
    done
    
    return $errors
}

run_shellcheck() {
    log_step "Running shellcheck..."
    
    local errors=0
    
    while IFS= read -r -d '' script; do
        if ! shellcheck "$script" > /dev/null 2>&1; then
            log_error "shellcheck failed: $script"
            ((errors++))
        fi
    done < <(find "$PROJECT_ROOT/scripts" -name "*.sh" -print0)
    
    if [[ $errors -eq 0 ]]; then
        log_info "All scripts pass shellcheck"
    fi
    
    return $errors
}

run_tests() {
    log_step "Running test suite..."
    
    local test_script="$PROJECT_ROOT/scripts/test_patches.sh"
    
    if [[ -x "$test_script" ]]; then
        "$test_script"
        return $?
    else
        log_error "Test script not found or not executable"
        return 1
    fi
}

show_status() {
    echo ""
    echo "========================================"
    echo "  PROJECT STATUS"
    echo "========================================"
    echo ""
    
    log_info "Project root: $PROJECT_ROOT"
    echo ""
    
    echo "=== Git Status ==="
    cd "$PROJECT_ROOT"
    git status --short
    echo ""
    
    echo "=== Recent Commits ==="
    git log --oneline --since="1 day ago" 2>/dev/null || echo "No recent commits"
    echo ""
    
    echo "=== File Count ==="
    echo "Shell scripts: $(find scripts -name "*.sh" | wc -l)"
    echo "Documentation: $(find docs -name "*.md" | wc -l)"
    echo "Patches: $(find patches -name "*.conf" -o -name "*.te" -o -name "*.patch" | wc -l)"
    echo ""
}

main() {
    echo "========================================"
    echo "  PROJECT VERIFICATION"
    echo "  Samsung Galaxy Tab E (SM-T113NU)"
    echo "========================================"
    echo ""
    
    local total_errors=0
    
    check_structure || ((total_errors++))
    
    echo ""
    
    run_shellcheck || ((total_errors++))
    
    echo ""
    
    run_tests || ((total_errors++))
    
    show_status
    
    echo "========================================"
    if [[ $total_errors -eq 0 ]]; then
        log_info "All checks passed!"
    else
        log_error "$total_errors check(s) failed"
    fi
    echo "========================================"
    
    return $total_errors
}

main "$@"