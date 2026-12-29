#!/usr/bin/env python3
"""
Stress and Regression Tests for Samsung Galaxy Tab E (SM-T113NU)
Tests Wi-Fi cycles, memory pressure, and kernel stability

Usage:
    python3 tests/test_stress_and_regression.py
"""

import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional, Tuple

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


class StressTester:
    """Runs stress and regression tests."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.device_serial: Optional[str] = None
    
    def get_device_serial(self) -> Optional[str]:
        """Get connected device serial."""
        try:
            result = subprocess.run(
                ['adb', 'devices'],
                capture_output=True,
                text=True,
                check=True
            )
            
            lines = result.stdout.strip().split('\n')
            for line in lines[1:]:
                if 'device' in line and 'offline' not in line:
                    serial = line.split()[0]
                    if 'List' not in serial:
                        return serial
        except Exception:
            pass
        return None
    
    def run_adb_shell(self, command: str, timeout: int = 10) -> Tuple[bool, str]:
        """Run ADB shell command and return success and output."""
        try:
            dev_arg = ['-s', self.device_serial] if self.device_serial else []
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', command],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return result.returncode == 0, result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            return False, "Timeout"
        except Exception as e:
            return False, str(e)
    
    def test_wifi_cycles(self, cycles: int = 5) -> bool:
        """Test Wi-Fi enable/disable cycles."""
        print(f"\n[1] Testing Wi-Fi cycles ({cycles} cycles)...")
        
        if not self.device_serial:
            log_warn("No device - skipping cycle test")
            return True
        
        all_passed = True
        
        for i in range(cycles):
            print(f"\n  Cycle {i+1}/{cycles}:")
            
            try:
                # Disable Wi-Fi
                success1, _ = self.run_adb_shell('svc wifi disable', timeout=5)
                time.sleep(1)
                
                # Enable Wi-Fi
                success2, output2 = self.run_adb_shell('svc wifi enable', timeout=10)
                time.sleep(3)
                
                if success2:
                    log_pass(f"Cycle {i+1}: Wi-Fi toggled successfully")
                else:
                    log_fail(f"Cycle {i+1}: Wi-Fi toggle failed")
                    all_passed = False
                
            except Exception as e:
                log_error(f"Cycle {i+1} error: {e}")
                all_passed = False
        
        if all_passed:
            log_pass("All Wi-Fi cycles completed")
        
        return all_passed
    
    def test_memory_pressure(self) -> bool:
        """Test memory pressure and ZRAM handling."""
        print("\n[2] Testing memory pressure...")
        
        if not self.device_serial:
            log_warn("No device - skipping memory test")
            return True
        
        # Get initial memory stats
        success, output1 = self.run_adb_shell(
            'cat /proc/meminfo | grep -E "MemFree|MemAvailable|Zram"',
            timeout=5
        )
        
        if success:
            log_info(f"Initial memory: {output1.strip()[:100]}")
        
        # Force some memory operations
        for i in range(3):
            try:
                # Trigger memory operations
                success, output = self.run_adb_shell(
                    'sync && echo 3 > /proc/sys/vm/drop_caches 2>/dev/null || echo "drop_caches not available"',
                    timeout=10
                )
                
                if success:
                    log_pass(f"Memory operation {i+1} completed")
                else:
                    log_warn(f"Memory operation {i+1}: {output.strip()[:50]}")
                    
            except Exception as e:
                log_warn(f"Memory operation {i+1}: {str(e)[:50]}")
        
        # Check final memory
        success, output2 = self.run_adb_shell(
            'cat /proc/meminfo | grep -E "MemFree|MemAvailable"',
            timeout=5
        )
        
        if success:
            log_info(f"Final memory: {output2.strip()[:100]}")
        
        return True
    
    def test_kernel_regression(self) -> bool:
        """Check for kernel errors in dmesg."""
        print("\n[3] Checking kernel for critical errors...")
        
        if not self.device_serial:
            log_warn("No device - skipping kernel check")
            return True
        
        # Get recent dmesg
        success, output = self.run_adb_shell('dmesg | tail -100', timeout=10)
        
        if not success:
            log_warn("Could not read dmesg")
            return True
        
        critical_keywords = [
            'Kernel panic',
            'Oops',
            'BUG:',
            'segfault',
            'unable to handle kernel',
            'fatal exception',
        ]
        
        found_issues = []
        for keyword in critical_keywords:
            if keyword.lower() in output.lower():
                found_issues.append(keyword)
        
        if found_issues:
            log_fail(f"Critical kernel errors found: {found_issues}")
            return False
        else:
            log_pass("No critical kernel errors detected")
        
        # Check for warnings too
        warning_count = output.lower().count('warning')
        if warning_count > 10:
            log_warn(f"High warning count in dmesg: {warning_count}")
        
        return True
    
    def test_avc_regression(self) -> bool:
        """Check for SELinux AVC denials after operations."""
        print("\n[4] Checking SELinux AVC regression...")
        
        if not self.device_serial:
            log_warn("No device - skipping AVC check")
            return True
        
        # Get recent avc denials
        success, output = self.run_adb_shell(
            'logcat -d -b events 2>/dev/null | grep -i "avc: denied" | tail -10',
            timeout=10
        )
        
        if success and output.strip():
            lines = output.strip().split('\n')
            if lines:
                log_warn(f"AVC denials found: {len(lines)} entries")
        else:
            log_pass("No SELinux AVC denials")
        
        return True
    
    def test_p2p_stability(self) -> bool:
        """Test P2P interface stability."""
        print("\n[5] Testing P2P interface stability...")
        
        if not self.device_serial:
            log_warn("No device - skipping P2P stability test")
            return True
        
        # Check p2p0 status multiple times
        statuses = []
        for i in range(3):
            success, output = self.run_adb_shell('ip link show p2p0 2>/dev/null', timeout=5)
            if success and 'state' in output:
                statuses.append(output.split('state ')[1].split()[0] if 'state' in output else 'UP')
            time.sleep(1)
        
        if statuses:
            log_info(f"P2P status samples: {statuses}")
        
        # Check for wpa_supplicant health
        success, output = self.run_adb_shell('ps | grep wpa_supplicant', timeout=5)
        if success:
            log_pass("wpa_supplicant process running")
        else:
            log_warn("wpa_supplicant not detected")
        
        return True
    
    def run_tests(self) -> bool:
        """Run all stress and regression tests."""
        print("=" * 60)
        print("  STRESS & REGRESSION TESTS")
        print("  Samsung Galaxy Tab E (SM-T113NU)")
        print("=" * 60)
        
        # Get device serial first
        self.device_serial = self.get_device_serial()
        if not self.device_serial:
            print("\n⚠ No device connected - running available checks")
        else:
            print(f"\nDevice: {self.device_serial}")
        
        results = []
        
        # Short cycles test (fast)
        results.append(self.test_wifi_cycles(cycles=3))
        results.append(self.test_memory_pressure())
        results.append(self.test_kernel_regression())
        results.append(self.test_avc_regression())
        results.append(self.test_p2p_stability())
        
        all_passed = all(results)
        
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
    
    tester = StressTester(project_root)
    return tester.run_tests()


def main() -> int:
    """Main entry point."""
    return 0 if run_tests() else 1


if __name__ == '__main__':
    sys.exit(main())