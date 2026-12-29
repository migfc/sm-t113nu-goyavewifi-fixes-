"""Unified CLI for the SM-T113NU P2P management toolkit."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Optional

from src.core.adb_client import AdbClient
from src.core.constants import BACKUPS_DIR
from src.core.logger import Logger
from src.modules.wifi_p2p import WifiP2PModule

MODULES = {
    "wifi-p2p": WifiP2PModule,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="goyave-cli",
        description="Samsung Galaxy Tab E 7.0 (SM-T113NU) management CLI",
    )
    parser.add_argument("--dry-run", action="store_true", help="Simulate without changes")

    # Mutually exclusive verbosity group
    verbosity = parser.add_mutually_exclusive_group()
    verbosity.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Silence all output except fatal errors (exit code only)"
    )
    verbosity.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show all debug output (commands, raw ADB I/O, hashes, manifest details)"
    )

    parser.add_argument("--serial", default=None, help="ADB device serial")

    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Show device and subsystem status")

    debug_p = sub.add_parser("debug", help="Collect diagnostic logs")
    debug_p.add_argument("module", choices=list(MODULES.keys()), help="Module to debug")

    backup_p = sub.add_parser("backup", help="Create a backup snapshot")
    backup_p.add_argument("--tag", default="manual", help="Backup tag")

    install_p = sub.add_parser("install", help="Install a fix module")
    install_p.add_argument("module", choices=list(MODULES.keys()), help="Module to install")

    restore_p = sub.add_parser("restore", help="Restore from backup")
    restore_p.add_argument("--latest", action="store_true", help="Restore latest backup")
    restore_p.add_argument("--id", default=None, help="Backup timestamp ID")

    sub.add_parser("diff", help="Compare tablet with upstream device tree")

    test_p = sub.add_parser("test", help="Run test suite")
    test_p.add_argument("--unit", action="store_true", help="Unit tests only")
    test_p.add_argument("--integration", action="store_true", help="Integration tests only")
    test_p.add_argument("--hardware", action="store_true", help="Hardware tests only")
    test_p.add_argument("--stress", action="store_true", help="Stress tests only")

    return parser


def cmd_status(adb: AdbClient, logger: Logger, args: argparse.Namespace) -> int:
    if not adb.is_connected():
        logger.error("No device connected")
        return 1
    logger.success(f"Device connected: {adb.serial or 'default'}")
    logger.info(f"Model: {adb.getprop('ro.product.model')}")
    logger.info(f"Android: {adb.getprop('ro.build.version.release')}")
    logger.info(f"Kernel: {adb.getprop('ro.kernel.version')}")
    for name, cls in MODULES.items():
        mod = cls(adb=adb, logger=logger)
        logger.info(f"{name}: {mod.status()}")
    return 0


def cmd_debug(adb: AdbClient, logger: Logger, args: argparse.Namespace) -> int:
    if not adb.is_connected():
        logger.error("No device connected")
        return 1
    mod = MODULES[args.module](adb=adb, logger=logger)
    success = mod.debug()
    return 0 if success else 1


def cmd_backup(adb: AdbClient, logger: Logger, args: argparse.Namespace) -> int:
    if not adb.is_connected():
        logger.error("No device connected")
        return 1
    from src.backup.backup_service import BackupService
    service = BackupService(adb=adb, logger=logger)
    from src.core.constants import DEVICE_WPA_SUPPLICANT_CONF, DEVICE_WPA_SUPPLICANT_OVERLAY, DEVICE_P2P_SUPPLICANT_OVERLAY
    service.backup_files([DEVICE_WPA_SUPPLICANT_CONF, DEVICE_WPA_SUPPLICANT_OVERLAY, DEVICE_P2P_SUPPLICANT_OVERLAY], tag=args.tag)
    return 0


def cmd_install(adb: AdbClient, logger: Logger, args: argparse.Namespace, dry_run: bool) -> int:
    if not adb.is_connected() and not dry_run:
        logger.error("No device connected")
        return 1
    mod = MODULES[args.module](adb=adb, logger=logger)
    success = mod.install(dry_run=dry_run)
    return 0 if success else 1


def cmd_restore(adb: AdbClient, logger: Logger, args: argparse.Namespace, dry_run: bool) -> int:
    from src.backup.restore_service import RestoreService
    service = RestoreService(adb=adb, logger=logger)
    if args.latest:
        backup_dirs = sorted(BACKUPS_DIR.glob("*"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not backup_dirs:
            logger.error("No backups found")
            return 1
        backup_dir = backup_dirs[0]
    elif args.id:
        backup_dir = BACKUPS_DIR / args.id
    else:
        logger.error("Specify --latest or --id <timestamp>")
        return 1
    ok = service.restore_from(backup_dir, dry_run=dry_run)
    return 0 if ok else 1


def cmd_diff(adb: AdbClient, logger: Logger, args: argparse.Namespace) -> int:
    from src.analyzers.upstream_diff import UpstreamDiffAnalyzer
    from src.core.constants import LOGS_DIR
    analyzer = UpstreamDiffAnalyzer(tablet_dump=LOGS_DIR / "tablet_dump", upstream_dir=LOGS_DIR / "upstream_tree")
    results = analyzer.compare_wifi_configs()
    for upstream, tablet, diff in results:
        if diff:
            logger.info(f"--- {tablet.name} ---")
            print(diff[:500])
    logger.success(f"Compared {len(results)} files")
    return 0


def cmd_test(adb: AdbClient, logger: Logger, args: argparse.Namespace) -> int:
    import subprocess
    project_root = Path(__file__).resolve().parents[2]
    cmd = [sys.executable, str(project_root / "tests" / "run_all_tests.py")]
    if args.unit:
        cmd.append("--unit")
    elif args.integration:
        cmd.append("--integration")
    elif args.hardware:
        cmd.append("--hardware")
    elif args.stress:
        cmd.append("--stress")
    return subprocess.run(cmd, cwd=str(project_root)).returncode


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    quiet = getattr(args, "quiet", False)
    verbose = getattr(args, "verbose", False)

    if verbose:
        console_level = logging.DEBUG
    elif quiet:
        console_level = logging.ERROR
    else:
        console_level = logging.INFO

    log_file = Path(__file__).resolve().parents[2] / "logs" / "goyave-cli.log"
    logger = Logger(name="goyave-cli", log_file=log_file, console_level=console_level)
    adb = AdbClient(serial=args.serial, logger=logger.logger)

    dry_run = args.dry_run

    if args.command == "status":
        return cmd_status(adb, logger, args)
    if args.command == "debug":
        return cmd_debug(adb, logger, args)
    if args.command == "backup":
        return cmd_backup(adb, logger, args)
    if args.command == "install":
        return cmd_install(adb, logger, args, dry_run)
    if args.command == "restore":
        return cmd_restore(adb, logger, args, dry_run)
    if args.command == "diff":
        return cmd_diff(adb, logger, args)
    if args.command == "test":
        return cmd_test(adb, logger, args)

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())