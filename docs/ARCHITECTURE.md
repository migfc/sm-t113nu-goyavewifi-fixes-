# Architecture

## Directory Structure

```text
sm-t113nu-goyavewifi-fixes/
├── bin/
│   └── goyave-cli              # Unified CLI entrypoint (Python 3)
├── src/
│   ├── cli/                    # CLI presentation layer (argparse routing)
│   ├── core/                   # Infrastructure: ADB client, constants, hasher, logger
│   ├── backup/                 # Domain: backup, manifest, restore services
│   ├── modules/                # Plugins: wifi-p2p module (future: ssl, zram, camera)
│   └── analyzers/              # Reverse engineering: upstream diff comparison
├── shell/                      # Atomic Bash wrappers (ADB pull/push, log capture)
├── patches/                    # Declarative patch files organized by module
├── tests/                      # Test suite: unit, integration, hardware, stress
└── docs/                       # Technical documentation and translations
```

## Layers

### CLI Layer (`bin/goyave-cli`, `src/cli/`)

Single entrypoint using `argparse`. Routes subcommands to module implementations.

### Core Layer (`src/core/`)

Low-level infrastructure: ADB client wrapper, device constants, SHA-256 file hashing, structured logger.

### Backup Layer (`src/backup/`)

Manifest-based backups with SHA-256 integrity, permissions, ownership, and SELinux context tracking. Automatic rollback on install failure.

### Modules Layer (`src/modules/`)

Abstract base `BaseModule` + concrete implementations (e.g., `WifiP2PModule`). Easy to extend with new tablet fixes.

### Shell Layer (`shell/`)

Minimal atomic Bash scripts with `set -euo pipefail`. No complex logic - only ADB pull/push and log capture.