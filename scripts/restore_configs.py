#!/usr/bin/env python3
"""
Configuration Restore Tool
Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
Part of the P2P Management Toolkit

This script restores configurations from backup with:
- Version selection
- SHA-256 hash verification
- Selective file restoration
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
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


class ConfigurationRestore:
    """Manages restoration of tablet configurations."""
    
    def __init__(self, project_root: Path, device_serial: Optional[str] = None):
        self.project_root = project_root
        self.device_serial = device_serial
    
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
    
    def list_backups(self) -> List[Path]:
        """List all available backups."""
        backups_dir = self.project_root / 'backups'
        if not backups_dir.exists():
            return []
        
        backup_dirs = sorted(backups_dir.glob('p2p_*'), reverse=True)
        return backup_dirs
    
    def load_manifest(self, backup_dir: Path) -> Optional[Dict]:
        """Load manifest from backup directory."""
        manifest_path = backup_dir / 'manifest.json'
        if not manifest_path.exists():
            return None
        
        try:
            with open(manifest_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            log_error(f"Failed to load manifest: {e}")
            return None
    
    def print_backup_info(self, backup_dir: Path) -> None:
        """Print information about a backup."""
        manifest = self.load_manifest(backup_dir)
        if not manifest:
            print(f"  {backup_dir.name} (no manifest)")
            return
        
        timestamp = manifest.get('timestamp', 'unknown')
        tag = manifest.get('tag', 'auto')
        device = manifest.get('device', 'unknown')
        file_count = len(manifest.get('files', []))
        
        print(f"  {backup_dir.name}")
        print(f"    Timestamp: {timestamp}")
        print(f"    Tag: {tag}")
        print(f"    Device: {device}")
        print(f"    Files: {file_count}")
    
    def verify_backup_integrity(self, backup_dir: Path) -> bool:
        """Verify backup integrity."""
        manifest = self.load_manifest(backup_dir)
        if not manifest:
            return False
        
        log_step("Verifying backup integrity...")
        all_valid = True
        
        for file_info in manifest.get('files', []):
            local_path = backup_dir / file_info['local_filename']
            
            if not local_path.exists():
                log_error(f"Missing file: {file_info['local_filename']}")
                all_valid = False
                continue
            
            # Calculate hash
            with open(local_path, 'rb') as f:
                current_hash = hashlib.sha256(f.read()).hexdigest()
            
            expected_hash = file_info.get('hash_sha256', '')
            
            if current_hash != expected_hash:
                log_error(f"Hash mismatch: {file_info['local_filename']}")
                all_valid = False
            else:
                log_pass(f"Verified: {file_info['local_filename']}")
        
        return all_valid
    
    def restore_file(self, backup_dir: Path, file_info: Dict) -> bool:
        """Restore a single file to the device."""
        local_path = backup_dir / file_info['local_filename']
        remote_path = file_info['remote_path']
        
        if not local_path.exists():
            log_error(f"Backup file not found: {local_path}")
            return False
        
        dev_arg = ['-s', self.device_serial] if self.device_serial else []
        
        try:
            # Push file
            result = subprocess.run(
                ['adb'] + dev_arg + ['push', str(local_path), '/data/local/tmp/'],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                log_error(f"Push failed: {result.stderr}")
                return False
            
            # Set permissions if specified
            perms = file_info.get('permissions', '644')
            
            # Restore to target location ( remount if needed)
            cmd = f'cp /data/local/tmp/{local_path.name} {remote_path} && chmod {perms} {remote_path}'
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', cmd],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode != 0:
                log_error(f"Restore failed: {result.stderr}")
                return False
            
            log_pass(f"Restored: {remote_path}")
            return True
            
        except Exception as e:
            log_error(f"Restore error: {e}")
            return False
    
    def restore_all(self, backup_dir: Path) -> bool:
        """Restore all files from backup."""
        manifest = self.load_manifest(backup_dir)
        if not manifest:
            log_error("No manifest found")
            return False
        
        files = manifest.get('files', [])
        if not files:
            log_warn("No files to restore")
            return True
        
        dev_arg = ['-s', self.device_serial] if self.device_serial else []
        
        # Enable root
        self.enable_root()
        
        # Remount system as read-write
        result = subprocess.run(
            ['adb'] + dev_arg + ['shell', 'mount -o remount,rw /system'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        success = True
        for file_info in files:
            if not self.restore_file(backup_dir, file_info):
                success = False
        
        return success
    
    def restore_selective(self, backup_dir: Path, filenames: List[str]) -> bool:
        """Restore only selected files."""
        manifest = self.load_manifest(backup_dir)
        if not manifest:
            log_error("No manifest found")
            return False
        
        files = manifest.get('files', [])
        selected = [f for f in files if f['local_filename'] in filenames]
        
        if not selected:
            log_error("No matching files found in backup")
            return False
        
        dev_arg = ['-s', self.device_serial] if self.device_serial else []
        
        # Enable root
        self.enable_root()
        
        # Remount system as read-write
        result = subprocess.run(
            ['adb'] + dev_arg + ['shell', 'mount -o remount,rw /system'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        success = True
        for file_info in selected:
            if not self.restore_file(backup_dir, file_info):
                success = False
        
        return success
    
    def list_files_in_backup(self, backup_dir: Path) -> None:
        """List all files in a backup."""
        manifest = self.load_manifest(backup_dir)
        if not manifest:
            print("  No manifest found")
            return
        
        files = manifest.get('files', [])
        if not files:
            print("  No files in backup")
            return
        
        print(f"\n  Files in backup:")
        for f in files:
            remote = f['remote_path']
            local = f['local_filename']
            desc = f.get('description', '')
            print(f"    - {local}")
            print(f"      Remote: {remote}")
            if desc:
                print(f"      Description: {desc}")
    
    def run(self, backup_index: int = 0, selective_files: Optional[List[str]] = None) -> bool:
        """Run the restore process."""
        print()
        print("=" * 60)
        print("  CONFIGURATION RESTORE TOOL")
        print("  Samsung Galaxy Tab E (SM-T113NU)")
        print("=" * 60)
        print()
        
        # Check device
        if not self.check_adb():
            return False
        
        # List backups
        backups = self.list_backups()
        if not backups:
            log_error("No backups found")
            return False
        
        print(f"\nAvailable backups ({len(backups)}):")
        for i, backup in enumerate(backups):
            marker = " <-- SELECTED" if i == backup_index else ""
            self.print_backup_info(backup)
            print()
        
        if backup_index >= len(backups):
            log_error(f"Invalid backup index: {backup_index}")
            return False
        
        backup_dir = backups[backup_index]
        
        # Verify integrity
        if not self.verify_backup_integrity(backup_dir):
            log_error("Backup integrity check failed")
            response = input("Continue anyway? [y/N] ")
            if response.lower() != 'y':
                return False
        
        # List files if no selective restore
        if selective_files:
            self.list_files_in_backup(backup_dir)
            print(f"\nRestoring files: {selective_files}")
            success = self.restore_selective(backup_dir, selective_files)
        else:
            self.list_files_in_backup(backup_dir)
            response = input("\nProceed with full restore? [y/N] ")
            if response.lower() != 'y':
                return False
            success = self.restore_all(backup_dir)
        
        print()
        print("=" * 60)
        if success:
            log_pass("RESTORE COMPLETE!")
            log_info(f"Restored from: {backup_dir}")
        else:
            log_error("RESTORE FAILED")
        print("=" * 60)
        
        return success


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Restore configurations from backup',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s                          # List backups, restore last
  %(prog)s --index 1                # Restore specific backup
  %(prog)s --files wpa_supplicant.conf p2p_supplicant_overlay.conf  # Selective restore
        '''
    )
    
    parser.add_argument(
        '--index', '-i',
        type=int,
        default=0,
        help='Backup index to restore (default: 0 = latest)'
    )
    
    parser.add_argument(
        '--device', '-d',
        help='Device serial number'
    )
    
    parser.add_argument(
        '--files', '-f',
        nargs='+',
        help='Specific files to restore (space separated)'
    )
    
    parser.add_argument(
        '--list', '-l',
        action='store_true',
        help='List available backups'
    )
    
    args = parser.parse_args()
    
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    
    restore = ConfigurationRestore(
        project_root=project_root,
        device_serial=args.device
    )
    
    if args.list:
        backups = restore.list_backups()
        for i, backup in enumerate(backups):
            marker = " (latest)" if i == args.index else ""
            print(f"{i}: {backup.name}{marker}")
        return 0 if backups else 1
    
    success = restore.run(backup_index=args.index, selective_files=args.files)
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())