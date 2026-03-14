from __future__ import annotations

from datetime import datetime

from smart_device_addiction_manager.database.database_manager import DatabaseManager


class ProductivityService:
    PRODUCTIVE_KEYWORDS = {"code", "pycharm", "vscode", "excel", "word", "terminal", "notepad"}

    def __init__(self, db_manager: DatabaseManager) -> None:
        self.db_manager = db_manager

    def daily_totals(self, day: datetime) -> tuple[int, dict[str, int]]:
        rows = self.db_manager.usage_by_app_for_day(day)
        app_totals = {row["app_name"]: int(row["total_duration"] or 0) for row in rows}
        return sum(app_totals.values()), app_totals

    def productivity_score(self, day: datetime) -> float:
        total, app_totals = self.daily_totals(day)
        if total == 0:
            return 100.0
        productive = 0
        for app, duration in app_totals.items():
            if any(keyword in app.lower() for keyword in self.PRODUCTIVE_KEYWORDS):
                productive += duration
        return round((productive / total) * 100, 2)
