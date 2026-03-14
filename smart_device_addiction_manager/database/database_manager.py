from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from threading import RLock
from typing import Iterable


class DatabaseManager:
    def __init__(self, db_path: str | None = None) -> None:
        self.db_path = db_path or str(Path("smart_device_addiction_manager.db").resolve())
        self._lock = RLock()

    @contextmanager
    def connection(self):
        conn = sqlite3.connect(self.db_path, timeout=30)
        try:
            conn.row_factory = sqlite3.Row
            yield conn
            conn.commit()
        finally:
            conn.close()

    def initialize(self) -> None:
        with self._lock, self.connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS usage_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    app_name TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT NOT NULL,
                    duration INTEGER NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS app_limits (
                    app_name TEXT PRIMARY KEY,
                    daily_limit INTEGER NOT NULL
                )
                """
            )

    def insert_usage_log(self, app_name: str, start_time: datetime, end_time: datetime, duration: int) -> None:
        with self._lock, self.connection() as conn:
            conn.execute(
                "INSERT INTO usage_logs(app_name, start_time, end_time, duration) VALUES (?, ?, ?, ?)",
                (app_name, start_time.isoformat(), end_time.isoformat(), duration),
            )

    def get_usage_for_range(self, start_iso: str, end_iso: str) -> list[sqlite3.Row]:
        with self._lock, self.connection() as conn:
            rows = conn.execute(
                """
                SELECT * FROM usage_logs
                WHERE start_time >= ? AND end_time <= ?
                ORDER BY start_time ASC
                """,
                (start_iso, end_iso),
            ).fetchall()
            return rows

    def get_usage_for_day(self, day: datetime) -> list[sqlite3.Row]:
        start = day.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
        end = day.replace(hour=23, minute=59, second=59, microsecond=999999).isoformat()
        return self.get_usage_for_range(start, end)

    def get_all_usage(self) -> list[sqlite3.Row]:
        with self._lock, self.connection() as conn:
            return conn.execute("SELECT * FROM usage_logs ORDER BY start_time ASC").fetchall()

    def upsert_limit(self, app_name: str, daily_limit: int) -> None:
        with self._lock, self.connection() as conn:
            conn.execute(
                """
                INSERT INTO app_limits(app_name, daily_limit)
                VALUES (?, ?)
                ON CONFLICT(app_name) DO UPDATE SET daily_limit=excluded.daily_limit
                """,
                (app_name, daily_limit),
            )

    def get_limits(self) -> dict[str, int]:
        with self._lock, self.connection() as conn:
            rows = conn.execute("SELECT app_name, daily_limit FROM app_limits").fetchall()
            return {row["app_name"]: row["daily_limit"] for row in rows}

    def delete_limit(self, app_name: str) -> None:
        with self._lock, self.connection() as conn:
            conn.execute("DELETE FROM app_limits WHERE app_name=?", (app_name,))

    def usage_by_app_for_day(self, day: datetime) -> Iterable[sqlite3.Row]:
        start = day.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
        end = day.replace(hour=23, minute=59, second=59, microsecond=999999).isoformat()
        with self._lock, self.connection() as conn:
            return conn.execute(
                """
                SELECT app_name, SUM(duration) AS total_duration
                FROM usage_logs
                WHERE start_time >= ? AND end_time <= ?
                GROUP BY app_name
                ORDER BY total_duration DESC
                """,
                (start, end),
            ).fetchall()
