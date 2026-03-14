from __future__ import annotations

from datetime import datetime

import customtkinter as ctk

from smart_device_addiction_manager.gui import theme
from smart_device_addiction_manager.utils.helpers import format_seconds


class UsagePage(ctk.CTkFrame):
    def __init__(self, master, productivity_service):
        super().__init__(master)
        self.productivity_service = productivity_service
        ctk.CTkLabel(self, text="Usage Analytics", font=theme.TITLE_FONT).pack(anchor="w", padx=16, pady=12)
        self.text = ctk.CTkTextbox(self, height=380)
        self.text.pack(fill="both", expand=True, padx=16, pady=12)
        self.refresh()

    def refresh(self):
        total, apps = self.productivity_service.daily_totals(datetime.now())
        lines = [f"Total screen time today: {format_seconds(total)}", "", "Per app usage:"]
        for app, duration in apps.items():
            lines.append(f"- {app}: {format_seconds(duration)}")
        if not apps:
            lines.append("No usage data yet.")
        self.text.delete("0.0", "end")
        self.text.insert("0.0", "\n".join(lines))
