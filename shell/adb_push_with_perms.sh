#!/usr/bin/env bash
# Push a file to the device and restore permissions/SELinux context.
# Usage: adb_push_with_perms.sh <local_file> <remote_path> <perms> <owner> <selinux_ctx>

set -euo pipefail

if [[ $# -ne 5 ]]; then
    echo "Usage: $0 <local_file> <remote_path> <perms> <owner> <selinux_ctx>" >&2
    exit 1
fi

LOCAL_FILE="$1"
REMOTE_PATH="$2"
PERMS="$3"
OWNER="$4"
SELINUX_CTX="$5"

adb push "$LOCAL_FILE" "$REMOTE_PATH"
adb shell "chmod $PERMS $REMOTE_PATH"
adb shell "chown $OWNER $REMOTE_PATH"
adb shell "chcon $SELINUX_CTX $REMOTE_PATH" 2>/dev/null || true
echo "Pushed $LOCAL_FILE -> $REMOTE_PATH (perms=$PERMS, owner=$OWNER, ctx=$SELINUX_CTX)"