#!/usr/bin/env python3
"""
Test Suite Runner for Samsung Galaxy Tab E (SM-T113NU)
Runs all test categories and generates report

Usage:
    python3 tests/run_all_tests.py              # Run all tests
    python3 tests/run_all_tests.py --unit       # Run only unit tests
    python3 tests/run_all_tests.py --integration # Run only integration tests
    python3 tests/run_all_tests.py --hardware    # Run only hardware tests
    python3 tests/run_all_tests.py --stress      # Run only stress tests
"""

import argparse
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import List, Dict, Any

# Colors for terminal output
class Colors:
    RED = '\033[0;31m' if sys.stdout.isatty() else ''
    GREEN = '\033[0;32m' if sys.stdout.isatty() else ''
    YELLOW = '\033[1;33m' if sys.stdout.isatty() else ''
    BLUE = '\033[0;34m' if sys.stdout.isatty() else ''
    BOLD = '\033[1m' if sys.stdout.isatty() else ''
    NC = '\033[0m' if sys.stdout.isatty() else ''


class TestResult:
    """Represents a single test result."""
    
    def __init__(self, name: str, category: str):
        self.name = name
        self.category = category
        self.passed = False
        self.message = ""
        self.duration = 0.0
        self.start_time = datetime.datetime.now()
    
    def complete(self, passed: bool, message: str = ""):
        self.passed = passed
        self.message = message
        self.duration = (datetime.datetime.now() - self.start_time).total_seconds()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'category': self.category,
            'passed': self.passed,
            'message': self.message,
            'duration': self.duration
        }


class TestRunner:
    """Manages test execution and reporting."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.results: List[TestResult] = []
        self.failed = 0
        self.passed = 0
    
    def run_test_module(self, module_name: str, category: str) -> bool:
        """Run a test module and collect results."""
        # Locate module in the new tests/ subdirectories
        module_path = None
        for subdir in ('unit', 'integration', 'hardware', 'stress'):
            candidate = self.project_root / 'tests' / subdir / module_name
            if candidate.exists():
                module_path = candidate
                break
        if module_path is None:
            module_path = self.project_root / 'tests' / module_name
        
        if not module_path.exists():
            result = TestResult(module_name, category)
            result.complete(False, f"Module not found: {module_path}")
            self.results.append(result)
            self.failed += 1
            return False
        
        try:
            # Import and run the test module
            sys.path.insert(0, str(self.project_root / 'tests' / 'unit'))
            sys.path.insert(0, str(self.project_root / 'tests' / 'integration'))
            sys.path.insert(0, str(self.project_root / 'tests' / 'hardware'))
            sys.path.insert(0, str(self.project_root / 'tests' / 'stress'))
            
            if module_name == 'test_static_and_unit.py':
                import test_static_and_unit
                result = TestResult(module_name, category)
                success = test_static_and_unit.run_tests()
                result.complete(success, "Static and unit tests complete")
            elif module_name == 'test_integration.py':
                import test_integration
                result = TestResult(module_name, category)
                success = test_integration.run_tests()
                result.complete(success, "Integration tests complete")
            elif module_name == 'test_hardware_functional.py':
                import test_hardware_functional
                result = TestResult(module_name, category)
                success = test_hardware_functional.run_tests()
                result.complete(success, "Hardware tests complete")
            elif module_name == 'test_stress_and_regression.py':
                import test_stress_and_regression
                result = TestResult(module_name, category)
                success = test_stress_and_regression.run_tests()
                result.complete(success, "Stress tests complete")
            else:
                result = TestResult(module_name, category)
                result.complete(False, f"Unknown module: {module_name}")
                success = False
            
            self.results.append(result)
            if success:
                self.passed += 1
            else:
                self.failed += 1
            
            return success
            
        except Exception as e:
            result = TestResult(module_name, category)
            result.complete(False, str(e))
            self.results.append(result)
            self.failed += 1
            return False
    
    def generate_report(self) -> str:
        """Generate markdown test report."""
        report = []
        report.append("# Test Report - Samsung Galaxy Tab E (SM-T113NU)")
        report.append("")
        report.append(f"**Date:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"**Branch:** {self._get_git_branch()}")
        report.append("")
        report.append("## Summary")
        report.append("")
        report.append(f"| Category | Tests | Passed | Failed |")
        report.append("|----------|-------|--------|--------|")
        
        # Group by category
        categories = {}
        for r in self.results:
            if r.category not in categories:
                categories[r.category] = {'passed': 0, 'failed': 0}
            if r.passed:
                categories[r.category]['passed'] += 1
            else:
                categories[r.category]['failed'] += 1
        
        for cat, stats in categories.items():
            total = stats['passed'] + stats['failed']
            report.append(f"| {cat} | {total} | {stats['passed']} | {stats['failed']} |")
        
        report.append("")
        
        if self.failed > 0:
            report.append("## ❌ FAILED TESTS")
            report.append("")
            for r in self.results:
                if not r.passed:
                    report.append(f"### {r.name}")
                    report.append("")
                    report.append(f"```\n{r.message}\n```")
                    report.append("")
        
        if self.passed > 0:
            report.append("## ✅ PASSED TESTS")
            report.append("")
            for r in self.results:
                if r.passed:
                    report.append(f"- {r.name} ({r.duration:.2f}s)")
            report.append("")
        
        report.append("## Detailed Results")
        report.append("")
        report.append("| Test | Category | Status | Duration |")
        report.append("|------|----------|--------|----------|")
        for r in self.results:
            status = "✅ PASS" if r.passed else "❌ FAIL"
            report.append(f"| {r.name} | {r.category} | {status} | {r.duration:.2f}s |")
        
        report.append("")
        report.append("---")
        report.append("*Generated by test suite runner*")
        
        return '\n'.join(report)
    
    def _get_git_branch(self) -> str:
        """Get current git branch."""
        try:
            result = subprocess.run(
                ['git', 'branch', '--show-current'],
                capture_output=True,
                text=True,
                cwd=str(self.project_root)
            )
            return result.stdout.strip() or 'unknown'
        except Exception:
            return 'unknown'
    
    def save_report(self) -> Path:
        """Save report to logs directory."""
        logs_dir = self.project_root / 'logs'
        logs_dir.mkdir(parents=True, exist_ok=True)
        
        report_path = logs_dir / 'test_report.md'
        with open(report_path, 'w') as f:
            f.write(self.generate_report())
        
        # Also save JSON
        json_path = logs_dir / 'test_results.json'
        with open(json_path, 'w') as f:
            json.dump([r.to_dict() for r in self.results], f, indent=2)
        
        return report_path


def print_summary(runner: TestRunner):
    """Print test summary to terminal."""
    print()
    print("=" * 60)
    print(f"  TEST RESULTS: {runner.passed} passed, {runner.failed} failed")
    print("=" * 60)
    
    for r in runner.results:
        if r.passed:
            print(f"{Colors.GREEN}✓{Colors.NC} {r.name} ({r.duration:.2f}s)")
        else:
            print(f"{Colors.RED}✗{Colors.NC} {r.name}: {r.message}")
    
    print("=" * 60)


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Samsung Galaxy Tab E Test Suite Runner',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--unit',
        action='store_true',
        help='Run only unit tests'
    )
    
    parser.add_argument(
        '--integration',
        action='store_true',
        help='Run only integration tests'
    )
    
    parser.add_argument(
        '--hardware',
        action='store_true',
        help='Run only hardware tests'
    )
    
    parser.add_argument(
        '--stress',
        action='store_true',
        help='Run only stress tests'
    )
    
    parser.add_argument(
        '--quick',
        action='store_true',
        help='Run only quick tests (exclude stress)'
    )
    
    args = parser.parse_args()
    
    # Determine which tests to run
    run_unit = args.unit or not (args.integration or args.hardware or args.stress)
    run_integration = args.integration or not (args.unit or args.hardware or args.stress)
    run_hardware = args.hardware or not (args.unit or args.integration or args.stress)
    run_stress = args.stress and not args.quick
    
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    
    print()
    print("=" * 60)
    print("  TEST SUITE RUNNER")
    print("  Samsung Galaxy Tab E (SM-T113NU)")
    print("=" * 60)
    print()
    
    runner = TestRunner(project_root)
    
    if run_unit:
        print(f"{Colors.BLUE}[CATEGORY]{Colors.NC} Running Unit & Static Tests...")
        runner.run_test_module('test_static_and_unit.py', 'Unit Tests')
        print()
    
    # Integration tests should only run with device connected
    if run_integration:
        print(f"{Colors.BLUE}[CATEGORY]{Colors.NC} Running Integration Tests...")
        runner.run_test_module('test_integration.py', 'Integration Tests')
        print()
    
    if run_hardware:
        print(f"{Colors.BLUE}[CATEGORY]{Colors.NC} Running Hardware Tests...")
        runner.run_test_module('test_hardware_functional.py', 'Hardware Tests')
        print()
    
    if run_stress:
        print(f"{Colors.BLUE}[CATEGORY]{Colors.NC} Running Stress Tests...")
        runner.run_test_module('test_stress_and_regression.py', 'Stress Tests')
        print()
    
    # Print summary
    print_summary(runner)
    
    # Save report
    report_path = runner.save_report()
    print(f"{Colors.GREEN}Report saved:{Colors.NC} {report_path}")
    print()
    
    return 0 if runner.failed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())