"""Standardized colored logging for terminal and file output."""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


class Colors:
    RED = "\033[0;31m" if sys.stdout.isatty() else ""
    GREEN = "\033[0;32m" if sys.stdout.isatty() else ""
    YELLOW = "\033[1;33m" if sys.stdout.isatty() else ""
    BLUE = "\033[0;34m" if sys.stdout.isatty() else ""
    BOLD = "\033[1m" if sys.stdout.isatty() else ""
    NC = "\033[0m" if sys.stdout.isatty() else ""


class Logger:
    """Colored terminal logger with optional file mirroring."""

    def __init__(self, name: str = "p2p-toolkit", log_file: Optional[Path] = None) -> None:
        self.name = name
        self.log_file = log_file
        if log_file is not None:
            log_file.parent.mkdir(parents=True, exist_ok=True)

    def _write_file(self, level: str, msg: str) -> None:
        if self.log_file is None:
            return
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.log_file, "a", encoding="utf-8") as fh:
            fh.write(f"[{timestamp}] [{level}] {msg}\n")

    def info(self, msg: str) -> None:
        print(f"{Colors.GREEN}[INFO]{Colors.NC} {msg}")
        self._write_file("INFO", msg)

    def warn(self, msg: str) -> None:
        print(f"{Colors.YELLOW}[WARN]{Colors.NC} {msg}")
        self._write_file("WARN", msg)

    def error(self, msg: str) -> None:
        print(f"{Colors.RED}[ERROR]{Colors.NC} {msg}")
        self._write_file("ERROR", msg)

    def step(self, msg: str) -> None:
        print(f"{Colors.BLUE}[STEP]{Colors.NC} {msg}")
        self._write_file("STEP", msg)

    def success(self, msg: str) -> None:
        print(f"{Colors.GREEN}✓{Colors.NC} {msg}")
        self._write_file("OK", msg)

    def fail(self, msg: str) -> None:
        print(f"{Colors.RED}✗{Colors.NC} {msg}")
        self._write_file("FAIL", msg)