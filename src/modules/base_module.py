"""Base interface for tablet fix modules."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from src.core.adb_client import AdbClient
from src.core.logger import Logger


class BaseModule(ABC):
    """Abstract base class for all tablet fix modules."""

    name: str = ""
    description: str = ""

    def __init__(self, adb: AdbClient, logger: Logger) -> None:
        self.adb = adb
        self.logger = logger

    @abstractmethod
    def debug(self) -> bool:
        """Run diagnostic data collection."""
        ...

    @abstractmethod
    def install(self, source_dir: Optional[Path] = None, dry_run: bool = False) -> bool:
        """Apply the fix to the device."""
        ...

    @abstractmethod
    def health_check(self) -> bool:
        """Verify the fix is working."""
        ...

    def status(self) -> str:
        """Return a short status string."""
        return "unknown"