import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from db.repository import add_transaction, get_categories, update_transaction


def open_transaction_form(master, on_saved=None, transaction=None):
    TransactionForm(master, on_saved=on_saved, transaction=transaction)


class TransactionForm(tk.Toplevel):
    def __init__(self, master, on_saved=None, transaction=None):
        super().__init__(master)

        self.transaction = transaction
        self.on_saved = on_saved

        self.title("Edit Transaction" if transaction else "Add Transaction")
        self.resizable(False, False)

        self._build_ui()

    def _build_ui(self):
        pad = {"padx": 10, "pady": 5}

        # Date
        ttk.Label(self, text="Date (YYYY-MM-DD)").grid(row=0, column=0, sticky="w", **pad)
        self.date_var = tk.StringVar(
            value=self.transaction["date"] if self.transaction else date.today().isoformat()
        )
        ttk.Entry(self, textvariable=self.date_var).grid(row=0, column=1, **pad)

        # Type
        ttk.Label(self, text="Type").grid(row=1, column=0, sticky="w", **pad)
        self.type_var = tk.StringVar(
            value=self.transaction["type"] if self.transaction else "expense"
        )
        ttk.Combobox(
            self,
            textvariable=self.type_var,
            values=["income", "expense"],
            state="readonly",
        ).grid(row=1, column=1, **pad)

        # Amount
        ttk.Label(self, text="Amount").grid(row=2, column=0, sticky="w", **pad)
        self.amount_var = tk.StringVar(
            value=str(self.transaction["amount"]) if self.transaction else ""
        )
        ttk.Entry(self, textvariable=self.amount_var).grid(row=2, column=1, **pad)

        # Category
        ttk.Label(self, text="Category").grid(row=3, column=0, sticky="w", **pad)
        categories = get_categories()
        self.category_map = {c["name"]: c["id"] for c in categories}
        self.category_var = tk.StringVar()

        ttk.Combobox(
            self,
            textvariable=self.category_var,
            values=list(self.category_map.keys()),
            state="readonly",
        ).grid(row=3, column=1, **pad)

        if self.transaction:
            self.category_var.set(self.transaction["category"])

        # Payment method
        ttk.Label(self, text="Payment Method").grid(row=4, column=0, sticky="w", **pad)
        self.payment_var = tk.StringVar(
            value=self.transaction["payment_method"] if self.transaction else ""
        )
        ttk.Entry(self, textvariable=self.payment_var).grid(row=4, column=1, **pad)

        # Tags
        ttk.Label(self, text="Tags (comma separated)").grid(row=5, column=0, sticky="w", **pad)
        self.tags_var = tk.StringVar(
            value=self.transaction["tags"] if self.transaction else ""
        )
        ttk.Entry(self, textvariable=self.tags_var).grid(row=5, column=1, **pad)

        # Note
        ttk.Label(self, text="Note").grid(row=6, column=0, sticky="w", **pad)
        self.note_var = tk.StringVar(
            value=self.transaction["note"] if self.transaction else ""
        )
        ttk.Entry(self, textvariable=self.note_var).grid(row=6, column=1, **pad)

        # Buttons
        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=10)

        action_text = "Update" if self.transaction else "Save"

        ttk.Button(
            btn_frame,
            text=action_text,
            command=self.on_save,
            width=12,
        ).pack(side="right", padx=5)

        ttk.Button(
            btn_frame,
            text="Cancel",
            command=self.destroy,
            width=12,
        ).pack(side="right")

    def on_save(self):
        try:
            amount = float(self.amount_var.get())
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number.")
            return

        category_name = self.category_var.get()
        category_id = self.category_map.get(category_name)

        if not category_id:
            messagebox.showerror("Error", "Please select a category.")
            return

        if self.transaction:
            update_transaction(
                tx_id=self.transaction["id"],
                date=self.date_var.get(),
                amount=amount,
                tx_type=self.type_var.get(),
                category_id=category_id,
                payment_method=self.payment_var.get(),
                tags=self.tags_var.get(),
                note=self.note_var.get(),
            )
        else:
            add_transaction(
                date=self.date_var.get(),
                amount=amount,
                tx_type=self.type_var.get(),
                category_id=category_id,
                payment_method=self.payment_var.get(),
                tags=self.tags_var.get(),
                note=self.note_var.get(),
            )

        if self.on_saved:
            self.on_saved()

        self.destroy()
