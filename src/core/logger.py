"""Standardized logging for terminal and file output using Python's logging module."""

from __future__ import annotations

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


class Colors:
    """ANSI color codes for terminal output."""
    RED = "\033[0;31m" if sys.stdout.isatty() else ""
    GREEN = "\033[0;32m" if sys.stdout.isatty() else ""
    YELLOW = "\033[1;33m" if sys.stdout.isatty() else ""
    BLUE = "\033[0;34m" if sys.stdout.isatty() else ""
    BOLD = "\033[1m" if sys.stdout.isatty() else ""
    NC = "\033[0m" if sys.stdout.isatty() else ""


class ColoredFormatter(logging.Formatter):
    """Formatter that adds colors to terminal output based on log level."""

    LEVEL_COLORS = {
        logging.DEBUG: Colors.BLUE,
        logging.INFO: Colors.GREEN,
        logging.WARNING: Colors.YELLOW,
        logging.ERROR: Colors.RED,
        logging.CRITICAL: Colors.RED + Colors.BOLD,
    }

    LEVEL_PREFIXES = {
        logging.DEBUG: "[DEBUG]",
        logging.INFO: "[INFO]",
        logging.WARNING: "[WARN]",
        logging.ERROR: "[ERROR]",
        logging.CRITICAL: "[CRITICAL]",
    }

    def format(self, record: logging.LogRecord) -> str:
        color = self.LEVEL_COLORS.get(record.levelno, "")
        prefix = self.LEVEL_PREFIXES.get(record.levelno, record.levelname)
        msg = super().format(record)
        # Replace levelname with colored prefix
        msg = msg.replace(record.levelname, f"{color}{prefix}{Colors.NC}")
        return msg


class FileFormatter(logging.Formatter):
    """Formatter for file output - always plain text with timestamps."""

    def __init__(self) -> None:
        super().__init__("[%(asctime)s] [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")


class Logger:
    """Configurable logger with terminal (dynamic level) and file (always DEBUG) output."""

    def __init__(
        self,
        name: str = "goyave-cli",
        log_file: Optional[Path] = None,
        console_level: int = logging.INFO,
    ) -> None:
        self.name = name
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)  # Always capture DEBUG to file
        self.logger.handlers.clear()

        # Console handler - level configurable
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(console_level)
        console_handler.setFormatter(ColoredFormatter("%(levelname)s %(message)s"))
        self.logger.addHandler(console_handler)

        # File handler - always DEBUG
        if log_file is not None:
            log_file.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(FileFormatter())
            self.logger.addHandler(file_handler)

    def set_console_level(self, level: int) -> None:
        """Update console handler level dynamically."""
        for handler in self.logger.handlers:
            if isinstance(handler, logging.StreamHandler) and not isinstance(handler, logging.FileHandler):
                handler.setLevel(level)

    # Convenience methods matching the original API
    def debug(self, msg: str) -> None:
        self.logger.debug(msg)

    def info(self, msg: str) -> None:
        self.logger.info(msg)

    def warn(self, msg: str) -> None:
        self.logger.warning(msg)

    def error(self, msg: str) -> None:
        self.logger.error(msg)

    def step(self, msg: str) -> None:
        self.logger.info(f"[STEP] {msg}")

    def success(self, msg: str) -> None:
        self.logger.info(f"✓ {msg}")

    def fail(self, msg: str) -> None:
        self.logger.error(f"✗ {msg}")