#!/usr/bin/env bash
# Pull a directory tree from the device preserving metadata.
# Usage: adb_pull_tree.sh <remote_dir> <local_dir>

set -euo pipefail

if [[ $# -ne 2 ]]; then
    echo "Usage: $0 <remote_dir> <local_dir>" >&2
    exit 1
fi

REMOTE_DIR="$1"
LOCAL_DIR="$2"

mkdir -p "$LOCAL_DIR"
adb pull "$REMOTE_DIR" "$LOCAL_DIR"
echo "Pulled $REMOTE_DIR -> $LOCAL_DIR"