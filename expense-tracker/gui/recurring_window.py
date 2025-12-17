import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from db.repository import get_recurring_rules, add_recurring_rule, delete_recurring_rule, get_categories


def open_recurring_window(master):
    RecurringWindow(master)


class RecurringWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Recurring Transactions")
        self.geometry("700x400")

        self._create_widgets()
        self._load_rules()

    def _create_widgets(self):
        main = ttk.Frame(self)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        # Table
        columns = ("id", "frequency", "next_date", "amount", "type", "category", "note")
        self.tree = ttk.Treeview(main, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col.title())
        self.tree.column("id", width=40, anchor="center")
        self.tree.column("frequency", width=80)
        self.tree.column("next_date", width=90)
        self.tree.column("amount", width=80, anchor="e")
        self.tree.column("type", width=70)
        self.tree.column("category", width=120)
        self.tree.column("note", width=200)
        self.tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(main, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Form
        form = ttk.LabelFrame(self, text="Add New Recurring Rule")
        form.pack(fill="x", padx=10, pady=(0, 10))

        pad = {"padx": 5, "pady": 3}

        ttk.Label(form, text="Frequency").grid(row=0, column=0, sticky="w", **pad)
        self.freq_var = tk.StringVar(value="monthly")
        ttk.Combobox(
            form,
            textvariable=self.freq_var,
            values=["daily", "weekly", "monthly", "yearly"],
            state="readonly",
            width=10,
        ).grid(row=0, column=1, **pad)

        ttk.Label(form, text="Next Date").grid(row=0, column=2, sticky="w", **pad)
        self.date_var = tk.StringVar(value=date.today().isoformat())
        ttk.Entry(form, width=12, textvariable=self.date_var).grid(row=0, column=3, **pad)

        ttk.Label(form, text="Amount").grid(row=1, column=0, sticky="w", **pad)
        self.amount_var = tk.StringVar()
        ttk.Entry(form, width=10, textvariable=self.amount_var).grid(row=1, column=1, **pad)

        ttk.Label(form, text="Type").grid(row=1, column=2, sticky="w", **pad)
        self.type_var = tk.StringVar(value="expense")
        ttk.Combobox(
            form,
            textvariable=self.type_var,
            values=["income", "expense"],
            state="readonly",
            width=10,
        ).grid(row=1, column=3, **pad)

        ttk.Label(form, text="Category").grid(row=2, column=0, sticky="w", **pad)
        self.categories = get_categories()
        self.category_map = {c["name"]: c["id"] for c in self.categories}
        self.category_var = tk.StringVar()
        ttk.Combobox(
            form,
            textvariable=self.category_var,
            values=[""] + list(self.category_map.keys()),
            state="readonly",
            width=15,
        ).grid(row=2, column=1, **pad)

        ttk.Label(form, text="Payment").grid(row=2, column=2, sticky="w", **pad)
        self.pay_var = tk.StringVar()
        ttk.Entry(form, width=12, textvariable=self.pay_var).grid(row=2, column=3, **pad)

        ttk.Label(form, text="Tags").grid(row=3, column=0, sticky="w", **pad)
        self.tags_var = tk.StringVar()
        ttk.Entry(form, width=15, textvariable=self.tags_var).grid(row=3, column=1, **pad)

        ttk.Label(form, text="Note").grid(row=3, column=2, sticky="w", **pad)
        self.note_var = tk.StringVar()
        ttk.Entry(form, width=20, textvariable=self.note_var).grid(row=3, column=3, **pad)

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=4, column=0, columnspan=4, pady=5)

        ttk.Button(btn_frame, text="Add Rule", command=self.on_add_rule).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete Selected", command=self.on_delete_rule).pack(
            side="left", padx=5
        )

    def _load_rules(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in get_recurring_rules():
            self.tree.insert(
                "",
                "end",
                values=(
                    r["id"],
                    r["frequency"],
                    r["next_date"],
                    f"{r['amount']:.2f}",
                    r["type"],
                    r["category_name"] or "",
                    r["note"] or "",
                ),
            )

    def on_add_rule(self):
        try:
            amount = float(self.amount_var.get())
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number.")
            return

        freq = self.freq_var.get()
        next_date = self.date_var.get().strip()
        tx_type = self.type_var.get()
        cat_name = self.category_var.get()
        category_id = self.category_map.get(cat_name)
        payment = self.pay_var.get().strip()
        tags = self.tags_var.get().strip()
        note = self.note_var.get().strip()

        if not next_date:
            messagebox.showerror("Error", "Next date is required.")
            return

        add_recurring_rule(
            frequency=freq,
            next_date=next_date,
            amount=amount,
            tx_type=tx_type,
            category_id=category_id,
            payment_method=payment,
            tags=tags,
            note=note,
        )
        messagebox.showinfo("Saved", "Recurring rule added.")
        self._load_rules()

    def on_delete_rule(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a rule to delete.")
            return
        row = self.tree.item(sel[0])["values"]
        rule_id = row[0]
        if messagebox.askyesno("Confirm", "Delete this recurring rule?"):
            delete_recurring_rule(rule_id)
            self._load_rules()
