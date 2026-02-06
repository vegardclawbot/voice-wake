#!/bin/bash
# Uninstall script for Voice Wake daemon

PLIST_NAME="com.openclaw.voice-wake"
PLIST_PATH="$HOME/Library/LaunchAgents/${PLIST_NAME}.plist"

echo "🗑️  OpenClaw Voice Wake System - Uninstall"
echo "========================================"

# Stop service
if launchctl list | grep -q "$PLIST_NAME"; then
    echo "Stopping service..."
    launchctl stop "$PLIST_NAME"
    launchctl unload "$PLIST_PATH"
    echo "✓ Service stopped"
fi

# Remove plist
if [ -f "$PLIST_PATH" ]; then
    rm "$PLIST_PATH"
    echo "✓ Service plist removed"
fi

echo ""
read -p "Remove virtual environment? [y/N]: " remove_venv
if [[ "$remove_venv" =~ ^[Yy] ]]; then
    SKILL_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
    if [ -d "${SKILL_DIR}/venv" ]; then
        rm -rf "${SKILL_DIR}/venv"
        echo "✓ Virtual environment removed"
    fi
fi

echo ""
echo "✅ Voice Wake system uninstalled"
echo ""
echo "Note: To remove the entire skill directory:"
echo "  rm -rf $(dirname "${BASH_SOURCE[0]}")"
