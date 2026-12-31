#!/usr/bin/env python3
"""
ui/tray.py
GNOME Top Bar (AppIndicator3) tray icon for Linux-Keyboard-Cleaner.
Uses symbolic white icons to match stock GNOME Wayland top-bar items.
"""

import os
import subprocess
import sys

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("AppIndicator3", "0.1")
from gi.repository import AppIndicator3, GLib, Gtk
from overlay import CleanerOverlay

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_SCRIPT = os.path.join(BASE_DIR, "backend", "cleaner.py")
VENV_PYTHON = os.path.join(BASE_DIR, ".venv", "bin", "python")
PYTHON_BIN = VENV_PYTHON if os.path.exists(VENV_PYTHON) else sys.executable
PID_FILE = "/tmp/keyboard_cleaner.pid"

ICON_DIR = os.path.join(BASE_DIR, "ui", "icons")
ICON_UNLOCKED = os.path.join(ICON_DIR, "keyboard-com.svg")
ICON_LOCKED = "changes-prevent-symbolic"
COUNT_FILE = "/tmp/keyboard_cleaner_count.txt"

def is_locked() -> bool:
    if not os.path.exists(PID_FILE):
        return False
    try:
        with open(PID_FILE, "r", encoding="utf-8") as f:
            pid = int(f.read().strip())
        os.kill(pid, 0)
        return True
    except (ValueError, ProcessLookupError, OSError):
        return False


def read_key_count() -> int:
    try:
        with open(COUNT_FILE, "r") as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return 0
    

class KeyboardCleanerTray:
    def __init__(self) -> None:
        self.indicator = AppIndicator3.Indicator.new(
            "linux-keyboard-cleaner",
            ICON_UNLOCKED,
            AppIndicator3.IndicatorCategory.HARDWARE,
        )
        self.indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)

        self.menu = Gtk.Menu()
        self.overlay = CleanerOverlay()

        self.was_locked = False
        self.last_count = 0
        self._hide_timer_id = None

        self.toggle_item = Gtk.MenuItem(label="Lock Keyboard (Clean Mode)")
        self.toggle_item.connect("activate", self.on_toggle)
        self.menu.append(self.toggle_item)

        self.menu.append(Gtk.SeparatorMenuItem())

        quit_item = Gtk.MenuItem(label="Quit")
        quit_item.connect("activate", self.on_quit)
        self.menu.append(quit_item)

        self.menu.show_all()
        self.indicator.set_menu(self.menu)

        self.update_state()
        GLib.timeout_add(500, self.update_state)


    def on_toggle(self, widget: Gtk.MenuItem) -> None:
        subprocess.run([PYTHON_BIN, BACKEND_SCRIPT, "toggle"], check=False)
        # GLib.timeout_add(200, self.update_state)

    def _finish_hide(self) -> bool:
        self._hide_timer_id = None
        if not is_locked():
            self.overlay.hide_overlay()
        return False

    def update_state(self) -> bool:
        locked = is_locked()
        if locked:
            if self._hide_timer_id is not None:
                GLib.source_remove(self._hide_timer_id)
                self._hide_timer_id = None
            count = read_key_count()
            self.last_count = count
            self.indicator.set_icon_full(ICON_LOCKED, "Keyboard Locked")
            self.toggle_item.set_label("Unlock Keyboard")
            self.overlay.set_count(count)
            self.overlay.show_overlay()
        else:
            self.indicator.set_icon_full(ICON_UNLOCKED, "Keyboard Unlocked")
            self.toggle_item.set_label("Lock Keyboard (Clean Mode)")
            if self.was_locked:
                self.overlay.show_summary(self.last_count)
                self._hide_timer_id = GLib.timeout_add_seconds(3, self._finish_hide)
            elif self._hide_timer_id is None:
                self.overlay.hide_overlay()

        self.was_locked = locked
        return True

    def on_quit(self, widget: Gtk.MenuItem) -> None:
        if is_locked():
            subprocess.run([PYTHON_BIN, BACKEND_SCRIPT, "toggle"], check=False)
            self.overlay.hide_overlay()
        Gtk.main_quit()


if __name__ == "__main__":
    KeyboardCleanerTray()
    Gtk.main()
