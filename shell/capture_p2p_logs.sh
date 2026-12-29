#!/usr/bin/env bash
# Capture filtered logcat and dmesg for Wi-Fi P2P diagnostics.
# Usage: capture_p2p_logs.sh [duration_seconds]

set -euo pipefail

DURATION="${1:-15}"
LOG_DIR="${LOG_DIR:-logs}"

mkdir -p "$LOG_DIR"

echo "Capturing P2P logs for ${DURATION}s..."
adb logcat -d -b main -b kernel 2>/dev/null | grep -iE "wifi|p2p|wpa_supplicant|selinux|avc" > "$LOG_DIR/wifi_p2p_debug.log" || true
adb shell dmesg 2>/dev/null | grep -iE "wifi|p2p|wlan|sprd" > "$LOG_DIR/dmesg_wifi_p2p.log" || true

echo "Logs saved to $LOG_DIR/"