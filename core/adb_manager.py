import shutil
import subprocess
import sys
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass
class DeviceInfo:
    serial: str
    status: str
    manufacturer: str = "Unknown"
    model: str = "Unknown"
    android_version: str = "Unknown"

    @property
    def display_name(self) -> str:
        if self.manufacturer.lower() in self.model.lower():
            return self.model
        return f"{self.manufacturer} {self.model}".strip()


def _get_creation_flags() -> int:
    if sys.platform == "win32":
        return subprocess.CREATE_NO_WINDOW
    return 0


def is_adb_installed() -> bool:
    return shutil.which("adb") is not None


def run_adb(args: List[str], serial: Optional[str] = None, timeout: int = 20) -> Tuple[int, str, str]:
    """Run an ADB command and return (returncode, stdout, stderr)."""
    if not is_adb_installed():
        return (
            127,
            "",
            "ADB not found in PATH. Install Android Platform Tools and add adb to PATH.",
        )

    cmd = ["adb"]
    if serial:
        cmd.extend(["-s", serial])
    cmd.extend(args)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=_get_creation_flags(),
        )
        return result.returncode, result.stdout.strip(), result.stderr.strip()
    except subprocess.TimeoutExpired:
        return 124, "", "ADB command timed out. Check your USB/Wi-Fi connection."
    except Exception as exc:
        return 1, "", str(exc)


def list_devices() -> List[DeviceInfo]:
    """Return all devices detected by ADB."""
    code, out, _ = run_adb(["devices"])
    if code != 0:
        return []

    devices: List[DeviceInfo] = []
    for line in out.splitlines()[1:]:
        parts = line.strip().split()
        if len(parts) >= 2:
            serial, status = parts[0], parts[1]
            info = DeviceInfo(serial=serial, status=status)
            if status == "device":
                populate_device_metadata(info)
            devices.append(info)
    return devices


def populate_device_metadata(device: DeviceInfo) -> None:
    """Fetch manufacturer, model, and Android version for an authorized device."""
    props = {
        "manufacturer": "ro.product.manufacturer",
        "model": "ro.product.model",
        "android_version": "ro.build.version.release",
    }
    for attr, prop in props.items():
        code, out, _ = run_adb(["shell", "getprop", prop], serial=device.serial, timeout=5)
        if code == 0 and out:
            setattr(device, attr, out.strip())


def connect_wireless(address: str) -> Tuple[bool, str]:
    """Connect to an Android device over Wireless ADB (IP:PORT)."""
    cleaned = address.strip()
    if not cleaned:
        return False, "Enter an IP:PORT address (example: 192.168.1.15:5555)."

    code, out, err = run_adb(["connect", cleaned], timeout=10)
    message = out or err
    if code == 0 and ("connected to" in message.lower() or "already connected" in message.lower()):
        return True, message
    return False, message or "Failed to connect via Wireless ADB."
