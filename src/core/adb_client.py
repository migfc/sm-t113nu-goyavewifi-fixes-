"""Clean, dependency-injectable wrapper around the `adb` CLI.

This module contains NO business logic. It only translates Python calls into
ADB shell commands and returns structured results. Services receive an
instance of :class:`AdbClient` so they can be unit-tested with mocks.
"""

from __future__ import annotations

import logging
import subprocess
from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class AdbResult:
    """Outcome of an ADB command."""

    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0

    @property
    def output(self) -> str:
        return (self.stdout + self.stderr).strip()


class AdbClient:
    """Thin wrapper around the Android Debug Bridge CLI."""

    def __init__(self, serial: Optional[str] = None, timeout: int = 10, logger: Optional[logging.Logger] = None) -> None:
        self.serial = serial
        self.timeout = timeout
        self._logger = logger or logging.getLogger(__name__)

    def _base_args(self) -> List[str]:
        args = ["adb"]
        if self.serial:
            args += ["-s", self.serial]
        return args

    def run(self, *args: str, timeout: Optional[int] = None) -> AdbResult:
        """Run an arbitrary `adb` command."""
        cmd = self._base_args() + list(args)
        self._logger.debug("Executing: %s", " ".join(cmd))
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout or self.timeout,
            )
            self._logger.debug("Return code: %d", result.returncode)
            self._logger.debug("Stdout: %s", result.stdout)
            self._logger.debug("Stderr: %s", result.stderr)
            return AdbResult(result.returncode, result.stdout, result.stderr)
        except subprocess.TimeoutExpired:
            self._logger.error("Command timed out: %s", " ".join(cmd))
            return AdbResult(124, "", "Timeout")
        except FileNotFoundError:
            self._logger.error("adb not found in PATH")
            return AdbResult(127, "", "adb not found")
        except Exception as exc:
            self._logger.error("Command failed: %s", exc)
            return AdbResult(1, "", str(exc))

    def shell(self, command: str, timeout: Optional[int] = None) -> AdbResult:
        return self.run("shell", command, timeout=timeout)

    def push(self, local: str, remote: str) -> AdbResult:
        return self.run("push", local, remote)

    def pull(self, remote: str, local: str) -> AdbResult:
        return self.run("pull", remote, local)

    def devices(self) -> AdbResult:
        return self.run("devices")

    def root(self) -> AdbResult:
        return self.run("root")

    def remount(self) -> AdbResult:
        return self.run("remount")

    def getprop(self, prop: str) -> str:
        result = self.shell(f"getprop {prop}")
        return result.stdout.strip() if result.ok else ""

    def is_connected(self) -> bool:
        result = self.devices()
        if not result.ok:
            return False
        for line in result.stdout.strip().splitlines()[1:]:
            if "device" in line and "offline" not in line:
                parts = line.split()
                if parts and parts[0] != "List":
                    return True
        return False

    def has_root(self) -> bool:
        result = self.shell('su -c "id"')
        return "uid=0" in result.stdout