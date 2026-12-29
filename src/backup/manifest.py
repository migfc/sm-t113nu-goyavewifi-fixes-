"""Manifest (JSON) read/write and validation for backups."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from src.core.file_hasher import sha256_file


@dataclass
class ManifestEntry:
    """A single file tracked by a backup manifest."""

    remote_path: str
    local_filename: str
    description: str = ""
    permissions: str = "644"
    owner: str = "root:root"
    selinux_context: str = "u:object_r:system_file:s0"
    hash_sha256: str = ""
    size: int = 0


@dataclass
class Manifest:
    """Full backup manifest."""

    timestamp: str
    tag: str
    device: str
    files: List[ManifestEntry] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "tag": self.tag,
            "device": self.device,
            "files": [asdict(e) for e in self.files],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Manifest":
        files = [ManifestEntry(**f) for f in data.get("files", [])]
        return cls(
            timestamp=data.get("timestamp", ""),
            tag=data.get("tag", ""),
            device=data.get("device", ""),
            files=files,
        )


def create_manifest(tag: str, device: str, entries: Optional[List[ManifestEntry]] = None) -> Manifest:
    """Create a new manifest with a UTC timestamp."""
    return Manifest(
        timestamp=datetime.now().strftime("%Y-%m-%d_%H-%M-%S"),
        tag=tag,
        device=device,
        files=entries or [],
    )


def save_manifest(manifest: Manifest, path: Path) -> None:
    """Persist a manifest to disk as JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(manifest.to_dict(), fh, indent=2)


def load_manifest(path: Path) -> Manifest:
    """Load a manifest from disk."""
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return Manifest.from_dict(data)


def verify_manifest(manifest: Manifest, base_dir: Path) -> List[str]:
    """Return a list of integrity errors (empty if everything is fine)."""
    errors: List[str] = []
    for entry in manifest.files:
        local_path = base_dir / entry.local_filename
        if not local_path.exists():
            errors.append(f"Missing file: {entry.local_filename}")
            continue
        if entry.hash_sha256:
            actual = sha256_file(local_path)
            if actual != entry.hash_sha256.lower().strip():
                errors.append(
                    f"Hash mismatch for {entry.local_filename}: "
                    f"expected {entry.hash_sha256}, got {actual}"
                )
    return errors