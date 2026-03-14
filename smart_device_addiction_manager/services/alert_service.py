from __future__ import annotations

import subprocess
from datetime import date, datetime

from smart_device_addiction_manager.database.database_manager import DatabaseManager


class AlertService:
    def __init__(self, db_manager: DatabaseManager) -> None:
        self.db_manager = db_manager
        self.strict_mode = False
        self._today = date.today()
        self._alerted: set[str] = set()
        self._terminated: set[str] = set()

    def set_strict_mode(self, enabled: bool) -> None:
        self.strict_mode = enabled

    def _reset_if_new_day(self) -> None:
        if date.today() != self._today:
            self._today = date.today()
            self._alerted.clear()
            self._terminated.clear()

    def check_violations(self) -> list[str]:
        self._reset_if_new_day()
        limits = self.db_manager.get_limits()
        app_usage = {row["app_name"]: int(row["total_duration"] or 0) for row in self.db_manager.usage_by_app_for_day(datetime.now())}
        violations: list[str] = []

        for app, limit in limits.items():
            used = app_usage.get(app, 0)
            if used > limit and app not in self._alerted:
                violations.append(f"{app} exceeded limit ({used // 60}m/{limit // 60}m)")
                self._alerted.add(app)
                if self.strict_mode and app not in self._terminated:
                    self._terminate_app(app)
                    self._terminated.add(app)
        return violations

    @staticmethod
    def _terminate_app(app_name: str) -> None:
        try:
            subprocess.run(["taskkill", "/F", "/IM", app_name], check=False, capture_output=True)
        except Exception:
            # Best effort only; keep app stable.
            pass
