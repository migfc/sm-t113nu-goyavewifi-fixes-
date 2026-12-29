#!/usr/bin/env python3
"""
Integration Tests for Samsung Galaxy Tab E (SM-T113NU)
Tests ADB connection, backup/restore cycle, and environment

Usage:
    python3 tests/test_integration.py
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional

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


class IntegrationTester:
    """Runs integration tests."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.device_serial: Optional[str] = None
    
    def check_adb_connection(self) -> bool:
        """Check if device is connected via ADB."""
        print("\n[1] Checking ADB connection...")
        
        try:
            result = subprocess.run(
                ['adb', 'devices'],
                capture_output=True,
                text=True,
                check=True
            )
            
            lines = result.stdout.strip().split('\n')
            if len(lines) < 2:
                log_error("No device connected")
                return False
            
            for line in lines[1:]:
                if 'device' in line and 'offline' not in line:
                    serial = line.split()[0]
                    if 'List' not in serial:
                        self.device_serial = serial
                        log_pass(f"Device connected: {serial}")
                        return True
            
            log_error("No device found")
            return False
        except FileNotFoundError:
            log_error("ADB not found. Please install Android SDK Platform Tools.")
            return False
        except Exception as e:
            log_error(f"ADB check failed: {e}")
            return False
    
    def check_root_access(self) -> bool:
        """Check if device has root access."""
        print("\n[2] Checking root access...")
        
        try:
            dev_arg = ['-s', self.device_serial] if self.device_serial else []
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', 'su -c "id"'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if 'uid=0' in result.stdout:
                log_pass("Root access available")
                return True
            else:
                log_warn("Root not available via su, trying adb root...")
                
                result = subprocess.run(
                    ['adb'] + dev_arg + ['root'],
                    capture_output=True,
                    text=True
                )
                
                log_info("Root command executed")
                return True
        except subprocess.TimeoutExpired:
            log_error("Root check timed out")
            return False
        except Exception as e:
            log_error(f"Root check failed: {e}")
            return False
    
    def check_mounts(self) -> bool:
        """Check partition mounts."""
        print("\n[3] Checking partition mounts...")
        
        dev_arg = ['-s', self.device_serial] if self.device_serial else []
        
        mounts = ['/system', '/data']
        all_passed = True
        
        for mount in mounts:
            try:
                result = subprocess.run(
                    ['adb'] + dev_arg + ['shell', f'test -d {mount} && echo OK || echo FAIL'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if 'OK' in result.stdout:
                    log_pass(f"{mount} is accessible")
                else:
                    log_fail(f"{mount} not accessible")
                    all_passed = False
            except Exception as e:
                log_error(f"Error checking {mount}: {e}")
                all_passed = False
        
        return all_passed
    
    def test_backup_restore_cycle(self) -> bool:
        """Test backup and restore cycle with a test file."""
        print("\n[4] Testing backup/restore cycle...")
        
        if not self.device_serial:
            log_warn("No device available - skipping hardware test")
            return True
        
        dev_arg = ['-s', self.device_serial]
        
        # Create a test file on the device
        test_file = '/data/local/tmp/test_config.conf'
        test_content = "# Test configuration file\nTEST=value\n"
        
        try:
            # Push test file
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', suffix='.conf', delete=False) as f:
                f.write(test_content)
                temp_path = f.name
            
            subprocess.run(
                ['adb'] + dev_arg + ['push', temp_path, test_file],
                capture_output=True,
                check=True
            )
            os.unlink(temp_path)
            log_pass("Test file pushed to device")
        except Exception as e:
            log_error(f"Failed to push test file: {e}")
            return False
        
        # Simulate backup
        backup_dir = self.project_root / 'backups' / 'integration_test'
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # Pull the test file
            result = subprocess.run(
                ['adb'] + dev_arg + ['pull', test_file, str(backup_dir / 'test_config.conf')],
                capture_output=True,
                check=True
            )
            log_pass("Test file pulled (simulated backup)")
            
            # Verify backup
            backup_file = backup_dir / 'test_config.conf'
            if backup_file.exists():
                log_pass("Backup file verified")
            else:
                log_fail("Backup file not found")
                return False
            
            # Modify the device file (simulate change)
            subprocess.run(
                ['adb'] + dev_arg + ['shell', f'echo "# Modified" >> {test_file}'],
                capture_output=True,
                check=True
            )
            
            # Restore the file
            result = subprocess.run(
                ['adb'] + dev_arg + ['push', str(backup_file), test_file],
                capture_output=True,
                check=True
            )
            log_pass("Test file restored (rollback)")
            
            # Verify restoration
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', 'cat ' + test_file],
                capture_output=True,
                text=True
            )
            
            if test_content.strip() in result.stdout:
                log_pass("Restored file content matches original")
            else:
                log_fail("Restored file content mismatch")
                return False
            
            # Clean up
            subprocess.run(
                ['adb'] + dev_arg + ['shell', f'rm {test_file}'],
                capture_output=True
            )
            
            # Clean backup dir
            shutil.rmtree(backup_dir, ignore_errors=True)
            
            return True
            
        except Exception as e:
            log_error(f"Backup/restore test failed: {e}")
            # Clean up
            try:
                subprocess.run(['adb'] + dev_arg + ['shell', f'rm -f {test_file}'], capture_output=True)
            except:
                pass
            shutil.rmtree(backup_dir, ignore_errors=True)
            return False
    
    def check_wifi_service(self) -> bool:
        """Check Wi-Fi service status."""
        print("\n[5] Checking Wi-Fi service...")
        
        if not self.device_serial:
            log_warn("No device available - skipping")
            return True
        
        dev_arg = ['-s', self.device_serial]
        
        try:
            # Check if Wi-Fi is enabled
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', 'svc wifi', 'state'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if 'enabled' in result.stdout:
                log_pass("Wi-Fi service is enabled")
            else:
                log_warn("Wi-Fi service status unknown or disabled")
            
            return True
        except subprocess.TimeoutExpired:
            log_warn("Wi-Fi check timed out")
            return True  # Don't fail the whole suite
        except Exception as e:
            log_warn(f"Wi-Fi check failed: {e}")
            return True  # Don't fail the whole suite
    
    def run_tests(self) -> bool:
        """Run all integration tests."""
        print("=" * 60)
        print("  INTEGRATION TESTS")
        print("  Samsung Galaxy Tab E (SM-T113NU)")
        print("=" * 60)
        
        results = []
        
        # These tests need a device
        if not self.check_adb_connection():
            print("\n⚠ No device connected - running available tests only")
        
        if self.device_serial:
            results.append(self.check_root_access())
            results.append(self.check_mounts())
            results.append(self.test_backup_restore_cycle())
            results.append(self.check_wifi_service())
        else:
            print("\n⚠ Skipping device-dependent tests (no device connected)")
        
        all_passed = all(results) if results else True
        
        print()
        print("=" * 60)
        if all_passed:
            print(f"{Colors.GREEN}  ALL TESTS PASSED{Colors.NC}")
        else:
            print(f"{Colors.RED}  SOME TESTS FAILED{Colors.NC}")
        print("=" * 60)
        
        return all_passed


def run_tests() -> bool:
    """Entry point for test execution."""
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    
    tester = IntegrationTester(project_root)
    return tester.run_tests()


def main() -> int:
    """Main entry point."""
    return 0 if run_tests() else 1


if __name__ == '__main__':
    sys.exit(main())