#!/bin/bash
# Install Git Hooks for Samsung Galaxy Tab E (SM-T113NU)
# Runs static tests before each commit

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
HOOKS_DIR="$PROJECT_ROOT/.git/hooks"

echo "========================================"
echo "  INSTALLING GIT HOOKS"
echo "  Samsung Galaxy Tab E (SM-T113NU)"
echo "========================================"
echo ""

# Create hooks directory if it doesn't exist
mkdir -p "$HOOKS_DIR"

# Create pre-commit hook
cat > "$HOOKS_DIR/pre-commit" << 'PRECOMMIT_EOF'
#!/bin/bash
# Pre-commit hook - Run static and unit tests
# Samsung Galaxy Tab E (SM-T113NU)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "Running pre-commit static tests..."

# Run Python syntax check on Python files
echo "Checking Python syntax..."
for py_file in "$PROJECT_ROOT"/scripts/*.py; do
    if [[ -f "$py_file" ]]; then
        python3 -m py_compile "$py_file"
    fi
done

# Run bash syntax check on shell scripts
echo "Checking shell syntax..."
for sh_file in "$PROJECT_ROOT"/scripts/*.sh; do
    if [[ -f "$sh_file" ]]; then
        bash -n "$sh_file"
    fi
done

# Check for CRLF line endings in patch files
echo "Checking for CRLF line endings..."
if grep -q $'\r' "$PROJECT_ROOT"patches/wifi_p2p/wifi_configs/*.conf 2>/dev/null; then
    echo "ERROR: CRLF line endings found in patch files"
    exit 1
fi

echo "All pre-commit checks passed!"
exit 0
PRECOMMIT_EOF
chmod +x "$HOOKS_DIR/pre-commit"

echo "✅ Pre-commit hook installed"
echo ""
echo "The hook will run before each commit:"
echo "  - Python syntax check"
echo "  - Bash syntax check"
echo "  - CRLF line ending check"
echo ""
echo "To skip hooks (not recommended): git commit --no-verify"
echo ""

# Also create a post-commit hook for reference
cat > "$HOOKS_DIR/post-commit" << 'POSTCOMMIT_EOF'
#!/bin/bash
# Post-commit hook - Run full test suite
# Samsung Galaxy Tab E (SM-T113NU)

echo "Running full test suite after commit..."

cd "$PROJECT_ROOT"

# Run unit tests only (hardware tests need device)
python3 tests/run_all_tests.py --unit

echo "Post-commit tests completed"
POSTCOMMIT_EOF
chmod +x "$HOOKS_DIR/post-commit"

echo "✅ Post-commit hook installed"
echo ""
echo "Git hooks installed successfully!"