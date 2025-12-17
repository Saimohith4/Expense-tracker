import tkinter as tk
from tkinter import ttk


class StatCard(ttk.Frame):
    def __init__(self, master, title, value="0.00", color="#333", *args, **kwargs):
        super().__init__(master, *args, **kwargs)

        self.value_var = tk.StringVar(value=value)

        self.configure(padding=12, relief="ridge")

        ttk.Label(
            self, text=title, font=("Segoe UI", 10)
        ).pack(anchor="w")

        ttk.Label(
            self,
            textvariable=self.value_var,
            font=("Segoe UI", 14, "bold"),
            foreground=color,
        ).pack(anchor="w")

    def set_value(self, text):
        self.value_var.set(text)
