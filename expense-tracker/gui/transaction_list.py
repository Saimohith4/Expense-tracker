import tkinter as tk
from tkinter import ttk, messagebox

from db.repository import (
    get_transactions_filtered,
    delete_transaction,
    get_categories,
)


class TransactionList(tk.Frame):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)

        self._create_filter_bar()
        self._create_table()
        self.refresh()

    # -------------------- FILTER BAR --------------------
    def _create_filter_bar(self):
        frame = ttk.Frame(self)
        frame.pack(fill="x", padx=5, pady=5)

        # Date from
        ttk.Label(frame, text="From").pack(side="left")
        self.date_from = tk.StringVar()
        ttk.Entry(frame, width=10, textvariable=self.date_from).pack(side="left", padx=3)

        # Date to
        ttk.Label(frame, text="To").pack(side="left")
        self.date_to = tk.StringVar()
        ttk.Entry(frame, width=10, textvariable=self.date_to).pack(side="left", padx=3)

        # Type
        ttk.Label(frame, text="Type").pack(side="left", padx=(10, 0))
        self.type_var = tk.StringVar()
        ttk.Combobox(
            frame,
            textvariable=self.type_var,
            width=10,
            values=["", "income", "expense"],
            state="readonly",
        ).pack(side="left")

        # Category
        ttk.Label(frame, text="Category").pack(side="left", padx=(10, 0))
        categories = [c["name"] for c in get_categories()]
        self.category_var = tk.StringVar()
        ttk.Combobox(
            frame,
            textvariable=self.category_var,
            width=15,
            values=[""] + categories,
            state="readonly",
        ).pack(side="left")

        # Search
        ttk.Label(frame, text="Search").pack(side="left", padx=(10, 0))
        self.search_var = tk.StringVar()
        ttk.Entry(frame, width=15, textvariable=self.search_var).pack(side="left")

        ttk.Button(frame, text="Apply", command=self.refresh).pack(side="left", padx=5)
        ttk.Button(frame, text="Clear", command=self._clear_filters).pack(side="left")

        # Min Amount
        ttk.Label(frame, text="Min ₹").pack(side="left", padx=(10, 0))
        self.min_amount = tk.StringVar()
        ttk.Entry(frame, width=8, textvariable=self.min_amount).pack(side="left")

        # Max Amount
        ttk.Label(frame, text="Max ₹").pack(side="left", padx=(5, 0))
        self.max_amount = tk.StringVar()
        ttk.Entry(frame, width=8, textvariable=self.max_amount).pack(side="left")


    def _clear_filters(self):
        self.date_from.set("")
        self.date_to.set("")
        self.type_var.set("")
        self.category_var.set("")
        self.search_var.set("")
        self.min_amount.set("")
        self.max_amount.set("")
        self.refresh()

    # -------------------- TABLE --------------------
    def _create_table(self):
        columns = ("id", "date", "type", "category", "amount", "payment", "tags", "note")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col.title())

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("date", width=90)
        self.tree.column("type", width=80)
        self.tree.column("category", width=120)
        self.tree.column("amount", width=90, anchor="e")
        self.tree.column("payment", width=100)
        self.tree.column("tags", width=120)
        self.tree.column("note", width=200)

        self.tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Right-click menu
        self.menu = tk.Menu(self, tearoff=False)
        self.menu.add_command(label="Edit", command=self._edit_selected)
        self.menu.add_command(label="Delete", command=self._delete_selected)

        self.tree.bind("<Button-3>", self._right_click)

    def _right_click(self, event):
        row = self.tree.identify_row(event.y)
        if row:
            self.tree.selection_set(row)
            self.menu.tk_popup(event.x_root, event.y_root)

    # -------------------- EDIT --------------------
    def _edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            return

        values = self.tree.item(sel[0])["values"]

        transaction = {
            "id": values[0],
            "date": values[1],
            "type": values[2],
            "category": values[3],
            "amount": float(values[4]),
            "payment_method": values[5],
            "tags": values[6],
            "note": values[7],
        }

        from gui.transaction_form import open_transaction_form

        open_transaction_form(
            self,
            transaction=transaction,
            on_saved=self.refresh,
        )

    # -------------------- DELETE --------------------
    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            return

        tx_id = self.tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirm", "Delete this transaction?"):
            delete_transaction(tx_id)
            self.refresh()

    # -------------------- REFRESH --------------------
    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        min_amt = None
        max_amt = None

        try:
           if self.min_amount.get():
                min_amt = float(self.min_amount.get())
           if self.max_amount.get():
                max_amt = float(self.max_amount.get())
        except ValueError:
            messagebox.showerror("Error", "Min/Max amount must be numeric")
            return    

        rows = get_transactions_filtered(
            date_from=self.date_from.get().strip(),
            date_to=self.date_to.get().strip(),
            tx_type=self.type_var.get().strip(),
            category=self.category_var.get().strip(),
            search=self.search_var.get().strip(),
            min_amount=min_amt,
            max_amount=max_amt,

        )

        for row in rows:
            self.tree.insert(
                "",
                "end",
                values=(
                    row["id"],
                    row["date"],
                    row["type"],
                    row["category"] or "",
                    f"{row['amount']:.2f}",
                    row["payment_method"] or "",
                    row["tags"] or "",
                    row["note"] or "",
                ),
            )
