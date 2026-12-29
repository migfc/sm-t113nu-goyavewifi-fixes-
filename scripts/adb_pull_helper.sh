#!/bin/bash
# ADB Pull Helper - Pull remote files with metadata
# Part of the P2P Management Toolkit

set -e

BACKUP_DIR="$1"
REMOTE_PATH="$2"
LOCAL_FILENAME="$3"
DEVICE_SERIAL="$4"

# Ensure backup directory exists
mkdir -p "$BACKUP_DIR"

# Function to get file metadata
get_metadata() {
    local remote_file="$1"
    local device="$2"
    
    # Get permissions
    local perms
    perms=$(adb -s "$device" shell "stat -c '%a' $remote_file 2>/dev/null || stat -f '%Lp' $remote_file 2>/dev/null")
    [[ -z "$perms" ]] && perms="644"
    
    # Get owner
    local owner
    owner=$(adb -s "$device" shell "stat -c '%U:%G' $remote_file 2>/dev/null || stat -f '%Su:%Sg' $remote_file 2>/dev/null")
    [[ -z "$owner" ]] && owner="root:root"
    
    # Get SELinux context
    local context
    context=$(adb -s "$device" shell "ls -Z $remote_file 2>/dev/null | awk '{print \$1}'")
    [[ -z "$context" ]] && context="u:object_r:system_file:s0"
    
    echo "$perms|$owner|$context"
}

# Pull the file
if [[ -n "$DEVICE_SERIAL" ]]; then
    adb -s "$DEVICE_SERIAL" pull "$REMOTE_PATH" "$BACKUP_DIR/$LOCAL_FILENAME"
else
    adb pull "$REMOTE_PATH" "$BACKUP_DIR/$LOCAL_FILENAME"
fi

# Get metadata after pulling
metadata=$(get_metadata "$REMOTE_PATH" "$DEVICE_SERIAL")

echo "$metadata"