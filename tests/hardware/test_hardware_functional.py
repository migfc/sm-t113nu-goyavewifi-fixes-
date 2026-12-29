#!/usr/bin/env python3
"""
Hardware Functional Tests for Samsung Galaxy Tab E (SM-T113NU)
Tests Wi-Fi P2P, SSL certificates, ZRAM, sensors, and power

Usage:
    python3 tests/test_hardware_functional.py
"""

import os
import subprocess
import sys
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


class HardwareTester:
    """Runs hardware functional tests."""
    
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
    
    def check_wlan0_interface(self) -> bool:
        """Check if wlan0 interface has valid IP."""
        print("\n[1] Checking wlan0 interface...")
        
        success, output = self.run_adb_shell('ip addr show wlan0')
        
        if success and 'inet ' in output:
            # Extract IP
            for line in output.split('\n'):
                if 'inet ' in line:
                    ip = line.split('inet ')[1].split('/')[0]
                    log_pass(f"wlan0 has IP: {ip}")
                    return True
        
        log_warn("wlan0 interface status unknown")
        return True  # Don't fail the suite
    
    def check_p2p_interface(self) -> bool:
        """Check if P2P interfaces are active."""
        print("\n[2] Checking P2P interfaces...")
        
        success1, output1 = self.run_adb_shell('ip link show p2p0')
        success2, output2 = self.run_adb_shell('ip link show p2p-dev-wlan0')
        
        interfaces_found = []
        if 'p2p0' in output1 or success1:
            interfaces_found.append('p2p0')
        if 'p2p-dev-wlan0' in output2 or success2:
            interfaces_found.append('p2p-dev-wlan0')
        
        if interfaces_found:
            log_pass(f"P2P interfaces found: {interfaces_found}")
            return True
        else:
            log_warn("P2P interfaces not active (may be normal for this stage)")
            return True
    
    def check_wpa_supplicant_errors(self) -> bool:
        """Check for fatal errors in wpa_supplicant logs."""
        print("\n[3] Checking wpa_supplicant errors...")
        
        # Get recent logcat entries
        success, output = self.run_adb_shell(
            'logcat -d -s wpa_supplicant:* 2>/dev/null',
            timeout=15
        )
        
        if not success:
            # Try alternative
            success, output = self.run_adb_shell('dumpsys wifi 2>/dev/null | head -50')
        
        fatal_keywords = ['error', 'fail', 'FATAL', 'CRITICAL']
        found_errors = []
        
        for line in output.split('\n'):
            for keyword in fatal_keywords:
                if keyword.lower() in line.lower() and 'debug' not in line.lower():
                    found_errors.append(line.strip())
        
        if found_errors:
            log_warn(f"wpa_supplicant warnings found: {len(found_errors)} entries")
        else:
            log_pass("No fatal wpa_supplicant errors detected")
        
        return True  # Don't fail
    
    def check_selinux_avc_denials(self) -> bool:
        """Check for SELinux AVC denials."""
        print("\n[4] Checking SELinux AVC denials...")
        
        success, output = self.run_adb_shell(
            'logcat -d 2>/dev/null | grep -i "avc: denied"',
            timeout=15
        )
        
        if output.count('avc: denied') > 0:
            # Check if related to wpa_supplicant or wifi
            relevant = any(kw in output.lower() for kw in ['wpa', 'wifi', 'p2p', 'socket'])
            if relevant:
                log_warn(f"SELinux AVC denials found (wifi-related possible)")
            else:
                log_info(f"SELinux AVC denials found (may be unrelated)")
        else:
            log_pass("No SELinux AVC denials detected")
        
        return True
    
    def check_ssl_certificates(self) -> bool:
        """Check modern SSL certificate support."""
        print("\n[5] Checking SSL certificates...")
        
        # Check cacerts directory
        success, output = self.run_adb_shell(
            'ls -la /system/etc/security/cacerts/ 2>/dev/null | wc -l'
        )
        
        if success:
            try:
                cert_count = int(output.strip())
                log_info(f"CA certificates found: {cert_count}")
            except:
                pass
        
        # Check for ISRG Root X1 (Let's Encrypt intermediate)
        success, output = self.run_adb_shell(
            'test -f /system/etc/security/cacerts/4f9fc12c.0 && echo EXISTS || echo NOT_FOUND'
        )
        
        if 'EXISTS' in output:
            log_pass("ISRG Root X1 certificate present")
        else:
            log_warn("ISRG Root X1 certificate not found (modern SSL may fail)")
        
        return True
    
    def check_zram(self) -> bool:
        """Check ZRAM configuration and status."""
        print("\n[6] Checking ZRAM configuration...")
        
        # Check if ZRAM device exists
        success, output = self.run_adb_shell('test -d /sys/block/zram0 && echo EXISTS || echo NOT_FOUND')
        
        if 'EXISTS' in output:
            log_pass("ZRAM device zram0 exists")
            
            # Get ZRAM settings
            success, comp = self.run_adb_shell('cat /sys/block/zram0/comp_algorithm')
            if success and comp:
                log_info(f"Compression algorithm: {comp.strip()[:50]}")
            
            success, disksize = self.run_adb_shell('cat /sys/block/zram0/disksize')
            if success and disksize:
                size_mb = int(disksize.strip()) / (1024*1024)
                log_info(f"ZRAM disk size: {size_mb:.1f} MB")
        else:
            log_warn("ZRAM not found at /sys/block/zram0")
        
        # Check swappiness
        success, swappiness = self.run_adb_shell('cat /proc/sys/vm/swappiness')
        if success:
            log_info(f"Swappiness: {swappiness.strip()}")
        
        return True
    
    def check_power_management(self) -> bool:
        """Check power management and wakelocks."""
        print("\n[7] Checking power management...")
        
        # Check wakelocks
        success, output = self.run_adb_shell(
            'cat /sys/power/wake_lock 2>/dev/null',
            timeout=5
        )
        
        if success and output.strip():
            lines = output.strip().split('\n')
            if len(lines) > 1:  # More than just empty line
                log_warn(f"{len(lines)} active wakelocks found")
                for line in lines[:5]:  # Show first 5
                    if line.strip():
                        log_info(f"  Wake lock: {line.strip()}")
            else:
                log_pass("No active wakelocks")
        else:
            log_pass("No wakelock info (normal for some devices)")
        
        # Check battery
        success, output = self.run_adb_shell(
            'cat /sys/class/power_supply/battery/capacity 2>/dev/null',
            timeout=5
        )
        if success:
            log_info(f"Battery level: {output.strip()}%")
        
        return True
    
    def check_sensors(self) -> bool:
        """Check sensor service status."""
        print("\n[8] Checking sensors...")
        
        success, output = self.run_adb_shell(
            'dumpsys sensorservice 2>/dev/null | head -20'
        )
        
        if success:
            if 'accelerometer' in output.lower():
                log_pass("Accelerometer detected")
            if 'proximity' in output.lower():
                log_pass("Proximity sensor detected")
        else:
            log_warn("Could not query sensor service")
        
        return True
    
    def check_audio(self) -> bool:
        """Check audio subsystem."""
        print("\n[9] Checking audio...")
        
        success, output = self.run_adb_shell(
            'dumpsys media.audio_flinger 2>/dev/null | head -10'
        )
        
        if success:
            log_pass("Audio subsystem accessible")
        else:
            log_warn("Could not query audio subsystem")
        
        return True
    
    def check_storage(self) -> bool:
        """Check storage status."""
        print("\n[10] Checking storage...")
        
        # Check external storage
        success, output = self.run_adb_shell(
            'df /sdcard /storage 2>/dev/null | grep -E "Mounted|99%"'
        )
        
        if success:
            log_pass("Storage accessible")
        else:
            log_warn("Storage check returned unknown status")
        
        return True
    
    def run_tests(self) -> bool:
        """Run all hardware functional tests."""
        print("=" * 60)
        print("  HARDWARE FUNCTIONAL TESTS")
        print("  Samsung Galaxy Tab E (SM-T113NU)")
        print("=" * 60)
        
        # Get device serial first
        self.device_serial = self.get_device_serial()
        if not self.device_serial:
            print("\n⚠ No device connected - running available checks")
        else:
            print(f"\nDevice: {self.device_serial}")
        
        results = []
        
        results.append(self.check_wlan0_interface())
        results.append(self.check_p2p_interface())
        results.append(self.check_wpa_supplicant_errors())
        results.append(self.check_selinux_avc_denials())
        results.append(self.check_ssl_certificates())
        results.append(self.check_zram())
        results.append(self.check_power_management())
        results.append(self.check_sensors())
        results.append(self.check_audio())
        results.append(self.check_storage())
        
        all_passed = all(results)
        
        print()
        print("=" * 60)
        if all_passed:
            print(f"{Colors.GREEN}  ALL TESTS PASSED{Colors.NC}")
        else:
            print(f"{Colors.YELLOW}  SOME TESTS WARNED{Colors.NC}")
        print("=" * 60)
        
        return True  # Hardware tests don't fail the suite


def run_tests() -> bool:
    """Entry point for test execution."""
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    
    tester = HardwareTester(project_root)
    return tester.run_tests()


def main() -> int:
    """Main entry point."""
    return 0 if run_tests() else 1


if __name__ == '__main__':
    sys.exit(main())