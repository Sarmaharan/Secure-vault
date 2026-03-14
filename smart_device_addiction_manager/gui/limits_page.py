from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox

from smart_device_addiction_manager.gui import theme


class LimitsPage(ctk.CTkFrame):
    def __init__(self, master, db_manager):
        super().__init__(master)
        self.db_manager = db_manager

        ctk.CTkLabel(self, text="App Limits", font=theme.TITLE_FONT).pack(anchor="w", padx=16, pady=12)
        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=16, pady=8)

        ctk.CTkLabel(form, text="App Name", font=theme.TEXT_FONT).grid(row=0, column=0, padx=8, pady=8)
        self.app_entry = ctk.CTkEntry(form)
        self.app_entry.grid(row=0, column=1, padx=8, pady=8)

        ctk.CTkLabel(form, text="Daily Limit (minutes)", font=theme.TEXT_FONT).grid(row=1, column=0, padx=8, pady=8)
        self.limit_entry = ctk.CTkEntry(form)
        self.limit_entry.grid(row=1, column=1, padx=8, pady=8)

        ctk.CTkButton(form, text="Save", command=self.save).grid(row=2, column=0, columnspan=2, padx=8, pady=8)

        self.listbox = ctk.CTkTextbox(self, height=300)
        self.listbox.pack(fill="both", expand=True, padx=16, pady=12)
        self.refresh()

    def save(self):
        app = self.app_entry.get().strip()
        limit = self.limit_entry.get().strip()
        if not app or not limit.isdigit() or int(limit) <= 0:
            messagebox.showwarning("Validation", "Provide valid app and positive limit.")
            return
        self.db_manager.upsert_limit(app, int(limit) * 60)
        self.refresh()

    def refresh(self):
        limits = self.db_manager.get_limits()
        lines = ["Configured limits:"] + [f"- {app}: {seconds // 60} minutes" for app, seconds in limits.items()]
        self.listbox.delete("0.0", "end")
        self.listbox.insert("0.0", "\n".join(lines))
