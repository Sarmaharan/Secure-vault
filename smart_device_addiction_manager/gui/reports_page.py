from __future__ import annotations

from datetime import datetime, timedelta

import customtkinter as ctk
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from smart_device_addiction_manager.gui import theme


class ReportsPage(ctk.CTkFrame):
    def __init__(self, master, db_manager, productivity_service):
        super().__init__(master)
        self.db_manager = db_manager
        self.productivity_service = productivity_service

        ctk.CTkLabel(self, text="Reports", font=theme.TITLE_FONT).pack(anchor="w", padx=16, pady=12)

        controls = ctk.CTkFrame(self)
        controls.pack(fill="x", padx=16, pady=6)
        ctk.CTkLabel(controls, text="Date (YYYY-MM-DD)").pack(side="left", padx=8)
        self.date_entry = ctk.CTkEntry(controls, width=140)
        self.date_entry.pack(side="left", padx=8)
        ctk.CTkButton(controls, text="Load Date", command=self.load_date).pack(side="left", padx=8)

        ctk.CTkLabel(controls, text="Month (YYYY-MM)").pack(side="left", padx=8)
        self.month_entry = ctk.CTkEntry(controls, width=120)
        self.month_entry.pack(side="left", padx=8)
        ctk.CTkButton(controls, text="Load Month", command=self.load_month).pack(side="left", padx=8)

        self.chart_frame = ctk.CTkFrame(self)
        self.chart_frame.pack(fill="both", expand=True, padx=16, pady=10)
        self._canvas = None

    def _draw_figure(self, fig):
        if self._canvas:
            self._canvas.get_tk_widget().destroy()
        self._canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        self._canvas.draw()
        self._canvas.get_tk_widget().pack(fill="both", expand=True)

    def load_date(self):
        try:
            target = datetime.strptime(self.date_entry.get().strip(), "%Y-%m-%d")
        except ValueError:
            return
        _, apps = self.productivity_service.daily_totals(target)
        fig, ax = plt.subplots(1, 1, figsize=(7, 4))
        if apps:
            ax.pie(list(apps.values()), labels=list(apps.keys()), autopct="%1.1f%%")
            ax.set_title("Application Usage Distribution")
        else:
            ax.text(0.5, 0.5, "No data", ha="center")
        self._draw_figure(fig)

    def load_month(self):
        try:
            start = datetime.strptime(self.month_entry.get().strip() + "-01", "%Y-%m-%d")
        except ValueError:
            return

        end = (start.replace(day=28) + timedelta(days=4)).replace(day=1)
        rows = self.db_manager.get_usage_for_range(start.isoformat(), end.isoformat())
        if not rows:
            fig, ax = plt.subplots(1, 1, figsize=(7, 4))
            ax.text(0.5, 0.5, "No data", ha="center")
            self._draw_figure(fig)
            return

        df = pd.DataFrame(rows, columns=rows[0].keys())
        df["start_time"] = pd.to_datetime(df["start_time"])
        daily = df.groupby(df["start_time"].dt.date)["duration"].sum()

        fig, ax = plt.subplots(1, 1, figsize=(7, 4))
        ax.plot(daily.index, daily.values, marker="o")
        ax.set_title("Daily Screen Time Trend")
        ax.set_ylabel("Seconds")
        ax.tick_params(axis="x", rotation=45)
        self._draw_figure(fig)
