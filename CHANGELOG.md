# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-29

### Added
- Unified CLI `goyave-cli` with subcommands: status, debug, backup, install, restore, diff, test
- Clean Architecture: `src/` (core, backup, modules, analyzers), `bin/`, `shell/`
- Wi-Fi P2P module with automatic backup and rollback
- CI/CD workflow (GitHub Actions) for Bash and Python validation
- Multilingual documentation (EN, PT-BR, PT-PT, ES)
- Hardware specs and architecture documentation

### Changed
- Migrated all legacy scripts from `scripts/` to modular `src/` structure
- Reorganized tests into `unit/`, `integration/`, `hardware/`, `stress/`

### Removed
- Legacy `scripts/` directory (24 files)