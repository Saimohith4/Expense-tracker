import tkinter as tk
from tkinter import ttk, messagebox

from utils.theme import ThemeManager
from utils.app_settings import save_settings, load_settings


def open_settings_window(master):
    SettingsWindow(master)


class SettingsWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)

        self.master = master
        self.title("Settings")
        self.geometry("420x380")
        self.resizable(False, False)

        settings = load_settings()

        self.theme_var = tk.StringVar(value=settings.get("theme", "light"))
        self.currency_var = tk.StringVar(value=settings.get("currency", "INR"))

        self._build_ui()

    def _build_ui(self):
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True, padx=25, pady=25)

        ttk.Label(
            container,
            text="Application Settings",
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w", pady=(0, 20))

        # -------- Theme Section --------
        ttk.Label(container, text="Theme", font=("Segoe UI", 11)).pack(anchor="w")
        ttk.Radiobutton(container, text="Light", variable=self.theme_var, value="light").pack(anchor="w")
        ttk.Radiobutton(container, text="Dark", variable=self.theme_var, value="dark").pack(anchor="w")
        ttk.Radiobutton(container, text="Blue", variable=self.theme_var, value="blue").pack(anchor="w")

        ttk.Separator(container).pack(fill="x", pady=15)

        # -------- Currency Section --------
        ttk.Label(container, text="Currency", font=("Segoe UI", 11)).pack(anchor="w")
        ttk.Radiobutton(container, text="₹ INR", variable=self.currency_var, value="INR").pack(anchor="w")
        ttk.Radiobutton(container, text="$ USD", variable=self.currency_var, value="USD").pack(anchor="w")
        ttk.Radiobutton(container, text="€ EUR", variable=self.currency_var, value="EUR").pack(anchor="w")

        ttk.Button(
            container,
            text="Apply Settings",
            command=self.apply_settings,
        ).pack(anchor="e", pady=20)

    def apply_settings(self):
        tm = ThemeManager(self.master)
        theme = self.theme_var.get()

        if theme == "dark":
            tm.apply_dark()
        elif theme == "blue":
            tm.apply_blue()
        else:
            tm.apply_light()

        save_settings({
            "theme": theme,
            "currency": self.currency_var.get(),
        })

        messagebox.showinfo("Settings Saved", "Theme and currency updated.")
