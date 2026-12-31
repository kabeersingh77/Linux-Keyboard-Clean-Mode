# Linux Keyboard Clean Mode

A lightweight Wayland-friendly utility for locking keyboard input while cleaning your laptop or desktop keyboard. Includes a minimal monochrome tray icon for **GNOME** (with autostart) and optional module configs for **Waybar**.

## Features

- Locks keyboard input using `python-evdev` so you can wipe keys without typing random text.
- Minimal white keyboard tray icon in the GNOME top bar that switches to a padlock icon when locked.
- Optional `ui/waybar/` configuration and styling for Sway/Hyprland/Waybar users.
- One-command install and uninstall scripts with GNOME login autostart.

## ​Why This Is Practical

​Normally, the easiest way to clean a keyboard is to unplug it or shut down the computer. That isn't always an option—especially if you're in the middle of a long compile, running a server, rendering a file, downloading something large, or working with dozens of tabs and terminals open on a laptop with a built-in keyboard.
​Wiping down a live keyboard can easily lead to:
​Accidentally sending half-written emails or chat messages
​Triggering unwanted shortcuts (closing tabs, killing terminal processes, switching workspaces, or locking the screen)
​Typing random characters into an open code file or command line
​Linux-Keyboard-Clean-Mode lets you lock keyboard input in one click while keeping your entire system running untouched—so you can clean your keys and get right back to work without restarting anything.

## Requirements

- Linux (Fedora / Debian / Ubuntu)
- Python 3
- System packages installed automatically by `install.sh`:
  - `python3-gobject`, `gtk3`, `libappindicator-gtk3`, `gnome-shell-extension-appindicator` (Fedora)
  - `python3-venv`, `python3-gi`, `gir1.2-gtk-3.0`, `gir1.2-ayatanaappindicator3-0.1`, `gnome-shell-extension-appindicator` (Debian/Ubuntu)
- Python dependency: `evdev` (installed into `.venv` by `install.sh`)

## Installation

```bash
git clone [https://github.com/kabeersingh77/Linux-Keyboard-Clean-Mode.git](https://github.com/kabeersingh77/Linux-Keyboard-Clean-Mode.git)
cd Linux-Keyboard-Clean-Mode
./install.sh
```

> **First-time GNOME users:** If the AppIndicator extension was just installed, log out and log back in once so GNOME Shell loads the top-bar icon.

### Waybar Users (Optional)

Copy or adapt the snippets inside `ui/waybar/` (`config.jsonc` and `style.css`) into your Waybar configuration.

## Usage

- Click the keyboard icon in the GNOME top bar and select **Lock Keyboard (Clean Mode)** to lock input.
- Click it again to unlock.
- The tray icon starts automatically on login via `~/.config/autostart/Linux-Keyboard-Clean-Mode.desktop`.

## Uninstall

```bash
./uninstall.sh
```

This stops the tray icon and removes the autostart entry. You can then delete the cloned folder.

## License

Licensed under the [MIT License](LICENSE).
