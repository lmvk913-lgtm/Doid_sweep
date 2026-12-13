from dataclasses import dataclass
from typing import Optional

from core.adb_manager import run_adb


@dataclass
class StorageSnapshot:
    total_kb: int
    used_kb: int
    available_kb: int

    @property
    def used_ratio(self) -> float:
        if self.total_kb <= 0:
            return 0.0
        return min(max(self.used_kb / self.total_kb, 0.0), 1.0)


def format_kb(kb: int) -> str:
    """Convert kilobytes into a human-readable MB or GB string."""
    if kb < 1024:
        return f"{kb} KB"
    mb = kb / 1024
    if mb < 1024:
        return f"{mb:.1f} MB"
    gb = mb / 1024
    return f"{gb:.2f} GB"


def get_data_storage(serial: str) -> Optional[StorageSnapshot]:
    """Read /data partition storage metrics from the connected Android device."""
    code, out, _ = run_adb(["shell", "df", "-k", "/data"], serial=serial, timeout=10)
    if code != 0 or not out:
        return None

    lines = [line.strip() for line in out.splitlines() if line.strip()]
    if len(lines) < 2:
        return None

    # Join lines after header in case the filesystem path wraps across lines
    tokens = " ".join(lines[1:]).split()
    if len(tokens) < 4:
        return None

    try:
        total_kb = int(tokens[1])
        used_kb = int(tokens[2])
        available_kb = int(tokens[3])
        return StorageSnapshot(total_kb=total_kb, used_kb=used_kb, available_kb=available_kb)
    except ValueError:
        return None
