#!/usr/bin/env python3
"""
P2P Fix Installation Tool
Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
Part of the P2P Management Toolkit

This script installs Wi-Fi P2P fixes with:
- Pre-flight backup
- Automatic rollback on failure
- Health check validation
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Colors for terminal output
class Colors:
    RED = '\033[0;31m' if sys.stdout.isatty() else ''
    GREEN = '\033[0;32m' if sys.stdout.isatty() else ''
    YELLOW = '\033[1;33m' if sys.stdout.isatty() else ''
    BLUE = '\033[0;34m' if sys.stdout.isatty() else ''
    NC = '\033[0m' if sys.stdout.isatty() else ''

_YELLOW_USED = Colors.YELLOW

def log_info(msg: str) -> None:
    print(f"{Colors.GREEN}[INFO]{Colors.NC} {msg}")

def log_warn(msg: str) -> None:
    print(f"{Colors.YELLOW}[WARN]{Colors.NC} {msg}")

def log_error(msg: str) -> None:
    print(f"{Colors.RED}[ERROR]{Colors.NC} {msg}")

def log_step(msg: str) -> None:
    print(f"{Colors.BLUE}[STEP]{Colors.NC} {msg}")

def log_pass(msg: str) -> None:
    print(f"{Colors.GREEN}[PASS]{Colors.NC} {msg}")

def log_warning(msg: str) -> None:
    print(f"{Colors.YELLOW}[WARN]{Colors.NC} {msg}")


class P2PFixInstaller:
    """Manages installation of Wi-Fi P2P fixes."""
    
    # Patch configurations
    PATCH_FILES = [
        {
            'source': 'patches/wifi_p2p/wifi_configs/wpa_supplicant_overlay.conf',
            'target': '/system/etc/wifi/wpa_supplicant_overlay.conf',
            'description': 'Wi-Fi overlay configuration'
        },
        {
            'source': 'patches/wifi_p2p/wifi_configs/p2p_supplicant_overlay.conf',
            'target': '/system/etc/wifi/p2p_supplicant_overlay.conf',
            'description': 'P2P-specific configuration'
        },
    ]
    
    def __init__(self, project_root: Path, device_serial: Optional[str] = None):
        self.project_root = project_root
        self.device_serial = device_serial
        self.timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        self.backup_dir = project_root / 'backups' / f'p2p_install_{self.timestamp}'
        self.rollback_info: Dict = {}
        
    def check_adb(self) -> bool:
        """Check if ADB is available and device is connected."""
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
            
            for line in lines[1:]:  # Skip header
                if 'device' in line and 'offline' not in line:
                    serial = line.split()[0]
                    if self.device_serial is None or self.device_serial == serial:
                        log_info(f"Device connected: {serial}")
                        return True
            
            log_error("No device found")
            return False
        except FileNotFoundError:
            log_error("ADB not found. Please install Android SDK Platform Tools.")
            return False
    
    def enable_root(self) -> bool:
        """Enable ADB root access."""
        try:
            result = subprocess.run(
                ['adb', 'root'],
                capture_output=True,
                text=True
            )
            log_info("Root access enabled")
            return True
        except Exception as e:
            log_warn(f"Could not enable root: {e}")
            return False
    
    def remount_system(self) -> bool:
        """Remount /system as read-write."""
        try:
            dev_arg = ['-s', self.device_serial] if self.device_serial else []
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', 'mount -o remount,rw /system'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                log_pass("System partition remounted as read-write")
                return True
            else:
                log_warn("Could not remount system as read-write")
                return False
        except Exception as e:
            log_error(f"Remount failed: {e}")
            return False
    
    def create_backup(self) -> bool:
        """Create backup of existing patch files."""
        log_step("Creating pre-installation backup...")
        
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        dev_arg = ['-s', self.device_serial] if self.device_serial else []
        backup_manifest = {'timestamp': self.timestamp, 'files': []}
        
        for patch in self.PATCH_FILES:
            remote_path = patch['target']
            local_filename = Path(remote_path).name
            
            try:
                # Check if file exists
                result = subprocess.run(
                    ['adb'] + dev_arg + ['shell', f'test -f {remote_path}'],
                    capture_output=True
                )
                
                if result.returncode != 0:
                    log_warn(f"File not found: {remote_path}")
                    continue
                
                # Pull existing file
                backup_path = self.backup_dir / local_filename
                result = subprocess.run(
                    ['adb'] + dev_arg + ['pull', remote_path, str(backup_path)],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode != 0:
                    log_warn(f"Could not pull {remote_path}")
                    continue
                
                # Calculate hash
                with open(backup_path, 'rb') as f:
                    file_hash = hashlib.sha256(f.read()).hexdigest()
                
                # Get metadata
                perms_result = subprocess.run(
                    ['adb'] + dev_arg + ['shell', f"stat -c '%a' {remote_path} 2>/dev/null || stat -f '%Lp' {remote_path} 2>/dev/null"],
                    capture_output=True,
                    text=True
                )
                
                perms = perms_result.stdout.strip() if perms_result.returncode == 0 else '644'
                
                backup_entry = {
                    'remote_path': remote_path,
                    'local_filename': local_filename,
                    'hash_sha256': file_hash,
                    'permissions': perms
                }
                
                backup_manifest['files'].append(backup_entry)
                log_pass(f"Backed up: {local_filename}")
                
            except Exception as e:
                log_warn(f"Backup error for {remote_path}: {e}")
        
        # Save backup manifest
        manifest_path = self.backup_dir / 'manifest.json'
        with open(manifest_path, 'w') as f:
            json.dump(backup_manifest, f, indent=2)
        
        self.rollback_info = backup_manifest
        log_info(f"Backup complete: {len(backup_manifest['files'])} files")
        return True
    
    def verify_patch_file(self, local_path: Path) -> Tuple[bool, str]:
        """Verify patch file is valid."""
        if not local_path.exists():
            return False, f"Patch file not found: {local_path}"
        
        # Check for CRLF
        with open(local_path, 'rb') as f:
            content = f.read()
        
        if b'\r\n' in content:
            return False, f"CRLF line endings found in {local_path}"
        
        # Basic content check
        if local_path.suffix == '.conf':
            with open(local_path, 'r') as f:
                text = f.read()
            if not text.strip():
                return False, f"Empty configuration file: {local_path}"
        
        return True, "OK"
    
    def push_patch(self, patch: Dict) -> bool:
        """Push a patch file to the device."""
        source_path = self.project_root / patch['source']
        target_path = patch['target']
        
        # Verify source exists
        if not source_path.exists():
            log_error(f"Source file not found: {source_path}")
            return False
        
        # Verify patch content
        valid, msg = self.verify_patch_file(source_path)
        if not valid:
            log_error(msg)
            return False
        
        dev_arg = ['-s', self.device_serial] if self.device_serial else []
        
        try:
            # Push file
            result = subprocess.run(
                ['adb'] + dev_arg + ['push', str(source_path), '/data/local/tmp/'],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                log_error(f"Push failed: {result.stderr}")
                return False
            
            # Remount and copy to system
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', f'cp /data/local/tmp/{source_path.name} {target_path}'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode != 0:
                log_error(f"Copy failed: {result.stderr}")
                return False
            
            # Set permissions
            subprocess.run(
                ['adb'] + dev_arg + ['shell', f'chmod 644 {target_path}'],
                capture_output=True
            )
            
            log_pass(f"Pushed: {patch['description']}")
            return True
            
        except Exception as e:
            log_error(f"Push error: {e}")
            return False
    
    def rollback(self) -> bool:
        """Rollback changes using backup."""
        log_step("Initiating rollback...")
        
        if not self.rollback_info.get('files'):
            log_warn("No backup to rollback to")
            return True
        
        dev_arg = ['-s', self.device_serial] if self.device_serial else []
        
        for backup_file in self.rollback_info['files']:
            backup_path = self.backup_dir / backup_file['local_filename']
            target_path = backup_file['remote_path']
            
            if not backup_path.exists():
                log_warn(f"Backup missing for {target_path}")
                continue
            
            try:
                # Push backup
                subprocess.run(
                    ['adb'] + dev_arg + ['push', str(backup_path), '/data/local/tmp/'],
                    capture_output=True,
                    check=True
                )
                
                # Restore
                subprocess.run(
                    ['adb'] + dev_arg + ['shell', f'cp /data/local/tmp/{backup_path.name} {target_path}'],
                    capture_output=True,
                    check=True
                )
                
                # Restore permissions
                perms = backup_file.get('permissions', '644')
                subprocess.run(
                    ['adb'] + dev_arg + ['shell', f'chmod {perms} {target_path}'],
                    capture_output=True
                )
                
                log_info(f"Restored: {backup_path.name}")
                
            except Exception as e:
                log_error(f"Rollback failed for {target_path}: {e}")
                return False
        
        log_pass("Rollback complete")
        return True
    
    def check_wifi_status(self) -> Tuple[bool, str]:
        """Check Wi-Fi interface status after installation."""
        dev_arg = ['-s', self.device_serial] if self.device_serial else []
        
        try:
            # Check if wpa_supplicant is running
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', 'ps | grep wpa_supplicant'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0 and result.stdout.strip():
                return True, "wpa_supplicant is running"
            
            # Try to start it
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', 'svc wifi disable && sleep 1 && svc wifi enable'],
                capture_output=True,
                text=True,
                timeout=15
            )
            
            time.sleep(3)
            
            # Check again
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', 'dumpsys wifi | grep "Wi-Fi is"'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                return True, result.stdout.strip()
            
            return False, "Wi-Fi status unknown"
            
        except subprocess.TimeoutExpired:
            return False, "Wi-Fi check timed out"
        except Exception as e:
            return False, str(e)
    
    def install_patches(self) -> bool:
        """Install all patch files."""
        log_step("Installing patches...")
        
        success = True
        for patch in self.PATCH_FILES:
            if not self.push_patch(patch):
                success = False
        
        return success
    
    def run(self, auto_rollback: bool = True) -> bool:
        """Run the complete installation process."""
        print()
        print("=" * 60)
        print("  P2P FIX INSTALLATION TOOL")
        print("  Samsung Galaxy Tab E (SM-T113NU)")
        print("=" * 60)
        print()
        
        # Check device
        if not self.check_adb():
            return False
        
        # Enable root
        self.enable_root()
        
        # Create backup
        if not self.create_backup():
            log_error("Backup failed - aborting installation")
            return False
        
        # Remount system
        if not self.remount_system():
            log_warn("Could not remount system - may not need to")
        
        # Install patches
        if not self.install_patches():
            log_error("Patch installation failed")
            if auto_rollback:
                self.rollback()
            return False
        
        # Health check
        log_step("Running health check...")
        success, message = self.check_wifi_status()
        
        if success:
            log_pass(f"Wi-Fi status: {message}")
        else:
            log_warn(f"Wi-Fi check result: {message}")
            if auto_rollback:
                log_warn("Automatic rollback triggered")
                self.rollback()
                return False
        
        print()
        print("=" * 60)
        if success:
            log_info("INSTALLATION COMPLETE!")
            log_info(f"Backup location: {self.backup_dir}")
        else:
            log_error("INSTALLATION FAILED")
            if auto_rollback:
                log_info("Changes have been rolled back")
        print("=" * 60)
        
        return success


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Install Wi-Fi P2P fixes for Samsung Galaxy Tab E',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s                          # Install with auto-rollback
  %(prog)s --no-rollback            # Install without rollback on failure
  %(prog)s --device SERIAL          # Install on specific device
        '''
    )
    
    parser.add_argument(
        '--device', '-d',
        help='Device serial number'
    )
    
    parser.add_argument(
        '--no-rollback',
        action='store_true',
        help='Disable automatic rollback on failure'
    )
    
    args = parser.parse_args()
    
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    
    installer = P2PFixInstaller(
        project_root=project_root,
        device_serial=args.device
    )
    
    success = installer.run(auto_rollback=not args.no_rollback)
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())