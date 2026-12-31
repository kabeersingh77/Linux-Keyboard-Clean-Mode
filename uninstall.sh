#!/usr/bin/env bash
set -e

pkill -f "ui/tray.py" 2>/dev/null || true
rm -f "$HOME/.config/autostart/Linux-Keyboard-Clean-Mode.desktop"

echo "Keyboard Cleaner stopped and removed from autostart."
echo "You can now delete this project folder if you want."
