# Doid_sweep
Cross-platform Python desktop tool that leverages Android's native pm trim-caches over USB/Wireless ADB to purge non-essential app caches safely without root access. android, adb, python, cache-cleaner, customtkinter, desktop-app, cli-tool, android-utility
# DroidSweep

**1-Click Android App Cache Cleaner via ADB — No Root Required.**

Clearing cached data on Android normally requires opening each app's info page one by one. **DroidSweep** solves this with a clean desktop GUI and CLI utility that triggers Android's native `pm trim-caches` command over USB or Wireless ADB to reclaim cache storage across all installed apps in a single click.

---

## Why ADB Instead of a Regular Android App?

Starting with **Android 8.0 (Oreo)**, Google restricted the `CLEAR_APP_CACHE` permission exclusively to system-signed applications. Because of Android's security sandbox, third-party apps cannot directly purge caches belonging to other apps without resorting to fragile Accessibility auto-clicking hacks or root access.

DroidSweep leverages **ADB shell privileges** (`pm trim-caches`), which works reliably across stock Android, HyperOS/MIUI, One UI, and OxygenOS without modifying the OS or touching personal app data.

---

## Features

- **1-Click Global Cache Cleanup:** Safely clears non-essential cache across all apps without logging you out or deleting user data.
- **Before & After Storage Metrics:** Reads `/data` partition stats before and after cleanup to report exact space reclaimed.
- **Auto Device Detection:** Automatically detects connected Android device model, OS version, and ADB authorization status.
- **Wireless ADB Support:** Connect and clean over Wi-Fi (`IP:PORT`) without keeping a USB cable plugged in.
- **Modern Dark GUI + CLI Mode:** Built with `CustomTkinter` for everyday use, plus a `--cli` flag for scripting and power users.

---

## Prerequisites

1. **Python 3.10+**
2. **Android Platform Tools (`adb`)** installed and added to your system `PATH`.
   - Download from [Android Developer Platform Tools](https://developer.android.com/tools/releases/platform-tools).
3. **USB Debugging enabled** on your Android phone:
   - Go to **Settings -> About Phone** and tap **Build Number / OS Version** 7 times.
   - Go to **Settings -> Developer Options** and enable **USB Debugging**.

---

## Installation & Usage

```bash
# 1. Clone the repository
git clone [https://github.com/](https://github.com/)<your-username>/droid-sweep.git
cd droid-sweep

# 2. Create a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the Desktop GUI
python main.py
