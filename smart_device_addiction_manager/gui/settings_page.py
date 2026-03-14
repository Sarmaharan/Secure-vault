from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox

from smart_device_addiction_manager.gui import theme


class SettingsPage(ctk.CTkFrame):
    def __init__(self, master, usage_monitor, alert_service):
        super().__init__(master)
        self.usage_monitor = usage_monitor
        self.alert_service = alert_service

        ctk.CTkLabel(self, text="Settings", font=theme.TITLE_FONT).pack(anchor="w", padx=16, pady=12)

        monitor_group = ctk.CTkFrame(self)
        monitor_group.pack(fill="x", padx=16, pady=8)
        ctk.CTkLabel(monitor_group, text="Monitoring Settings", font=theme.HEADER_FONT).pack(anchor="w", padx=10, pady=8)
        self.interval_entry = ctk.CTkEntry(monitor_group)
        self.interval_entry.insert(0, str(self.usage_monitor.interval_seconds))
        self.interval_entry.pack(anchor="w", padx=10, pady=8)

        alert_group = ctk.CTkFrame(self)
        alert_group.pack(fill="x", padx=16, pady=8)
        ctk.CTkLabel(alert_group, text="Alert Settings", font=theme.HEADER_FONT).pack(anchor="w", padx=10, pady=8)
        self.strict_switch = ctk.CTkSwitch(alert_group, text="Enable strict mode (terminate app on violation)")
        self.strict_switch.pack(anchor="w", padx=10, pady=8)

        data_group = ctk.CTkFrame(self)
        data_group.pack(fill="x", padx=16, pady=8)
        ctk.CTkLabel(data_group, text="Data Settings", font=theme.HEADER_FONT).pack(anchor="w", padx=10, pady=8)
        ctk.CTkLabel(data_group, text="Usage logs are stored in SQLite.", font=theme.TEXT_FONT).pack(anchor="w", padx=10, pady=8)

        ctk.CTkButton(self, text="Save Settings", command=self.save).pack(pady=12)

    def save(self):
        interval_str = self.interval_entry.get().strip()
        if not interval_str.isdigit() or int(interval_str) <= 0:
            messagebox.showwarning("Validation", "Monitoring interval must be a positive integer.")
            return

        self.usage_monitor.interval_seconds = int(interval_str)
        self.alert_service.set_strict_mode(bool(self.strict_switch.get()))
        messagebox.showinfo("Saved", "Settings updated successfully.")
