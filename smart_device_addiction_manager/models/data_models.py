from dataclasses import dataclass
from datetime import datetime


@dataclass
class UsageEntry:
    app_name: str
    start_time: datetime
    end_time: datetime
    duration: int


@dataclass
class RiskResult:
    score: float
    level: str
    message: str
