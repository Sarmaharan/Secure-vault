# SMART DEVICE ADDICTION MANAGER

SMART DEVICE ADDICTION MANAGER is a modular Python desktop application that helps users monitor and control their computer usage patterns.

## Features

- App usage tracking (foreground app detection every 10 seconds)
- Screen time analytics (daily totals, app breakdown, top apps)
- Addiction risk analysis (risk score and usage classification)
- AI usage prediction (Linear Regression forecast for next-day screen time)
- Usage limits and alerts (optional strict termination mode)
- Date and month based reports with matplotlib charts
- Background monitoring indicator with blinking status on dashboard

## Architecture

- `gui/` - CustomTkinter UI pages and dashboard
- `services/` - Monitoring, analytics, prediction, risk, and alerts
- `database/` - SQLite database manager and queries
- `models/` - Dataclasses for domain results
- `utils/` - Shared helper utilities

## Database Tables

- `usage_logs` (`id`, `app_name`, `start_time`, `end_time`, `duration`)
- `app_limits` (`app_name`, `daily_limit`)

## Run

```bash
pip install -r requirements.txt
python main.py
```

## Notes

- The app is designed for Windows foreground process detection via `ctypes`.
- On non-Windows systems, active app detection gracefully falls back to `UnsupportedOS`.
