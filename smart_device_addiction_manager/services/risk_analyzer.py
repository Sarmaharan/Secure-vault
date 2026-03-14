from __future__ import annotations

from datetime import datetime

from smart_device_addiction_manager.models.data_models import RiskResult
from smart_device_addiction_manager.services.productivity_service import ProductivityService


class RiskAnalyzer:
    def __init__(self, productivity_service: ProductivityService) -> None:
        self.productivity_service = productivity_service

    def analyze(self, day: datetime) -> RiskResult:
        total, _ = self.productivity_service.daily_totals(day)
        prod_score = self.productivity_service.productivity_score(day)

        usage_component = min(100, (total / 3600) * 8)
        productivity_penalty = max(0, 100 - prod_score)
        score = round((usage_component * 0.7) + (productivity_penalty * 0.3), 2)

        if score >= 70:
            level = "High"
            msg = "Excessive usage pattern detected. Reduce non-productive screen time."
        elif score >= 40:
            level = "Moderate"
            msg = "Moderate addiction risk. Consider structured breaks."
        else:
            level = "Low"
            msg = "Healthy usage pattern. Keep balanced routines."

        return RiskResult(score=score, level=level, message=msg)
