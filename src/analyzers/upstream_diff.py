"""Clean comparison between a tablet dump and an upstream device tree."""

from __future__ import annotations

import difflib
from pathlib import Path
from typing import List, Tuple


class UpstreamDiffAnalyzer:
    """Compares tablet configuration files against an upstream tree."""

    def __init__(self, tablet_dump: Path, upstream_dir: Path) -> None:
        self.tablet_dump = tablet_dump
        self.upstream_dir = upstream_dir

    def find_files(self, pattern: str, base: Path) -> List[Path]:
        """Return sorted list of files matching ``pattern`` under ``base``."""
        return sorted(base.rglob(pattern))

    def diff_files(self, left: Path, right: Path) -> str:
        """Return a unified diff between two files."""
        if not left.exists() or not right.exists():
            return ""
        left_lines = left.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
        right_lines = right.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
        return "".join(
            difflib.unified_diff(
                left_lines,
                right_lines,
                fromfile=str(left),
                tofile=str(right),
            )
        )

    def compare_wifi_configs(self) -> List[Tuple[Path, Path, str]]:
        """Compare Wi-Fi config files between tablet dump and upstream."""
        results: List[Tuple[Path, Path, str]] = []
        tablet_wifi = self.tablet_dump / "system" / "etc" / "wifi"
        upstream_wifi = self.upstream_dir / "wifi_configs"
        if not tablet_wifi.exists():
            return results
        for tablet_file in sorted(tablet_wifi.glob("*.conf")):
            upstream_file = upstream_wifi / tablet_file.name
            diff = self.diff_files(upstream_file, tablet_file)
            results.append((upstream_file, tablet_file, diff))
        return results