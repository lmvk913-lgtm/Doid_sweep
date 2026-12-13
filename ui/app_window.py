import datetime
import threading
from typing import Optional

import customtkinter as ctk

from core.adb_manager import DeviceInfo, connect_wireless, is_adb_installed, list_devices
from core.cleaner import CleanResult, trim_all_caches
from core.storage import StorageSnapshot, format_kb, get_data_storage

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class DroidSweepApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("DroidSweep — 1-Click Android Cache Cleaner")
        self.geometry("680x580")
        self.minsize(640, 540)

        self.active_device: Optional[DeviceInfo] = None
        self.is_busy: bool = False

        self._build_layout()
        self.after(200, self.refresh_devices)

    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=24, pady=(20, 10), sticky="ew")
        header_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_frame,
            text="DroidSweep",
            font=ctk.CTkFont(size=26, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header_frame,
            text="1-Click Android App Cache Cleaner via ADB (No Root Required)",
            font=ctk.CTkFont(size=13),
            text_color="gray70",
        ).grid(row=1, column=0, sticky="w")

        # Device Card
        device_card = ctk.CTkFrame(self, corner_radius=12)
        device_card.grid(row=1, column=0, padx=24, pady=8, sticky="ew")
        device_card.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(device_card, fg_color="transparent")
        top_row.grid(row=0, column=0, padx=16, pady=(14, 6), sticky="ew")
        top_row.grid_columnconfigure(0, weight=1)

        self.device_label = ctk.CTkLabel(
            top_row,
            text="Checking for connected devices...",
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.device_label.grid(row=0, column=0, sticky="w")

        self.refresh_btn = ctk.CTkButton(
            top_row,
            text="Refresh",
            width=90,
            height=30,
            command=self.refresh_devices,
        )
        self.refresh_btn.grid(row=0, column=1, sticky="e")

        self.device_sub_label = ctk.CTkLabel(
            device_card,
            text="Connect your Android phone with USB Debugging enabled.",
            font=ctk.CTkFont(size=12),
            text_color="gray70",
        )
        self.device_sub_label.grid(row=1, column=0, padx=16, pady=(0, 8), sticky="w")

        self.storage_bar = ctk.CTkProgressBar(device_card, height=10)
        self.storage_bar.set(0)
        self.storage_bar.grid(row=2, column=0, padx=16, pady=(2, 6), sticky="ew")

        self.storage_label = ctk.CTkLabel(
            device_card,
            text="Storage: --",
            font=ctk.CTkFont(size=12),
            text_color="gray75",
        )
        self.storage_label.grid(row=3, column=0, padx=16, pady=(0, 14), sticky="w")

        # Wireless ADB Bar
        wifi_frame = ctk.CTkFrame(self, corner_radius=12)
        wifi_frame.grid(row=2, column=0, padx=24, pady=8, sticky="ew")
        wifi_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            wifi_frame,
            text="Wireless ADB:",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=0, padx=(16, 10), pady=12)

        self.wifi_entry = ctk.CTkEntry(
            wifi_frame,
            placeholder_text="192.168.1.15:5555",
        )
        self.wifi_entry.grid(row=0, column=1, padx=6, pady=12, sticky="ew")

        self.wifi_btn = ctk.CTkButton(
            wifi_frame,
            text="Connect",
            width=100,
            command=self.handle_wireless_connect,
        )
        self.wifi_btn.grid(row=0, column=2, padx=(6, 16), pady=12)

        # Primary Action Button + Result Label
        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        action_frame.grid(row=3, column=0, padx=24, pady=10, sticky="ew")
        action_frame.grid_columnconfigure(0, weight=1)

        self.clean_btn = ctk.CTkButton(
            action_frame,
            text="Clear All App Caches (1-Click)",
            height=46,
            font=ctk.CTkFont(size=15, weight="bold"),
            state="disabled",
            command=self.handle_clean,
        )
        self.clean_btn.grid(row=0, column=0, sticky="ew")

        self.result_label = ctk.CTkLabel(
            action_frame,
            text="",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#4ADE80",
        )
        self.result_label.grid(row=1, column=0, pady=(8, 0))

        # Live Activity Console
        console_frame = ctk.CTkFrame(self, corner_radius=12)
        console_frame.grid(row=4, column=0, padx=24, pady=(4, 20), sticky="nsew")
        console_frame.grid_columnconfigure(0, weight=1)
        console_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            console_frame,
            text="Activity Log",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="gray75",
        ).grid(row=0, column=0, padx=14, pady=(10, 4), sticky="w")

        self.console = ctk.CTkTextbox(
            console_frame,
            font=ctk.CTkFont(family="Consolas", size=12),
            state="disabled",
        )
        self.console.grid(row=1, column=0, padx=14, pady=(0, 14), sticky="nsew")

    def log(self, message: str) -> None:
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        line = f"[{timestamp}] {message}\n"

        def _append() -> None:
            self.console.configure(state="normal")
            self.console.insert("end", line)
            self.console.see("end")
            self.console.configure(state="disabled")

        self.after(0, _append)

    def _set_busy(self, busy: bool) -> None:
        self.is_busy = busy
        state = "disabled" if busy else "normal"
        self.refresh_btn.configure(state=state)
        self.wifi_btn.configure(state=state)
        if busy or not self.active_device:
            self.clean_btn.configure(state="disabled")
        else:
            self.clean_btn.configure(state="normal")

    def refresh_devices(self) -> None:
        if self.is_busy:
            return
        self._set_busy(True)
        self.result_label.configure(text="")
        self.log("Scanning for ADB devices...")

        def _worker() -> None:
            if not is_adb_installed():
                self.after(0, self._show_adb_missing)
                return

            devices = list_devices()
            if not devices:
                self.after(0, lambda: self._update_device_ui(None, None, "No Android device detected."))
                return

            authorized = next((d for d in devices if d.status == "device"), None)
            if not authorized:
                first = devices[0]
                msg = f"Device {first.serial} is '{first.status}'. Tap 'Allow USB Debugging' on your phone."
                self.after(0, lambda: self._update_device_ui(None, None, msg))
                return

            storage = get_data_storage(authorized.serial)
            self.after(0, lambda: self._update_device_ui(authorized, storage, ""))

        threading.Thread(target=_worker, daemon=True).start()

    def _show_adb_missing(self) -> None:
        self.active_device = None
        self.device_label.configure(text="ADB Not Found")
        self.device_sub_label.configure(
            text="Install Android Platform Tools and add 'adb' to your system PATH."
        )
        self.storage_bar.set(0)
        self.storage_label.configure(text="Storage: --")
        self.log("Error: 'adb' command not found in PATH.")
        self._set_busy(False)

    def _update_device_ui(
        self,
        device: Optional[DeviceInfo],
        storage: Optional[StorageSnapshot],
        status_msg: str,
    ) -> None:
        self.active_device = device
        if not device:
            self.device_label.configure(text="No Authorized Device")
            self.device_sub_label.configure(text=status_msg)
            self.storage_bar.set(0)
            self.storage_label.configure(text="Storage: --")
            self.log(status_msg)
        else:
            self.device_label.configure(text=f"{device.display_name} (Android {device.android_version})")
            self.device_sub_label.configure(text=f"Serial: {device.serial}  |  Status: Connected")
            self._apply_storage(storage)
            self.log(f"Connected: {device.display_name} [{device.serial}]")

        self._set_busy(False)

    def _apply_storage(self, storage: Optional[StorageSnapshot]) -> None:
        if not storage:
            self.storage_bar.set(0)
            self.storage_label.configure(text="Storage: Unable to read /data partition")
            return

        self.storage_bar.set(storage.used_ratio)
        self.storage_label.configure(
            text=(
                f"Used: {format_kb(storage.used_kb)} / {format_kb(storage.total_kb)}   "
                f"•   Free: {format_kb(storage.available_kb)}"
            )
        )

    def handle_wireless_connect(self) -> None:
        if self.is_busy:
            return
        address = self.wifi_entry.get().strip()
        self._set_busy(True)
        self.log(f"Connecting wirelessly to {address}...")

        def _worker() -> None:
            ok, msg = connect_wireless(address)
            self.log(msg)
            self.after(0, lambda: self._finish_wireless(ok))

        threading.Thread(target=_worker, daemon=True).start()

    def _finish_wireless(self, ok: bool) -> None:
        self._set_busy(False)
        if ok:
            self.refresh_devices()

    def handle_clean(self) -> None:
        if self.is_busy or not self.active_device:
            return

        serial = self.active_device.serial
        self._set_busy(True)
        self.clean_btn.configure(text="Cleaning App Caches...")
        self.result_label.configure(text="")

        def _worker() -> None:
            result = trim_all_caches(serial, log_callback=self.log)
            self.after(0, lambda: self._finish_clean(result))

        threading.Thread(target=_worker, daemon=True).start()

    def _finish_clean(self, result: CleanResult) -> None:
        self.clean_btn.configure(text="Clear All App Caches (1-Click)")
        if result.after:
            self._apply_storage(result.after)

        color = "#4ADE80" if result.success else "#F87171"
        self.result_label.configure(text=result.message, text_color=color)
        self._set_busy(False)
