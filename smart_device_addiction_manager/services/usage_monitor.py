from __future__ import annotations

import ctypes
import os
import threading
import time
from datetime import datetime
from typing import Callable

from smart_device_addiction_manager.database.database_manager import DatabaseManager

user32 = ctypes.windll.user32 if os.name == "nt" else None
kernel32 = ctypes.windll.kernel32 if os.name == "nt" else None
psapi = ctypes.windll.psapi if os.name == "nt" else None


class UsageMonitor:
    def __init__(self, db_manager: DatabaseManager, interval_seconds: int = 10) -> None:
        self.db_manager = db_manager
        self.interval_seconds = interval_seconds
        self.running = False
        self._thread: threading.Thread | None = None
        self._current_app: str | None = None
        self._start_time: datetime | None = None
        self._lock = threading.RLock()
        self._callbacks: list[Callable[[str], None]] = []

    def subscribe(self, callback: Callable[[str], None]) -> None:
        self._callbacks.append(callback)

    def start(self) -> None:
        if self.running:
            return
        self.running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self.running = False
        if self._thread:
            self._thread.join(timeout=2)
        with self._lock:
            self._flush_current()

    def _run(self) -> None:
        while self.running:
            try:
                active = self.get_foreground_app()
                self._process_active_app(active)
            except Exception:
                pass
            time.sleep(self.interval_seconds)

    def _process_active_app(self, active_app: str) -> None:
        now = datetime.now()
        with self._lock:
            if self._current_app is None:
                self._current_app = active_app
                self._start_time = now
            elif active_app != self._current_app:
                self._write_session(now)
                self._current_app = active_app
                self._start_time = now

        for cb in self._callbacks:
            cb(active_app)

    def _write_session(self, end_time: datetime) -> None:
        if not self._current_app or not self._start_time:
            return
        duration = int((end_time - self._start_time).total_seconds())
        if duration > 0:
            self.db_manager.insert_usage_log(self._current_app, self._start_time, end_time, duration)

    def _flush_current(self) -> None:
        self._write_session(datetime.now())
        self._current_app = None
        self._start_time = None

    @staticmethod
    def get_foreground_app() -> str:
        if os.name != "nt" or not user32 or not kernel32 or not psapi:
            return "UnsupportedOS"

        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return "Unknown"

        pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        PROCESS_VM_READ = 0x0010
        handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_VM_READ, False, pid.value)
        if not handle:
            return "Unknown"

        try:
            exe_name = (ctypes.c_char * 260)()
            if psapi.GetModuleBaseNameA(handle, None, exe_name, 260) > 0:
                return exe_name.value.decode(errors="ignore") or "Unknown"
            return "Unknown"
        finally:
            kernel32.CloseHandle(handle)
