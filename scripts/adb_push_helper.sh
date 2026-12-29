#!/bin/bash
# ADB Push Helper - Push files with metadata restoration
# Part of the P2P Management Toolkit

set -e

BACKUP_DIR="$1"
REMOTE_PATH="$2"
LOCAL_FILENAME="$3"
DEVICE_SERIAL="$4"

# Ensure backup directory exists
if [[ ! -d "$BACKUP_DIR" ]]; then
    echo '{"error": "Backup directory not found"}'
    exit 1
fi

# Read manifest if it exists
MANIFEST="$BACKUP_DIR/manifest.json"
if [[ ! -f "$MANIFEST" ]]; then
    echo '{"error": "manifest.json not found in backup directory"}'
    exit 1
fi

# Push the file
if [[ -n "$DEVICE_SERIAL" ]]; then
    adb -s "$DEVICE_SERIAL" push "$BACKUP_DIR/$LOCAL_FILENAME" "$REMOTE_PATH"
else
    adb push "$BACKUP_DIR/$LOCAL_FILENAME" "$REMOTE_PATH"
fi

# Read metadata from manifest and apply
if command -v python3 &> /dev/null; then
    python3 - "$BACKUP_DIR" "$LOCAL_FILENAME" "$REMOTE_PATH" "$DEVICE_SERIAL" << 'PYTHON_SCRIPT'
import json
import os
import subprocess
import sys

backup_dir = sys.argv[1]
filename = sys.argv[2]
remote_path = sys.argv[3]
device_serial = sys.argv[4]

manifest_path = os.path.join(backup_dir, "manifest.json")
with open(manifest_path, 'r') as f:
    manifest = json.load(f)

file_info = None
for entry in manifest.get('files', []):
    if entry.get('local_filename') == filename:
        file_info = entry
        break

if not file_info:
    print(json.dumps({"error": f"File {filename} not found in manifest"}))
    sys.exit(1)

# Apply permissions
if 'permissions' in file_info:
    perms = file_info['permissions']
    dev = ['-s', device_serial] if device_serial else []
    subprocess.run(['adb'] + dev + ['shell', f'chmod {perms} {remote_path}'], check=False)

# Apply ownership
if 'owner' in file_info:
    owner = file_info['owner']
    dev = ['-s', device_serial] if device_serial else []
    subprocess.run(['adb'] + dev + ['shell', f'chown {owner} {remote_path}'], check=False)

# Apply SELinux context
if 'selinux_context' in file_info:
    context = file_info['selinux_context']
    dev = ['-s', device_serial] if device_serial else []
    subprocess.run(['adb'] + dev + ['shell', f'chcon {context} {remote_path}'], check=False)

print(json.dumps({"status": "success", "file": filename, "remote_path": remote_path}))
PYTHON_SCRIPT
else
    echo '{"status": "success", "note": "Python not available for metadata restoration"}'
fi