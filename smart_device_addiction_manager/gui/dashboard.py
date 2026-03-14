from __future__ import annotations

from datetime import datetime, timedelta
from tkinter import messagebox

import customtkinter as ctk
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from smart_device_addiction_manager.database.database_manager import DatabaseManager
from smart_device_addiction_manager.gui import theme
from smart_device_addiction_manager.gui.components import StatCard
from smart_device_addiction_manager.gui.limits_page import LimitsPage
from smart_device_addiction_manager.gui.reports_page import ReportsPage
from smart_device_addiction_manager.gui.settings_page import SettingsPage
from smart_device_addiction_manager.gui.usage_page import UsagePage
from smart_device_addiction_manager.services.alert_service import AlertService
from smart_device_addiction_manager.services.prediction_service import PredictionService
from smart_device_addiction_manager.services.productivity_service import ProductivityService
from smart_device_addiction_manager.services.risk_analyzer import RiskAnalyzer
from smart_device_addiction_manager.services.usage_monitor import UsageMonitor
from smart_device_addiction_manager.utils.helpers import format_seconds


class SmartDeviceApp(ctk.CTk):
    def __init__(self, db_manager: DatabaseManager):
        super().__init__()
        self.db_manager = db_manager
        self.title("SMART DEVICE ADDICTION MANAGER")
        self.geometry("1280x760")

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.productivity_service = ProductivityService(db_manager)
        self.risk_analyzer = RiskAnalyzer(self.productivity_service)
        self.prediction_service = PredictionService(db_manager)
        self.alert_service = AlertService(db_manager)
        self.usage_monitor = UsageMonitor(db_manager)
        self.usage_monitor.subscribe(self._on_active_app)

        self._indicator_on = True
        self._current_app = "-"

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self._build_ui()
        self.usage_monitor.start()
        self.after(1000, self._blink_indicator)
        self.after(2000, self.refresh_dashboard)

    def _build_ui(self):
        container = ctk.CTkFrame(self)
        container.pack(fill="both", expand=True, padx=12, pady=12)

        tabs = ctk.CTkTabview(container)
        tabs.pack(fill="both", expand=True)

        dashboard_tab = tabs.add("Dashboard")
        usage_tab = tabs.add("Usage")
        limits_tab = tabs.add("Limits")
        reports_tab = tabs.add("Reports")
        settings_tab = tabs.add("Settings")

        ctk.CTkLabel(dashboard_tab, text="SMART DEVICE ADDICTION MANAGER", font=theme.TITLE_FONT).pack(anchor="w", padx=16, pady=10)

        stats_frame = ctk.CTkFrame(dashboard_tab)
        stats_frame.pack(fill="x", padx=16, pady=8)

        self.total_card = StatCard(stats_frame, "Total Screen Time Today")
        self.total_card.pack(side="left", fill="x", expand=True, padx=6, pady=6)
        self.productivity_card = StatCard(stats_frame, "Productivity Score")
        self.productivity_card.pack(side="left", fill="x", expand=True, padx=6, pady=6)
        self.risk_card = StatCard(stats_frame, "Addiction Risk")
        self.risk_card.pack(side="left", fill="x", expand=True, padx=6, pady=6)
        self.prediction_card = StatCard(stats_frame, "Predicted Next-Day Screen Time")
        self.prediction_card.pack(side="left", fill="x", expand=True, padx=6, pady=6)

        status_row = ctk.CTkFrame(dashboard_tab)
        status_row.pack(fill="x", padx=16, pady=8)
        ctk.CTkLabel(status_row, text="Monitoring Status:", font=theme.TEXT_FONT).pack(side="left", padx=(10, 6), pady=8)
        self.status_dot = ctk.CTkLabel(status_row, text="●", text_color="green", font=("Segoe UI", 18, "bold"))
        self.status_dot.pack(side="left", pady=8)
        self.active_app_label = ctk.CTkLabel(status_row, text="Active app: -", font=theme.TEXT_FONT)
        self.active_app_label.pack(side="left", padx=12, pady=8)

        self.top_apps_box = ctk.CTkTextbox(dashboard_tab, height=130)
        self.top_apps_box.pack(fill="x", padx=16, pady=8)

        self.chart_host = ctk.CTkFrame(dashboard_tab)
        self.chart_host.pack(fill="both", expand=True, padx=16, pady=10)
        self._dashboard_canvas = None

        self.usage_page = UsagePage(usage_tab, self.productivity_service)
        self.usage_page.pack(fill="both", expand=True)

        self.limits_page = LimitsPage(limits_tab, self.db_manager)
        self.limits_page.pack(fill="both", expand=True)

        self.reports_page = ReportsPage(reports_tab, self.db_manager, self.productivity_service)
        self.reports_page.pack(fill="both", expand=True)

        self.settings_page = SettingsPage(settings_tab, self.usage_monitor, self.alert_service)
        self.settings_page.pack(fill="both", expand=True)

    def _on_active_app(self, app_name: str):
        self._current_app = app_name

    def _blink_indicator(self):
        self._indicator_on = not self._indicator_on
        self.status_dot.configure(text_color=("green" if self._indicator_on else "gray"))
        self.after(700, self._blink_indicator)

    def _draw_dashboard_charts(self, app_totals: dict[str, int]) -> None:
        for widget in self.chart_host.winfo_children():
            widget.destroy()

        fig, axes = plt.subplots(2, 2, figsize=(10, 6))

        # app distribution
        if app_totals:
            axes[0, 0].pie(list(app_totals.values()), labels=list(app_totals.keys()), autopct="%1.0f%%")
        axes[0, 0].set_title("Application Usage Distribution")

        # weekly screen time
        dates = [datetime.now().date() - timedelta(days=i) for i in range(6, -1, -1)]
        weekly_totals = []
        productivity_trend = []
        for day in dates:
            d = datetime.combine(day, datetime.min.time())
            total, _ = self.productivity_service.daily_totals(d)
            weekly_totals.append(total)
            productivity_trend.append(self.productivity_service.productivity_score(d))
        axes[0, 1].plot(dates, weekly_totals, marker="o")
        axes[0, 1].set_title("Weekly Usage Trends")
        axes[0, 1].tick_params(axis="x", rotation=30)

        axes[1, 0].plot(dates, productivity_trend, marker="o", color="green")
        axes[1, 0].set_title("Productivity Trends")
        axes[1, 0].set_ylim(0, 100)
        axes[1, 0].tick_params(axis="x", rotation=30)

        # daily screen-time bar via all logs today
        rows = self.db_manager.get_usage_for_day(datetime.now())
        if rows:
            df = pd.DataFrame(rows, columns=rows[0].keys())
            df["hour"] = pd.to_datetime(df["start_time"]).dt.hour
            hourly = df.groupby("hour")["duration"].sum()
            axes[1, 1].bar(hourly.index, hourly.values)
        axes[1, 1].set_title("Daily Screen Time by Hour")

        fig.tight_layout()
        self._dashboard_canvas = FigureCanvasTkAgg(fig, master=self.chart_host)
        self._dashboard_canvas.draw()
        self._dashboard_canvas.get_tk_widget().pack(fill="both", expand=True)

    def refresh_dashboard(self):
        now = datetime.now()
        total, app_totals = self.productivity_service.daily_totals(now)
        prod_score = self.productivity_service.productivity_score(now)
        risk = self.risk_analyzer.analyze(now)
        predicted = self.prediction_service.predict_next_day_screen_time()

        self.total_card.set_value(format_seconds(total))
        self.productivity_card.set_value(f"{prod_score:.1f}%")
        self.risk_card.set_value(f"{risk.level} ({risk.score:.1f})")
        self.prediction_card.set_value(format_seconds(int(predicted)) if predicted else "Need more data")
        self.active_app_label.configure(text=f"Active app: {self._current_app}")

        top_lines = ["Top used applications today:"]
        for app, duration in sorted(app_totals.items(), key=lambda x: x[1], reverse=True)[:5]:
            top_lines.append(f"- {app}: {format_seconds(duration)}")
        if len(top_lines) == 1:
            top_lines.append("No usage logs yet.")
        self.top_apps_box.delete("0.0", "end")
        self.top_apps_box.insert("0.0", "\n".join(top_lines))

        self._draw_dashboard_charts(app_totals)
        self.usage_page.refresh()
        self.limits_page.refresh()

        for violation in self.alert_service.check_violations():
            messagebox.showwarning("Limit exceeded", violation)

        self.after(10000, self.refresh_dashboard)

    def on_close(self):
        try:
            self.usage_monitor.stop()
        except Exception:
            pass
        self.destroy()
