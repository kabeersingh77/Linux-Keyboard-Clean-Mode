#!/usr/bin/env python3
"""
backend/cleaner.py
Kernel-level keyboard locker using python-evdev (EVIOCGRAB).
Completely decoupled from any UI or display server.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
import select
from typing import Any

from evdev import InputDevice, ecodes, list_devices

PID_FILE = "/tmp/keyboard_cleaner.pid"
COUNT_FILE = "/tmp/keyboard_cleaner_count.txt"
WAYBAR_SIGNAL = "8"
SAFETY_TIMEOUT_SECONDS = 120  # Auto-unlock after 2 minutes


def find_keyboards() -> list[InputDevice]:
    """
    Find input devices that behave like real keyboards.
    Checks for EV_KEY capability containing KEY_A, KEY_Z, and KEY_ENTER
    so mice, power buttons, and lid switches are ignored.
    """
    keyboards: list[InputDevice] = []
    required_keys = {ecodes.KEY_A, ecodes.KEY_Z, ecodes.KEY_ENTER}

    for path in sorted(list_devices()):
        try:
            dev = InputDevice(path)
            caps = dev.capabilities()
            keys = set(caps.get(ecodes.EV_KEY, []))
            if required_keys.issubset(keys):
                keyboards.append(dev)
            else:
                dev.close()
        except OSError:
            # Device disappeared or user lacks read permission
            continue

    return keyboards


def get_running_pid() -> int | None:
    """Return the PID of the active lock process, or None if not running."""
    if not os.path.exists(PID_FILE):
        return None
    try:
        with open(PID_FILE, "r", encoding="utf-8") as f:
            pid = int(f.read().strip())
        os.kill(pid, 0)  # Verify process is alive (sends no actual signal)
        return pid
    except (ValueError, ProcessLookupError, OSError):
        if os.path.exists(PID_FILE):
            os.remove(PID_FILE)
        return None


def notify_waybar() -> None:
    """Send RTMIN+8 to Waybar so the custom module refreshes immediately."""
    subprocess.run(
        ["pkill", f"-RTMIN+{WAYBAR_SIGNAL}", "waybar"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def hold_lock(device_paths: list[str] | None = None) -> None:
    """
    Keep an exclusive EVIOCGRAB on target keyboards until SIGTERM, SIGINT,
    or SAFETY_TIMEOUT_SECONDS elapses.
    """
    with open(PID_FILE, "w", encoding="utf-8") as f:
        f.write(str(os.getpid()))

    devices: list[InputDevice] = []
    if device_paths:
        for path in device_paths:
            try:
                devices.append(InputDevice(path))
            except OSError:
                continue
    else:
        devices = find_keyboards()

    if not devices:
        if os.path.exists(PID_FILE):
            os.remove(PID_FILE)
        notify_waybar()
        sys.stderr.write("No accessible keyboard devices found.\n")
        sys.exit(1)

    running = True

    def handle_stop(signum: int, frame: Any) -> None:
        nonlocal running
        running = False

    signal.signal(signal.SIGTERM, handle_stop)
    signal.signal(signal.SIGINT, handle_stop)

    grabbed: list[InputDevice] = []
    try:
        for dev in devices:
            try:
                dev.grab()
                grabbed.append(dev)
            except OSError:
                pass

        if not grabbed:
            sys.stderr.write("Failed to grab any keyboard device.\n")
            sys.exit(1)

        notify_waybar()
        start = time.monotonic()
        pressed_keys = set()
        BYPASS_KEYS = {ecodes.KEY_LEFTCTRL, ecodes.KEY_RIGHTALT, ecodes.KEY_ESC}
        count = 0
        with open(COUNT_FILE, "w") as f:
            f.write("0")
        
        while running and (time.monotonic() - start) < SAFETY_TIMEOUT_SECONDS:
            readable, _, _ = select.select(grabbed, [], [], 0.1)
            for dev in readable:
                try:
                    for event in dev.read():
                        if event.type == ecodes.EV_KEY:
                            if event.value == 1:  # key down
                                count += 1
                                with open(COUNT_FILE, "w") as f:
                                    f.write(str(count))
                                pressed_keys.add(event.code)

                                # Emergency bypass: Left Ctrl + Right Alt + ESC
                                if BYPASS_KEYS.issubset(pressed_keys):
                                    running = False
                                    break
                            elif event.value == 0:  # key up
                                pressed_keys.discard(event.code)
                except OSError:
                    continue

    finally:
        for dev in grabbed:
            try:
                dev.ungrab()
            except OSError:
                pass
        for dev in devices:
            dev.close()
        if os.path.exists(PID_FILE):
            os.remove(PID_FILE)
        notify_waybar()


def toggle() -> None:
    """Start the background locker if unlocked, or stop it if locked."""
    pid = get_running_pid()
    if pid is not None:
        os.kill(pid, signal.SIGTERM)
    else:
        subprocess.Popen(
            [sys.executable, os.path.abspath(__file__), "hold"],
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def print_status() -> None:
    """Print Waybar-compatible JSON representing current lock state."""
    locked = get_running_pid() is not None
    if locked:
        payload = {
            "text": "CLEANING",
            "tooltip": "Keyboard locked. Click to unlock (auto-unlocks in 2m).",
            "class": "locked",
        }
    else:
        payload = {
            "text": "KBD",
            "tooltip": "Click to lock keyboard for cleaning.",
            "class": "unlocked",
        }
    print(json.dumps(payload))


def list_detected() -> None:
    """Print JSON list of detected keyboard devices for debugging."""
    keyboards = find_keyboards()
    output = [{"path": dev.path, "name": dev.name} for dev in keyboards]
    for dev in keyboards:
        dev.close()
    print(json.dumps(output, indent=2))


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"

    if cmd == "status":
        print_status()
    elif cmd == "toggle":
        toggle()
    elif cmd == "hold":
        hold_lock(sys.argv[2:] if len(sys.argv) > 2 else None)
    elif cmd == "list":
        list_detected()
    else:
        sys.stderr.write(f"Unknown command: {cmd}\n")
        sys.stderr.write("Usage: cleaner.py [status|toggle|list|hold [device...]]\n")
        sys.exit(2)


if __name__ == "__main__":
    main()