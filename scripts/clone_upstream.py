#!/usr/bin/env python3
"""
Clone LineageOS 14.1 upstream device tree
Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
Part of the Clean Code modular architecture
"""

import os
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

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


class UpstreamCloner:
    """Clones LineageOS device tree."""
    
    REPOSITORIES = [
        {
            'name': 'android_device_samsung_goyavewifi',
            'url': 'https://github.com/LineageOS/android_device_samsung_goyavewifi.git',
            'branch': 'cm-14.1',
        },
        {
            'name': 'android_vendor_samsung_goyavewifi',
            'url': 'https://github.com/LineageOS/android_vendor_samsung_goyavewifi.git',
            'branch': 'cm-14.1',
        },
        {
            'name': 'kernel_sprd',
            'url': 'https://github.com/LineageOS/kernel_sprd.git',
            'branch': 'cm-14.1',
        },
    ]
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
    
    def check_git(self) -> bool:
        """Check if git is available."""
        try:
            subprocess.run(['git', '--version'], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def clone_repo(self, repo: dict) -> bool:
        """Clone a single repository."""
        name = repo['name']
        url = repo['url']
        branch = repo['branch']
        repo_dir = self.output_dir / name
        
        log_step(f"Cloning {name}...")
        
        if repo_dir.exists():
            log_info(f"Repository already exists: {repo_dir}")
            return True
        
        try:
            subprocess.run([
                'git', 'clone',
                '--depth', '1',
                '--branch', branch,
                url,
                str(repo_dir)
            ], check=True)
            
            log_info(f"Cloned: {name}")
            return True
        except subprocess.CalledProcessError as e:
            log_error(f"Failed to clone {name}: {e}")
            return False
    
    def run(self) -> bool:
        """Clone all repositories."""
        log_step("Initializing upstream tree clone...")
        
        if not self.check_git():
            log_error("Git not found. Please install git.")
            return False
        
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        success = True
        for repo in self.REPOSITORIES:
            if not self.clone_repo(repo):
                success = False
        
        return success


def main() -> int:
    """Main entry point."""
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    output_dir = project_root / 'logs' / 'upstream_tree'
    
    print("=" * 50)
    print("  CLONE UPSTREAM TREE")
    print("  Samsung Galaxy Tab E (SM-T113NU)")
    print("=" * 50)
    print("")
    
    cloner = UpstreamCloner(output_dir)
    success = cloner.run()
    
    print("")
    print("=" * 50)
    if success:
        log_info("Upstream tree cloned successfully!")
        log_info(f"Location: {output_dir}")
    else:
        log_error("Some repositories failed to clone")
    print("=" * 50)
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())