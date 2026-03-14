from __future__ import annotations

from datetime import datetime

import numpy as np
from sklearn.linear_model import LinearRegression

from smart_device_addiction_manager.database.database_manager import DatabaseManager


class PredictionService:
    def __init__(self, db_manager: DatabaseManager) -> None:
        self.db_manager = db_manager

    def predict_next_day_screen_time(self) -> float | None:
        rows = self.db_manager.get_all_usage()
        if len(rows) < 3:
            return None

        daily_totals: dict[str, int] = {}
        for row in rows:
            day_key = datetime.fromisoformat(row["start_time"]).date().isoformat()
            daily_totals.setdefault(day_key, 0)
            daily_totals[day_key] += int(row["duration"])

        values = list(daily_totals.values())
        if len(values) < 3:
            return None

        x = np.arange(len(values)).reshape(-1, 1)
        y = np.array(values)

        model = LinearRegression()
        model.fit(x, y)
        pred = model.predict(np.array([[len(values)]]))[0]
        return max(0.0, float(pred))
