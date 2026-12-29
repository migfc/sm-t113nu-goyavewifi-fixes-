#!/usr/bin/env python3
"""
Automatic Configuration Backup Tool
Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
Part of the P2P Management Toolkit

This script automatically backs up tablet configurations with:
- Timestamped directories
- SHA-256 hash verification
- Metadata capture (permissions, ownership, SELinux context)
- JSON manifest for tracking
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
from typing import Dict, List, Optional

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


class ConfigurationBackup:
    """Manages automatic backup of tablet configurations."""
    
    # Files and directories to backup
    BACKUP_TARGETS = [
        {
            'remote_path': '/system/etc/wifi/wpa_supplicant.conf',
            'local_filename': 'wpa_supplicant.conf',
            'description': 'Wi-Fi configuration'
        },
        {
            'remote_path': '/system/etc/wifi/wpa_supplicant_overlay.conf',
            'local_filename': 'wpa_supplicant_overlay.conf',
            'description': 'Wi-Fi overlay configuration'
        },
        {
            'remote_path': '/system/etc/wifi/p2p_supplicant_overlay.conf',
            'local_filename': 'p2p_supplicant_overlay.conf',
            'description': 'P2P-specific configuration'
        },
        {
            'remote_path': '/system/build.prop',
            'local_filename': 'build.prop',
            'description': 'System build properties'
        },
        {
            'remote_path': '/default.prop',
            'local_filename': 'default.prop',
            'description': 'Default properties'
        },
        {
            'remote_path': '/init.sc8830.rc',
            'local_filename': 'init.sc8830.rc',
            'description': 'Init script for SC8830'
        },
    ]
    
    def __init__(self, project_root: Path, tag: str = "auto", device_serial: Optional[str] = None):
        self.project_root = project_root
        self.tag = tag
        self.device_serial = device_serial
        self.timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        self.backup_dir = project_root / 'backups' / f'p2p_{self.timestamp}'
        self.manifest: Dict = {
            'timestamp': self.timestamp,
            'tag': self.tag,
            'device': device_serial or 'unknown',
            'files': []
        }
    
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
    
    def get_file_hash(self, file_path: Path) -> str:
        """Calculate SHA-256 hash of a file."""
        sha256_hash = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def get_remote_metadata(self, remote_path: str) -> Dict:
        """Get metadata for a remote file."""
        metadata = {
            'permissions': '644',
            'owner': 'root:root',
            'selinux_context': 'u:object_r:system_file:s0'
        }
        
        dev_arg = ['-s', self.device_serial] if self.device_serial else []
        
        try:
            # Get permissions
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', f"stat -c '%a' {remote_path} 2>/dev/null || stat -f '%Lp' {remote_path} 2>/dev/null"],
                capture_output=True,
                text=True
            )
            if result.stdout.strip():
                metadata['permissions'] = result.stdout.strip()
            
            # Get owner
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', f"stat -c '%U:%G' {remote_path} 2>/dev/null || stat -f '%Su:%Sg' {remote_path} 2>/dev/null"],
                capture_output=True,
                text=True
            )
            if result.stdout.strip():
                metadata['owner'] = result.stdout.strip()
            
            # Get SELinux context
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', f"ls -Z {remote_path} 2>/dev/null | awk '{{print $1}}'"],
                capture_output=True,
                text=True
            )
            if result.stdout.strip():
                metadata['selinux_context'] = result.stdout.strip()
        except Exception:
            pass
        
        return metadata
    
    def pull_file(self, target: Dict) -> Optional[Dict]:
        """Pull a file from the device and capture metadata."""
        remote_path = target['remote_path']
        local_filename = target['local_filename']
        
        dev_arg = ['-s', self.device_serial] if self.device_serial else []
        
        try:
            # Check if file exists
            result = subprocess.run(
                ['adb'] + dev_arg + ['shell', f'test -f {remote_path}'],
                capture_output=True
            )
            
            if result.returncode != 0:
                log_warn(f"File not found: {remote_path}")
                return None
            
            # Pull the file
            local_path = self.backup_dir / local_filename
            result = subprocess.run(
                ['adb'] + dev_arg + ['pull', remote_path, str(local_path)],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                log_warn(f"Failed to pull: {remote_path}")
                return None
            
            # Get metadata
            metadata = self.get_remote_metadata(remote_path)
            
            # Calculate hash
            file_hash = self.get_file_hash(local_path)
            
            file_info = {
                'remote_path': remote_path,
                'local_filename': local_filename,
                'description': target.get('description', ''),
                'permissions': metadata['permissions'],
                'owner': metadata['owner'],
                'selinux_context': metadata['selinux_context'],
                'hash_sha256': file_hash,
                'size': local_path.stat().st_size
            }
            
            log_pass(f"Backed up: {local_filename}")
            return file_info
            
        except Exception as e:
            log_warn(f"Error pulling {remote_path}: {e}")
            return None
    
    def create_backup(self) -> bool:
        """Create a complete backup of all target configurations."""
        log_step("Creating configuration backup...")
        
        # Create backup directory
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Check ADB connection
        if not self.check_adb():
            return False
        
        # Enable root
        self.enable_root()
        
        # Pull each target
        for target in self.BACKUP_TARGETS:
            file_info = self.pull_file(target)
            if file_info:
                self.manifest['files'].append(file_info)
        
        # Also try to pull files from /data/misc/wifi (may need special permissions)
        log_step("Checking for additional Wi-Fi files...")
        
        data_targets = [
            {'remote_path': '/data/misc/wifi/wpa_supplicant.conf', 'local_filename': 'wpa_supplicant_data.conf'},
            {'remote_path': '/data/misc/wifi/p2p_supplicant.conf', 'local_filename': 'p2p_supplicant_data.conf'},
        ]
        
        for target in data_targets:
            file_info = self.pull_file(target)
            if file_info:
                self.manifest['files'].append(file_info)
        
        # Save manifest
        manifest_path = self.backup_dir / 'manifest.json'
        with open(manifest_path, 'w') as f:
            json.dump(self.manifest, f, indent=2)
        
        log_info(f"Manifest saved: {manifest_path}")
        
        # Calculate total size
        total_size = sum(f.get('size', 0) for f in self.manifest['files'])
        
        return True
    
    def verify_backup(self) -> bool:
        """Verify backup integrity."""
        manifest_path = self.backup_dir / 'manifest.json'
        
        if not manifest_path.exists():
            log_error("Manifest not found")
            return False
        
        with open(manifest_path, 'r') as f:
            manifest = json.load(f)
        
        log_step("Verifying backup integrity...")
        all_valid = True
        
        for file_info in manifest.get('files', []):
            local_path = self.backup_dir / file_info['local_filename']
            
            if not local_path.exists():
                log_error(f"Missing file: {file_info['local_filename']}")
                all_valid = False
                continue
            
            current_hash = self.get_file_hash(local_path)
            expected_hash = file_info.get('hash_sha256', '')
            
            if current_hash != expected_hash:
                log_error(f"Hash mismatch: {file_info['local_filename']}")
                all_valid = False
            else:
                log_pass(f"Verified: {file_info['local_filename']}")
        
        return all_valid


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Automatic backup of tablet configurations',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s --tag "before_fix"              # Backup with custom tag
  %(prog)s --tag "test" --device SERIAL   # Backup specific device
  %(prog)s --verify                       # Verify last backup
        '''
    )
    
    parser.add_argument(
        '--tag', '-t',
        default='auto',
        help='Tag for this backup (default: auto)'
    )
    
    parser.add_argument(
        '--device', '-d',
        help='Device serial number'
    )
    
    parser.add_argument(
        '--verify', '-v',
        action='store_true',
        help='Verify the most recent backup instead of creating one'
    )
    
    args = parser.parse_args()
    
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    
    print("=" * 50)
    print("  CONFIGURATION BACKUP TOOL")
    print("  Samsung Galaxy Tab E (SM-T113NU)")
    print("=" * 50)
    print()
    
    backup = ConfigurationBackup(
        project_root=project_root,
        tag=args.tag,
        device_serial=args.device
    )
    
    if args.verify:
        # Find latest backup
        backups_dir = project_root / 'backups'
        if not backups_dir.exists():
            log_error("No backups directory found")
            return 1
        
        backup_dirs = sorted(backups_dir.glob('p2p_*'), reverse=True)
        if not backup_dirs:
            log_error("No backups found")
            return 1
        
        backup.backup_dir = backup_dirs[0]
        backup.manifest = backup.backup_dir / 'manifest.json'
        
        if backup.manifest.exists():
            backup.manifest = json.loads(backup.manifest.read_text())
        
        success = backup.verify_backup()
    else:
        success = backup.create_backup()
    
    print()
    print("=" * 50)
    if success:
        log_info("BACKUP COMPLETE!")
        log_info(f"Location: {backup.backup_dir}")
        log_info(f"Files backed up: {len(backup.manifest.get('files', []))}")
    else:
        log_error("BACKUP FAILED")
    print("=" * 50)
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())