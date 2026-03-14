from __future__ import annotations

from datetime import datetime


def format_seconds(seconds: int) -> str:
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    return f"{hours}h {minutes}m"


def parse_iso(value: str) -> datetime:
    return datetime.fromisoformat(value)
