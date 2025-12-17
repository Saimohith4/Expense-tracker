from tkinter import ttk


class ThemeManager:
    def __init__(self, root):
        self.root = root
        self.style = ttk.Style(root)

    # -------------------------------------------------
    # 🌤️ LIGHT THEME (Clean, Professional)
    # -------------------------------------------------
    def apply_light(self):
        self.style.theme_use("default")

        bg = "#f8fafc"          # soft white
        fg = "#0f172a"          # slate text
        accent = "#2563eb"      # blue accent
        border = "#e5e7eb"

        self._base_styles(bg, fg, accent, border)

        self.style.map(
            "TButton",
            background=[("active", "#1d4ed8")],
            foreground=[("active", "white")],
        )

        self.root.configure(bg=bg)

    # -------------------------------------------------
    # 🌙 DARK THEME (Modern, Eye-Friendly)
    # -------------------------------------------------
    def apply_dark(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")

        bg = "#0f172a"
        fg = "#e5e7eb"
        accent = "#38bdf8"

        self.root.configure(bg=bg)

        style.configure(".", background=bg, foreground=fg)
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("TButton", background="#1e293b", foreground=fg)

    # ---- FIX FOR TABLE VISIBILITY ----
        style.configure(
            "Treeview",
            background="#020617",
            foreground="#e5e7eb",
            fieldbackground="#020617",
            rowheight=28,
    )

        style.map(
            "Treeview",
            background=[("selected", accent)],
            foreground=[("selected", "#020617")],
    )

        style.configure(
            "Treeview.Heading",
             background="#020617",
             foreground="#e5e7eb",
             relief="flat",
    )


    # -------------------------------------------------
    # 🔵 BLUE THEME (Corporate / Premium Look)
    # -------------------------------------------------
    def apply_blue(self):
        self.style.theme_use("clam")

        bg = "#eef2ff"          # light indigo
        fg = "#1e293b"          # slate text
        accent = "#4338ca"      # deep indigo
        border = "#c7d2fe"

        self._base_styles(bg, fg, accent, border)

        self.style.map(
            "TButton",
            background=[("active", "#3730a3")],
            foreground=[("active", "white")],
        )

        self.root.configure(bg=bg)

    # -------------------------------------------------
    # 🔧 COMMON BASE STYLES (Professional Polish)
    # -------------------------------------------------
    def _base_styles(self, bg, fg, accent, border):
        # General containers
        self.style.configure(
            "TFrame",
            background=bg,
        )

        self.style.configure(
            "TLabel",
            background=bg,
            foreground=fg,
            font=("Segoe UI", 10),
        )

        self.style.configure(
            "TButton",
            background=accent,
            foreground="white",
            padding=(12, 6),
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            borderwidth=0,
        )

        self.style.configure(
            "TEntry",
            padding=6,
            relief="flat",
        )

        self.style.configure(
            "TCombobox",
            padding=6,
        )

        # Treeview (tables)
        self.style.configure(
            "Treeview",
            background="white",
            foreground=fg,
            fieldbackground="white",
            rowheight=28,
            borderwidth=0,
            font=("Segoe UI", 10),
        )

        self.style.configure(
            "Treeview.Heading",
            background=bg,
            foreground=fg,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )

        self.style.map(
            "Treeview",
            background=[("selected", accent)],
            foreground=[("selected", "white")],
        )

        # Scrollbar polish
        self.style.configure(
            "Vertical.TScrollbar",
            background=bg,
            troughcolor=bg,
            bordercolor=bg,
            arrowcolor=fg,
        )
