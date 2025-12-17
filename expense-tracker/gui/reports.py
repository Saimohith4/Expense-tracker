import tkinter as tk
from tkinter import ttk
from datetime import date

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from utils.charts import (
    monthly_summary_fig,
    category_breakdown_fig,
    expense_trend_fig,
)


def open_reports_window(master):
    ReportsWindow(master)


class ReportsWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Reports & Charts")
        self.geometry("900x650")

        self.period_var = tk.StringVar(value=date.today().strftime("%Y-%m"))

        self._create_widgets()
        self._draw_all()

    def _create_widgets(self):
        top = ttk.Frame(self)
        top.pack(fill="x", padx=10, pady=5)

        ttk.Label(top, text="Period (YYYY-MM):").pack(side="left")
        ttk.Entry(top, width=10, textvariable=self.period_var).pack(side="left", padx=5)

        ttk.Button(top, text="Refresh", command=self._draw_all).pack(side="left", padx=5)

        self.fig_frame = ttk.Frame(self)
        self.fig_frame.pack(fill="both", expand=True)

        self.canvas_summary = None
        self.canvas_categories = None
        self.canvas_trend = None

    def _clear_canvas(self):
        for child in self.fig_frame.winfo_children():
            child.destroy()

    def _draw_all(self):
        self._clear_canvas()
        period = self.period_var.get().strip() or date.today().strftime("%Y-%m")

        # Monthly summary
        frame1 = ttk.LabelFrame(self.fig_frame, text="Monthly Summary")
        frame1.pack(fill="both", expand=True, padx=10, pady=5)
        fig1 = monthly_summary_fig(period)
        self.canvas_summary = FigureCanvasTkAgg(fig1, master=frame1)
        self.canvas_summary.draw()
        self.canvas_summary.get_tk_widget().pack(fill="both", expand=True)

        # Category breakdown
        frame2 = ttk.LabelFrame(self.fig_frame, text="Category Breakdown")
        frame2.pack(fill="both", expand=True, padx=10, pady=5)
        fig2 = category_breakdown_fig(period)
        self.canvas_categories = FigureCanvasTkAgg(fig2, master=frame2)
        self.canvas_categories.draw()
        self.canvas_categories.get_tk_widget().pack(fill="both", expand=True)

        # Expense trend
        frame3 = ttk.LabelFrame(self.fig_frame, text="Expense Trend")
        frame3.pack(fill="both", expand=True, padx=10, pady=5)
        fig3 = expense_trend_fig()
        self.canvas_trend = FigureCanvasTkAgg(fig3, master=frame3)
        self.canvas_trend.draw()
        self.canvas_trend.get_tk_widget().pack(fill="both", expand=True)
