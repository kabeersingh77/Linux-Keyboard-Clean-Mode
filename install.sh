#!/usr/bin/env bash
set -e

APP_NAME="Linux-Keyboard-Clean-Mode"
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AUTOSTART_DIR="$HOME/.config/autostart"
DESKTOP_FILE="$AUTOSTART_DIR/${APP_NAME}.desktop"

echo "==> Installing system dependencies..."
if command -v dnf >/dev/null 2>&1; then
    sudo dnf install -y \
        python3 \
        python3-gobject \
        gtk3 \
        libappindicator-gtk3 \
        gnome-shell-extension-appindicator
elif command -v apt >/dev/null 2>&1; then
    sudo apt update
    sudo apt install -y \
        python3 \
        python3-venv \
        python3-gi \
        gir1.2-gtk-3.0 \
        gir1.2-ayatanaappindicator3-0.1 \
        gnome-shell-extension-appindicator
else
    echo "Unsupported package manager. Install python3, evdev, GTK3, and AppIndicator3 manually."
    exit 1
fi

echo "==> Setting up Python virtual environment for backend..."
if [ ! -d "$APP_DIR/.venv" ]; then
    python3 -m venv "$APP_DIR/.venv"
fi
"$APP_DIR/.venv/bin/pip" install --upgrade pip -q
"$APP_DIR/.venv/bin/pip" install -q evdev

echo "==> Enabling GNOME AppIndicator extension (if available)..."
if command -v gnome-extensions >/dev/null 2>&1; then
    gnome-extensions enable appindicatorsupport@rgcjonas.gmail.com 2>/dev/null || true
fi

echo "==> Setting up autostart entry..."
mkdir -p "$AUTOSTART_DIR"
cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Type=Application
Name=Keyboard Cleaner
Comment=Lock keyboard input from the GNOME top bar for cleaning
Exec=/usr/bin/python3 ${APP_DIR}/ui/tray.py
Icon=${APP_DIR}/ui/icons/keyboard-com.svg
Terminal=false
X-GNOME-Autostart-enabled=true
X-GNOME-Autostart-Delay=2
Categories=Utility;
EOF

echo "==> Starting tray icon now..."
pkill -f "ui/tray.py" 2>/dev/null || true
nohup /usr/bin/python3 "$APP_DIR/ui/tray.py" >/dev/null 2>&1 &

echo ""
echo "Done! Keyboard Cleaner is running and will autostart on login."
echo "Note: If this is your first time installing the AppIndicator extension,"
echo "log out and log back in once so GNOME Shell loads it."
echo "Waybar users: see ui/waybar/config.jsonc and ui/waybar/style.css to add the module manually."