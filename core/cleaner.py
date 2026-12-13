import time
from dataclasses import dataclass
from typing import Callable, Optional

from core.adb_manager import run_adb
from core.storage import StorageSnapshot, format_kb, get_data_storage


@dataclass
class CleanResult:
    success: bool
    message: str
    before: Optional[StorageSnapshot] = None
    after: Optional[StorageSnapshot] = None
    freed_kb: int = 0


def trim_all_caches(
    serial: str,
    log_callback: Optional[Callable[[str], None]] = None,
) -> CleanResult:
    """
    Trigger Android's native `pm trim-caches` command to clear non-essential
    application cache across all installed apps without root access.
    """
    def log(msg: str) -> None:
        if log_callback:
            log_callback(msg)

    log("Reading current /data partition storage...")
    before = get_data_storage(serial)
    if before:
        log(f"Free space before cleanup: {format_kb(before.available_kb)}")
    else:
        log("Warning: Could not read pre-clean storage stats. Continuing cleanup...")

    log("Executing: adb shell pm trim-caches 999G")
    code, out, err = run_adb(["shell", "pm", "trim-caches", "999G"], serial=serial, timeout=60)

    # Fallback for older or OEM-modified Android builds that expect raw byte counts
    if code != 0:
        log("Retrying with byte-format threshold (999999999999)...")
        code, out, err = run_adb(
            ["shell", "pm", "trim-caches", "999999999999"],
            serial=serial,
            timeout=60,
        )

    if code != 0:
        error_text = err or out or "pm trim-caches failed."
        log(f"Cleanup failed: {error_text}")
        return CleanResult(success=False, message=error_text, before=before)

    log("Waiting for Android filesystem stats to refresh...")
    time.sleep(1.5)

    after = get_data_storage(serial)
    freed_kb = 0
    if before and after:
        freed_kb = max(0, after.available_kb - before.available_kb)
        log(f"Free space after cleanup: {format_kb(after.available_kb)}")
        log(f"Total space reclaimed: {format_kb(freed_kb)}")

    summary = (
        f"Cleanup complete! Reclaimed {format_kb(freed_kb)}."
        if freed_kb > 0
        else "Cleanup complete! Caches were already minimal or freshly cleared."
    )
    return CleanResult(
        success=True,
        message=summary,
        before=before,
        after=after,
        freed_kb=freed_kb,
    )
