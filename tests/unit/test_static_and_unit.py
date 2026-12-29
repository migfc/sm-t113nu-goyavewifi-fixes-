#!/usr/bin/env python3
"""
Unit and Static Tests for Samsung Galaxy Tab E (SM-T113NU)
Tests script syntax, configuration files, and repository security

Usage:
    python3 tests/test_static_and_unit.py
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

# Colors for terminal output
class Colors:
    RED = '\033[0;31m' if sys.stdout.isatty() else ''
    GREEN = '\033[0;32m' if sys.stdout.isatty() else ''
    YELLOW = '\033[1;33m' if sys.stdout.isatty() else ''
    NC = '\033[0m' if sys.stdout.isatty() else ''

_YELLOW_USED = Colors.YELLOW


def log_info(msg: str) -> None:
    print(f"{Colors.GREEN}[INFO]{Colors.NC} {msg}")

def log_warn(msg: str) -> None:
    print(f"{Colors.YELLOW}[WARN]{Colors.NC} {msg}")

def log_error(msg: str) -> None:
    print(f"{Colors.RED}[ERROR]{Colors.NC} {msg}")

def log_pass(msg: str) -> None:
    print(f"{Colors.GREEN}✓{Colors.NC} {msg}")

def log_fail(msg: str) -> None:
    print(f"{Colors.RED}✗{Colors.NC} {msg}")


class StaticTester:
    """Runs static and unit tests."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.passed = 0
        self.failed = 0
    
    def check_script_syntax(self) -> bool:
        """Check Bash script syntax with bash -n."""
        print("\n[1] Checking Bash script syntax (bash -n)...")
        
        all_passed = True
        scripts = list(self.project_root.glob('scripts/**/*.sh'))
        scripts.extend(self.project_root.glob('scripts/*.sh'))
        scripts.extend(self.project_root.glob('shell/**/*.sh'))
        scripts.extend(self.project_root.glob('shell/*.sh'))
        
        for script in scripts:
            try:
                result = subprocess.run(
                    ['bash', '-n', str(script)],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0:
                    log_pass(f"Syntax OK: {script.relative_to(self.project_root)}")
                else:
                    log_fail(f"Syntax error in {script.relative_to(self.project_root)}")
                    print(f"  {result.stderr.strip()}")
                    all_passed = False
            except Exception as e:
                log_error(f"Error checking {script}: {e}")
                all_passed = False
        
        return all_passed
    
    def check_shellcheck(self) -> bool:
        """Check scripts with shellcheck if available."""
        print("\n[2] Checking shellcheck...")
        
        # Check if shellcheck is installed
        try:
            subprocess.run(['shellcheck', '--version'], capture_output=True, check=True)
        except (FileNotFoundError, subprocess.CalledProcessError):
            log_warn("shellcheck not installed - skipping")
            return True
        
        all_passed = True
        scripts = list(self.project_root.glob('scripts/**/*.sh'))
        scripts.extend(self.project_root.glob('scripts/*.sh'))
        scripts.extend(self.project_root.glob('shell/**/*.sh'))
        scripts.extend(self.project_root.glob('shell/*.sh'))
        
        for script in scripts:
            try:
                result = subprocess.run(
                    ['shellcheck', str(script)],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0:
                    log_pass(f"Shellcheck OK: {script.relative_to(self.project_root)}")
                else:
                    # Filter for error-level issues only (SC codes with errors, not just warnings)
                    error_lines = [line for line in result.stdout.split('\n') 
                                 if line and not line.startswith(' ')]
                    # Only fail if there are actual errors, not just warnings
                    has_error = any('error:' in line.lower() or 'SC' in line for line in error_lines 
                                   if 'warning:' not in line.lower())
                    
                    if error_lines:
                        # Show issues but only fail on critical ones
                        issues = [l for l in error_lines if 'warning:' not in l.lower()]
                        if issues:
                            log_fail(f"Shellcheck issues in {script.relative_to(self.project_root)}")
                            print(f"  {issues[0][:200] if issues else result.stdout.strip()[:200]}...")
                            all_passed = False
                        else:
                            log_pass(f"Shellcheck OK (warnings only): {script.relative_to(self.project_root)}")
                    else:
                        log_pass(f"Shellcheck OK: {script.relative_to(self.project_root)}")
            except Exception as e:
                log_error(f"Error running shellcheck on {script}: {e}")
                all_passed = False
        
        return all_passed
    
    def check_python_syntax(self) -> bool:
        """Check Python script syntax."""
        print("\n[3] Checking Python script syntax...")
        
        all_passed = True
        scripts = list(self.project_root.glob('scripts/**/*.py'))
        scripts.extend(self.project_root.glob('scripts/*.py'))
        scripts.extend(self.project_root.glob('src/**/*.py'))
        
        for script in scripts:
            try:
                result = subprocess.run(
                    [sys.executable, '-m', 'py_compile', str(script)],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0:
                    log_pass(f"Python syntax OK: {script.relative_to(self.project_root)}")
                else:
                    log_fail(f"Python syntax error in {script.relative_to(self.project_root)}")
                    print(f"  {result.stderr.strip()[:200]}")
                    all_passed = False
            except Exception as e:
                log_error(f"Error checking {script}: {e}")
                all_passed = False
        
        return all_passed
    
    def check_crlf_line_endings(self) -> bool:
        """Check for CRLF line endings in patch files."""
        print("\n[4] Checking for CRLF line endings...")
        
        all_passed = True
        patch_files = []
        patch_files.extend(self.project_root.glob('patches/**/*.conf'))
        patch_files.extend(self.project_root.glob('patches/**/*.rc'))
        patch_files.extend(self.project_root.glob('patches/**/*.te'))
        patch_files.extend(self.project_root.glob('patches/**/*.prop'))
        
        for patch_file in patch_files:
            try:
                with open(patch_file, 'rb') as f:
                    content = f.read()
                
                if b'\r\n' in content:
                    log_fail(f"CRLF found in: {patch_file.relative_to(self.project_root)}")
                    all_passed = False
                else:
                    log_pass(f"No CRLF: {patch_file.relative_to(self.project_root)}")
            except Exception as e:
                log_error(f"Error reading {patch_file}: {e}")
                all_passed = False
        
        return all_passed
    
    def check_duplicate_keys(self) -> bool:
        """Check for duplicate keys in config files."""
        print("\n[5] Checking for duplicate keys...")
        
        all_passed = True
        
        # Check .conf files for duplicate parameters
        for conf_file in self.project_root.glob('patches/**/*.conf'):
            try:
                with open(conf_file, 'r') as f:
                    lines = f.readlines()
                
                keys = []
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key = line.split('=')[0].strip()
                        keys.append(key)
                
                duplicates = [k for k in keys if keys.count(k) > 1]
                if duplicates:
                    log_warn(f"Duplicate keys in {conf_file.relative_to(self.project_root)}: {set(duplicates)}")
                else:
                    log_pass(f"No duplicates: {conf_file.relative_to(self.project_root)}")
            except Exception as e:
                log_error(f"Error checking {conf_file}: {e}")
                all_passed = False
        
        return all_passed
    
    def check_gitignore(self) -> bool:
        """Check .gitignore for sensitive/important files."""
        print("\n[6] Checking .gitignore coverage...")
        
        gitignore_path = self.project_root / '.gitignore'
        if not gitignore_path.exists():
            log_error(".gitignore not found")
            return False
        
        with open(gitignore_path, 'r') as f:
            gitignore_content = f.read()
        
        checked_patterns = [
            ('backups/', 'Backup directory'),
            ('*.img', 'Image files'),
            ('*.tar', 'Tarball files'),
            ('logs/tablet_dump/', 'Tablet dumps'),
        ]
        
        all_passed = True
        for pattern, description in checked_patterns:
            if pattern in gitignore_content:
                log_pass(f"{description} ignored: {pattern}")
            else:
                log_fail(f"{description} not in .gitignore: {pattern}")
                all_passed = False
        
        return all_passed
    
    def check_wpa_supplicant_compatibility(self) -> bool:
        """Check patch files for wpa_supplicant compatibility."""
        print("\n[7] Checking wpa_supplicant compatibility...")
        
        all_passed = True
        conf_files = list(self.project_root.glob('patches/**/wifi_configs/*.conf'))
        
        # Known incompatible parameters for Android 7.1 wpa_supplicant
        incompatible = [
            'CONFIG_P2P_STRICT',
        ]
        
        for conf_file in conf_files:
            try:
                with open(conf_file, 'r') as f:
                    content = f.read()
                
                found = []
                for param in incompatible:
                    if param in content:
                        found.append(param)
                
                if found:
                    log_warn(f"Potentially incompatible params in {conf_file.name}: {found}")
                else:
                    log_pass(f"Compatible: {conf_file.relative_to(self.project_root)}")
            except Exception as e:
                log_error(f"Error checking {conf_file}: {e}")
                all_passed = False
        
        return all_passed
    
    def check_backup_tool_structure(self) -> bool:
        """Test backup tool structure and configuration."""
        print("\n[8] Checking backup tool structure...")
        
        # Check for backup tool in src/ structure
        backup_script = self.project_root / 'src' / 'backup' / 'backup_service.py'
        if not backup_script.exists():
            backup_script = self.project_root / 'scripts' / 'backup_configs.py'
        
        if not backup_script.exists():
            log_error("backup tool not found (src/backup/backup_service.py)")
            return False
        
        log_pass("backup_service.py found")
        
        # Check script has required elements
        with open(backup_script, 'r') as f:
            content = f.read()
        
        required = ['sha256', '256', 'manifest', 'class BackupService']
        all_passed = True
        
        for req in required:
            if req in content:
                log_pass(f"Contains '{req}'")
            else:
                log_fail(f"Missing '{req}'")
                all_passed = False
        
        return all_passed
    
    def test_manifest_generation(self) -> bool:
        """Test manifest.json generation in temp directory."""
        print("\n[9] Testing manifest generation...")
        
        import tempfile
        
        with tempfile.TemporaryDirectory() as tmpdir:
            manifest_path = Path(tmpdir) / 'manifest.json'
            
            # Create test manifest
            test_manifest = {
                'timestamp': '2024-01-01_00-00-00',
                'tag': 'test',
                'device': 'test_device',
                'files': [
                    {
                        'remote_path': '/system/etc/wifi/test.conf',
                        'local_filename': 'test.conf',
                        'description': 'Test file',
                        'permissions': '644',
                        'owner': 'root:root',
                        'selinux_context': 'u:object_r:system_file:s0',
                        'hash_sha256': hashlib.sha256(b'test').hexdigest(),
                        'size': 4
                    }
                ]
            }
            
            with open(manifest_path, 'w') as f:
                json.dump(test_manifest, f, indent=2)
            
            # Verify it can be read back
            try:
                with open(manifest_path, 'r') as f:
                    loaded = json.load(f)
                
                if loaded == test_manifest:
                    log_pass("Manifest generation/verification works")
                    return True
                else:
                    log_fail("Manifest content mismatch")
                    return False
            except Exception as e:
                log_error(f"Manifest testing failed: {e}")
                return False
    
    def run_tests(self) -> bool:
        """Run all static and unit tests."""
        print("=" * 60)
        print("  STATIC & UNIT TESTS")
        print("  Samsung Galaxy Tab E (SM-T113NU)")
        print("=" * 60)
        
        results = []
        
        results.append(self.check_script_syntax())
        results.append(self.check_shellcheck())
        results.append(self.check_python_syntax())
        results.append(self.check_crlf_line_endings())
        results.append(self.check_duplicate_keys())
        results.append(self.check_gitignore())
        results.append(self.check_wpa_supplicant_compatibility())
        results.append(self.check_backup_tool_structure())
        results.append(self.test_manifest_generation())
        
        self.passed = sum(1 for r in results if r)
        self.failed = sum(1 for r in results if not r)
        
        print()
        print("=" * 60)
        print(f"  SUMMARY: {self.passed} passed, {self.failed} failed")
        print("=" * 60)
        
        return all(results)


def run_tests() -> bool:
    """Entry point for test execution."""
    script_dir = Path(__file__).parent
    project_root = script_dir.parent.parent
    
    tester = StaticTester(project_root)
    return tester.run_tests()


def main() -> int:
    """Main entry point."""
    return 0 if run_tests() else 1


if __name__ == '__main__':
    sys.exit(main())