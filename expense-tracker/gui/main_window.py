import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
from pathlib import Path

from .transaction_list import TransactionList
from .transaction_form import open_transaction_form
from .reports import open_reports_window
from .settings import open_settings_window
from .categories_window import open_categories_window
from .recurring_window import open_recurring_window
from utils.pdf_report import export_monthly_report_pdf


from db.repository import get_month_summary
from utils.currency import get_currency_symbol
from utils.app_settings import load_settings
from gui.widgets import StatCard
from utils.import_export import (
    export_transactions_csv,
    import_transactions_csv,
    import_transactions_excel,
    backup_db,
    restore_db,
)


class MainWindow(tk.Frame):
    def __init__(self, master: tk.Tk, *args, **kwargs):
        super().__init__(master, *args, **kwargs)

        self._budget_alerted = set()
        self._create_menu()
        self._create_widgets()
        self._update_summary()

    # ---------------- MENU ----------------
    def _create_menu(self):
        menubar = tk.Menu(self.master)

        file_menu = tk.Menu(menubar, tearoff=False)



        file_menu.add_command(
            label="Import CSV...",
            command=self.on_import_csv,
        )
        file_menu.add_command(
            label="Import Excel (.xlsx)...",
            command=self.on_import_excel,
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Export CSV...",
            command=self.on_export_csv,
        )

        file_menu.add_separator()
        file_menu.add_command(
            label="Backup DB...",
            command=self.on_backup_db,
        )
        file_menu.add_command(
            label="Restore DB...",
            command=self.on_restore_db,
        )
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.master.quit)

        menubar.add_cascade(label="File", menu=file_menu)

        manage_menu = tk.Menu(menubar, tearoff=False)
        manage_menu.add_command(label="Categories", command=self.on_open_categories)
        manage_menu.add_command(label="Recurring Transactions", command=self.on_open_recurring)
        menubar.add_cascade(label="Manage", menu=manage_menu)

        view_menu = tk.Menu(menubar, tearoff=False)
        view_menu.add_command(label="Reports", command=self.on_open_reports)
        menubar.add_cascade(label="View", menu=view_menu)

        view_menu.add_command(
            label="Export PDF Report",
            command=self.on_export_pdf,
        )


        settings_menu = tk.Menu(menubar, tearoff=False)
        settings_menu.add_command(label="Settings", command=self.on_open_settings)
        menubar.add_cascade(label="Settings", menu=settings_menu)

        self.master.config(menu=menubar)

    # ---------------- UI ----------------
    def _create_widgets(self):
        summary_frame = ttk.Frame(self)
        summary_frame.pack(fill="x", padx=10, pady=5)

        self.summary_label = ttk.Label(
            summary_frame,
            text="",
            font=("Segoe UI", 11, "bold"),
        )
        self.summary_label.pack(side="left")

        dash = ttk.Frame(self)
        dash.pack(fill="x", padx=10, pady=(10, 5))

        self.card_income = StatCard(dash, "Income", color="green")
        self.card_expense = StatCard(dash, "Expense", color="red")
        self.card_net = StatCard(dash, "Net Balance", color="#1f6aa5")

        self.card_income.pack(side="left", expand=True, fill="x", padx=5)
        self.card_expense.pack(side="left", expand=True, fill="x", padx=5)
        self.card_net.pack(side="left", expand=True, fill="x", padx=5)

        list_frame = ttk.Frame(self)
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.tx_list = TransactionList(list_frame)
        self.tx_list.pack(fill="both", expand=True)

        bottom_frame = ttk.Frame(self)
        bottom_frame.pack(fill="x", padx=10, pady=5)

        ttk.Button(
            bottom_frame,
            text="Add Transaction",
            command=self.on_add,
        ).pack(side="right")

        ttk.Button(
            bottom_frame,
            text="Refresh",
            command=self.on_refresh_all,
        ).pack(side="right", padx=(0, 5))

    # ---------------- SUMMARY ----------------
    def _update_summary(self):
        settings = load_settings()
        symbol = get_currency_symbol(settings.get("currency", "INR"))

        period = date.today().strftime("%Y-%m")
        data = get_month_summary(period)

        self.summary_label.config(
            text=(
                f"{period}  |  "
                f"Income: {symbol}{data['income']:.2f}  "
                f"Expense: {symbol}{data['expense']:.2f}  "
                f"Net: {symbol}{data['net']:.2f}"
            )
        )

        self.card_income.set_value(f"{symbol}{data['income']:.2f}")
        self.card_expense.set_value(f"{symbol}{data['expense']:.2f}")
        self.card_net.set_value(f"{symbol}{data['net']:.2f}")

    # ---------------- ACTIONS ----------------
    def on_add(self):
        open_transaction_form(self.master, on_saved=self.on_refresh_all)

    def on_open_reports(self):
        open_reports_window(self.master)

    def on_open_settings(self):
        open_settings_window(self.master)

    def on_open_categories(self):
        open_categories_window(self.master)

    def on_open_recurring(self):
        open_recurring_window(self.master)

    def on_refresh_all(self):
        self.tx_list.refresh()
        self._update_summary()

    # ---------------- XLSX IMPORT ----------------
    def on_import_excel(self):
        path = filedialog.askopenfilename(
            title="Import Excel File",
            filetypes=[("Excel files", "*.xlsx")],
        )
        if not path:
            return

        try:
            count = import_transactions_excel(Path(path))
            messagebox.showinfo(
                "Import Successful",
                f"{count} transactions imported successfully.",
            )
            self.on_refresh_all()
        except Exception as e:
            messagebox.showerror("Import Failed", str(e))



    def on_import_csv(self):
        path = filedialog.askopenfilename(
            title="Import CSV File",
            filetypes=[("CSV files", "*.csv")],
        )

        if not path:
            return

        try:
            count = import_transactions_csv(Path(path))
            messagebox.showinfo(
                "Import Successful",
                f"{count} transactions imported successfully.",
            )
            self.on_refresh_all()
        except Exception as e:
            messagebox.showerror("Import Failed", str(e))


    def on_export_pdf(self):
        period = date.today().strftime("%Y-%m")

        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            title="Export Monthly Report as PDF",
        )

        if not path:
            return

        try:
            export_monthly_report_pdf(Path(path), period)
            messagebox.showinfo("PDF Export", "Monthly report exported successfully.")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        
       

    # ---------------- EXPORT / BACKUP ----------------
    def on_export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
        )
        if path:
            export_transactions_csv(Path(path))
            messagebox.showinfo("Export", "CSV export completed.")

    def on_backup_db(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".db",
            filetypes=[("Database files", "*.db")],
        )
        if path:
            backup_db(Path(path))
            messagebox.showinfo("Backup", "Database backup created.")

    def on_restore_db(self):
        path = filedialog.askopenfilename(
            filetypes=[("Database files", "*.db")],
        )
        if path and messagebox.askyesno(
            "Confirm Restore",
            "This will overwrite the current database. Continue?",
        ):
            restore_db(Path(path))
            self.on_refresh_all()
