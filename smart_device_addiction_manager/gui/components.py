from __future__ import annotations

import customtkinter as ctk

from smart_device_addiction_manager.gui import theme


class StatCard(ctk.CTkFrame):
    def __init__(self, master, title: str, value: str = "-"):
        super().__init__(master)
        self.title_label = ctk.CTkLabel(self, text=title, font=theme.SMALL_FONT)
        self.title_label.pack(anchor="w", padx=12, pady=(10, 4))
        self.value_label = ctk.CTkLabel(self, text=value, font=theme.HEADER_FONT)
        self.value_label.pack(anchor="w", padx=12, pady=(0, 10))

    def set_value(self, value: str) -> None:
        self.value_label.configure(text=value)
