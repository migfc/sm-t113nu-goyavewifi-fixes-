#!/usr/bin/env python3
"""
Analyze differences between tablet config and upstream device tree
Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
Part of the Clean Code modular architecture
"""

import difflib
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Colors for terminal output
class Colors:
    RED = '\033[0;31m' if sys.stdout.isatty() else ''
    GREEN = '\033[0;32m' if sys.stdout.isatty() else ''
    YELLOW = '\033[1;33m' if sys.stdout.isatty() else ''
    BLUE = '\033[0;34m' if sys.stdout.isatty() else ''
    NC = '\033[0m' if sys.stdout.isatty() else ''

# Mark YELLOW as used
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

def log_fail(msg: str) -> None:
    print(f"{Colors.RED}[FAIL]{Colors.NC} {msg}")


class DiffAnalyzer:
    """Analyzes differences between tablet and upstream configurations."""
    
    # Patterns to ignore (noise)
    IGNORE_PATTERNS = [
        r'^#.*timestamp.*$',
        r'^#.*generated.*$',
        r'^#.*build.*$',
        r'^setprop.*ro\.build\.',
        r'^[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}',  # MAC addresses
        r'^#.*mac.*$',
    ]
    
    # Files to analyze
    CONFIG_FILES = [
        'wpa_supplicant.conf',
        'wpa_supplicant_overlay.conf',
        'p2p_supplicant_overlay.conf',
        'build.prop',
        'default.prop',
    ]
    
    # RC files to analyze
    RC_FILES = [
        'init.rc',
        'init.sc8830.rc',
        'init.goldfish.rc',
        'init.trustzone.rc',
    ]
    
    def __init__(self, tablet_dir: Path, upstream_dir: Path, output_dir: Path):
        self.tablet_dir = tablet_dir
        self.upstream_dir = upstream_dir
        self.output_dir = output_dir
        self.diff_report: List[str] = []
    
    def find_upstream_files(self) -> Dict[str, Path]:
        """Find equivalent files in upstream tree."""
        files = {}
        
        for config_file in self.CONFIG_FILES:
            # Search in common locations
            search_paths = [
                self.upstream_dir / 'android_device_samsung_goyavewifi' / 'common',
                self.upstream_dir / 'android_device_samsung_goyavewifi',
                self.upstream_dir / 'android_vendor_samsung_goyavewifi' / 'common',
                self.upstream_dir / 'android_vendor_samsung_goyavewifi',
            ]
            
            for search_path in search_paths:
                found = list(search_path.rglob(config_file))
                if found:
                    files[config_file] = found[0]
                    break
        
        # Find RC files
        for rc_file in self.RC_FILES:
            search_paths = [
                self.upstream_dir / 'android_device_samsung_goyavewifi',
                self.upstream_dir / 'android_device_samsung_goyavewifi' / 'rootdir',
            ]
            
            for search_path in search_paths:
                if search_path.exists():
                    found = list(search_path.rglob(rc_file))
                    if found:
                        files[rc_file] = found[0]
                        break
        
        return files
    
    def should_ignore_line(self, line: str) -> bool:
        """Check if a line should be ignored in diff."""
        for pattern in self.IGNORE_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                return True
        return False
    
    def normalize_lines(self, lines: List[str]) -> List[str]:
        """Remove lines that should be ignored."""
        return [line for line in lines if not self.should_ignore_line(line)]
    
    def read_file(self, path: Path) -> List[str]:
        """Read file content, return empty list if not found."""
        if not path.exists():
            return []
        
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.readlines()
        except Exception as e:
            log_warn(f"Could not read {path}: {e}")
            return []
    
    def generate_diff(self, upstream_file: Path, tablet_file: Path) -> Optional[str]:
        """Generate unified diff between two files."""
        upstream_lines = self.normalize_lines(self.read_file(upstream_file))
        tablet_lines = self.normalize_lines(self.read_file(tablet_file))
        
        if not upstream_lines and not tablet_lines:
            return None
        
        if tablet_lines == upstream_lines:
            return None
        
        diff = list(difflib.unified_diff(
            upstream_lines,
            tablet_lines,
            fromfile=str(upstream_file),
            tofile=str(tablet_file),
            lineterm=''
        ))
        
        return ''.join(diff) if diff else None
    
    def count_meaningful_changes(self, diff: str) -> int:
        """Count meaningful changes (ignoring noise)."""
        count = 0
        for line in diff.split('\n'):
            if line.startswith(('+', '-')) and not self.should_ignore_line(line):
                count += 1
        return count
    
    def analyze_configs(self) -> Dict[str, str]:
        """Analyze configuration files and return diffs."""
        diffs = {}
        upstream_files = self.find_upstream_files()
        
        log_step("Analyzing configuration files...")
        
        for config_file in self.CONFIG_FILES:
            tablet_file = self.tablet_dir / 'system' / 'etc' / 'wifi' / config_file
            if not tablet_file.exists():
                tablet_file = self.tablet_dir / config_file
            
            if not tablet_file.exists():
                log_warn(f"Tablet file not found: {config_file}")
                continue
            
            upstream_file = upstream_files.get(config_file)
            
            if not upstream_file:
                log_warn(f"No upstream file found for: {config_file}")
                # Create as new file
                diffs[config_file] = f"# NEW FILE - {config_file}\n"
                continue
            
            diff = self.generate_diff(upstream_file, tablet_file)
            
            if diff:
                meaningful_changes = self.count_meaningful_changes(diff)
                if meaningful_changes > 0:
                    diffs[config_file] = diff
                    log_info(f"Changes in {config_file}: {meaningful_changes} lines")
                else:
                    log_pass(f"No meaningful changes in {config_file}")
            else:
                log_pass(f"Identical: {config_file}")
        
        return diffs
    
    def analyze_prop_files(self) -> Dict[str, str]:
        """Analyze property files."""
        diffs = {}
        
        log_step("Analyzing property files...")
        
        # build.prop
        tablet_build = self.tablet_dir / 'system' / 'build.prop'
        if tablet_build.exists():
            # Create a minimal upstream build.prop for comparison
            upstream_build = self.upstream_dir / 'build.prop.test'
            upstream_build.touch()
            
            diff = self.generate_diff(upstream_build, tablet_build)
            if diff:
                meaningful_changes = self.count_meaningful_changes(diff)
                if meaningful_changes > 0:
                    diffs['build.prop'] = diff
                    log_info(f"build.prop: {meaningful_changes} changes")
                else:
                    log_pass("build.prop: no meaningful changes")
        
        return diffs
    
    def generate_report(self, diffs: Dict[str, str]) -> str:
        """Generate markdown report of differences."""
        report = []
        report.append("# Diff Analysis Report")
        report.append("")
        report.append("## Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)")
        report.append(f"Date: {self._get_date()}")
        report.append("")
        report.append("## Summary")
        report.append("")
        report.append(f"- Files analyzed: {len(diffs)}")
        report.append(f"- Files with changes: {sum(1 for d in diffs.values() if d)}")
        report.append("")
        
        if diffs:
            report.append("## Files with Changes")
            report.append("")
            
            for filename, diff in diffs.items():
                if diff:
                    report.append(f"### {filename}")
                    report.append("")
                    report.append("```diff")
                    report.append(diff)
                    report.append("```")
                    report.append("")
        
        report.append("## Recommendations")
        report.append("")
        
        if diffs:
            report.append("1. Review each diff carefully")
            report.append("2. Test patches on a clean installation")
            report.append("3. Document the reasoning for each change")
            report.append("4. Create backup before applying patches")
        else:
            report.append("No significant differences found.")
        
        report.append("")
        report.append("---")
        report.append("*Generated by analyze_diff.py*")
        
        return '\n'.join(report)
    
    def _get_date(self) -> str:
        """Get current date string."""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    def run(self) -> bool:
        """Run full analysis and save report."""
        log_step("Starting diff analysis...")
        
        if not self.tablet_dir.exists():
            log_error(f"Tablet dump directory not found: {self.tablet_dir}")
            return False
        
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Analyze configs
        config_diffs = self.analyze_configs()
        
        # Analyze props
        prop_diffs = self.analyze_prop_files()
        
        # Combine all diffs
        all_diffs = {**config_diffs, **prop_diffs}
        
        # Generate report
        report = self.generate_report(all_diffs)
        
        # Save report
        report_path = self.output_dir / 'diff_report.md'
        with open(report_path, 'w') as f:
            f.write(report)
        
        log_info(f"Report saved: {report_path}")
        
        # Save individual patches
        patches_dir = self.output_dir.parent.parent / 'patches' / 'recovered_fixes'
        patches_dir.mkdir(parents=True, exist_ok=True)
        
        for filename, diff in all_diffs.items():
            if diff:
                if filename.endswith('.conf'):
                    patch_file = patches_dir / f"{filename}.patch"
                    # Convert to patch format
                    with open(patch_file, 'w') as f:
                        f.write(diff)
                    log_info(f"Patch saved: {patch_file}")
        
        print("")
        log_step("Analysis complete!")
        print("")
        log_info(f"Report: {report_path}")
        
        return True


def main() -> int:
    """Main entry point."""
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    tablet_dir = project_root / 'logs' / 'tablet_dump'
    upstream_dir = project_root / 'logs' / 'upstream_tree'
    output_dir = project_root / 'logs'
    
    print("=" * 50)
    print("  DIFF ANALYSIS")
    print("  Samsung Galaxy Tab E (SM-T113NU)")
    print("=" * 50)
    print("")
    
    # Check if tablet dump exists
    if not tablet_dir.exists():
        log_error("Tablet dump not found!")
        log_info("Run: ./scripts/extract_current_state.sh")
        return 1
    
    # Create upstream directory if needed
    upstream_dir.mkdir(parents=True, exist_ok=True)
    
    # Note about upstream
    if not any(upstream_dir.iterdir()) if upstream_dir.exists() else True:
        log_warn("Upstream tree is empty - run: ./scripts/compare_with_upstream.sh")
        print("")
    
    analyzer = DiffAnalyzer(tablet_dir, upstream_dir, output_dir)
    success = analyzer.run()
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())