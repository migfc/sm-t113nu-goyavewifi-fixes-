"""SHA-256 integrity helpers.

Pure functions with no side effects and no dependencies on the system.
Fully testable offline.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Union

PathLike = Union[str, Path]


def sha256_file(path: PathLike, chunk_size: int = 65536) -> str:
    """Return the SHA-256 hexdigest of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    """Return the SHA-256 hexdigest of raw bytes."""
    return hashlib.sha256(data).hexdigest()


def verify_file(path: PathLike, expected_hash: str) -> bool:
    """Return True if the file's SHA-256 matches ``expected_hash``."""
    try:
        return sha256_file(path) == expected_hash.lower().strip()
    except (OSError, IOError):
        return False