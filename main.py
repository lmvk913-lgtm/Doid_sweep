import argparse
import sys

from core.adb_manager import connect_wireless, is_adb_installed, list_devices
from core.cleaner import trim_all_caches


def run_cli(serial: str | None = None, connect_addr: str | None = None) -> int:
    if not is_adb_installed():
        print("Error: ADB is not installed or not in PATH.")
        return 1

    if connect_addr:
        ok, msg = connect_wireless(connect_addr)
        print(msg)
        if not ok:
            return 1

    devices = list_devices()
    authorized = [d for d in devices if d.status == "device"]

    if not authorized:
        print("No authorized Android device found. Enable USB Debugging and try again.")
        return 1

    target = next((d for d in authorized if d.serial == serial), None) if serial else authorized[0]
    if not target:
        print(f"Device '{serial}' not found.")
        return 1

    print(f"Target Device: {target.display_name} (Android {target.android_version}) [{target.serial}]")
    result = trim_all_caches(target.serial, log_callback=print)
    print(f"\nResult: {result.message}")
    return 0 if result.success else 1


def main() -> None:
    parser = argparse.ArgumentParser(
        description="DroidSweep — 1-Click Android App Cache Cleaner via ADB"
    )
    parser.add_argument("--cli", action="store_true", help="Run in headless command-line mode")
    parser.add_argument("--serial", type=str, default=None, help="Target specific ADB device serial")
    parser.add_argument(
        "--connect",
        type=str,
        default=None,
        help="Connect via Wireless ADB before cleaning (IP:PORT)",
    )
    args = parser.parse_args()

    if args.cli or args.connect:
        sys.exit(run_cli(serial=args.serial, connect_addr=args.connect))

    from ui.app_window import DroidSweepApp

    app = DroidSweepApp()
    app.mainloop()


if __name__ == "__main__":
    main()
