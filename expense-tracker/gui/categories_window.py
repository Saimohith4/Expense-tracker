import tkinter as tk
from tkinter import ttk, messagebox

from db.repository import get_categories, add_category, update_category, delete_category, upsert_budget
from business.budgets import calculate_budget_status, get_current_period


def open_categories_window(master):
    CategoriesWindow(master)


class CategoriesWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Categories & Budgets")
        self.geometry("600x400")

        self._create_widgets()
        self._load_categories()
        self._load_budget_status()

    def _create_widgets(self):
        main = ttk.Frame(self)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        # Left: Categories list
        left = ttk.Frame(main)
        left.pack(side="left", fill="both", expand=True)

        ttk.Label(left, text="Categories").pack(anchor="w")

        columns = ("id", "name", "type")
        self.tree = ttk.Treeview(left, columns=columns, show="headings", height=10)
        for col in columns:
            self.tree.heading(col, text=col.title())
        self.tree.column("id", width=40, anchor="center")
        self.tree.column("name", width=150)
        self.tree.column("type", width=80)
        self.tree.pack(fill="both", expand=True)

        btn_frame = ttk.Frame(left)
        btn_frame.pack(fill="x", pady=5)

        ttk.Button(btn_frame, text="Add", command=self.on_add).pack(side="left")
        ttk.Button(btn_frame, text="Edit", command=self.on_edit).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete", command=self.on_delete).pack(side="left")

        # Right: Budget status
        right = ttk.Frame(main)
        right.pack(side="left", fill="both", expand=True, padx=(10, 0))

        ttk.Label(right, text="Budgets (current month)").pack(anchor="w")

        self.budget_tree = ttk.Treeview(
            right,
            columns=("category", "budget", "spent", "remaining", "used"),
            show="headings",
            height=10,
        )
        for col in ("category", "budget", "spent", "remaining", "used"):
            self.budget_tree.heading(col, text=col.title())
        self.budget_tree.column("category", width=120)
        self.budget_tree.column("budget", width=70, anchor="e")
        self.budget_tree.column("spent", width=70, anchor="e")
        self.budget_tree.column("remaining", width=80, anchor="e")
        self.budget_tree.column("used", width=70, anchor="e")
        self.budget_tree.pack(fill="both", expand=True)

        # Budget edit controls
        edit_frame = ttk.Frame(right)
        edit_frame.pack(fill="x", pady=5)

        ttk.Label(edit_frame, text="Budget for selected category:").pack(side="left")
        self.budget_amount_var = tk.StringVar()
        ttk.Entry(edit_frame, width=10, textvariable=self.budget_amount_var).pack(
            side="left", padx=5
        )
        ttk.Button(edit_frame, text="Save Budget", command=self.on_save_budget).pack(
            side="left"
        )

    # ---- Data loading ----

    def _load_categories(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for c in get_categories():
            self.tree.insert("", "end", values=(c["id"], c["name"], c["type"]))

    def _load_budget_status(self):
        for row in self.budget_tree.get_children():
            self.budget_tree.delete(row)

        period = get_current_period()
        for b in calculate_budget_status(period):
            self.budget_tree.insert(
                "",
                "end",
                values=(
                    b["category_name"],
                    f"{b['budget_amount']:.2f}",
                    f"{b['spent_amount']:.2f}",
                    f"{b['remaining']:.2f}",
                    f"{b['percent_used']:.1f}%",
                ),
            )

    # ---- Category actions ----

    def _get_selected_category(self):
        sel = self.tree.selection()
        if not sel:
            return None
        values = self.tree.item(sel[0])["values"]
        return {"id": values[0], "name": values[1], "type": values[2]}

    def on_add(self):
        CategoryForm(self, title="Add Category", on_save=self._on_category_saved)

    def on_edit(self):
        cat = self._get_selected_category()
        if not cat:
            messagebox.showwarning("Select", "Select a category to edit.")
            return
        CategoryForm(
            self,
            title="Edit Category",
            on_save=self._on_category_saved,
            cat_id=cat["id"],
            initial_name=cat["name"],
            initial_type=cat["type"],
        )

    def on_delete(self):
        cat = self._get_selected_category()
        if not cat:
            messagebox.showwarning("Select", "Select a category to delete.")
            return
        if messagebox.askyesno("Confirm", f"Delete category '{cat['name']}'?"):
            delete_category(cat["id"])
            self._load_categories()
            self._load_budget_status()

    def _on_category_saved(self):
        self._load_categories()
        self._load_budget_status()

    # ---- Budget actions ----

    def on_save_budget(self):
        cat = self._get_selected_category()
        if not cat:
            messagebox.showwarning("Select", "Select a category to set budget.")
            return
        try:
            amount = float(self.budget_amount_var.get())
        except ValueError:
            messagebox.showerror("Error", "Budget amount must be a number.")
            return

        period = get_current_period()
        upsert_budget(cat["id"], period, amount)
        messagebox.showinfo("Saved", "Budget updated.")
        self._load_budget_status()


class CategoryForm(tk.Toplevel):
    def __init__(
        self,
        master,
        title: str,
        on_save,
        cat_id: int | None = None,
        initial_name: str = "",
        initial_type: str = "expense",
    ):
        super().__init__(master)
        self.title(title)
        self.resizable(False, False)
        self.on_save = on_save
        self.cat_id = cat_id

        pad = {"padx": 10, "pady": 5}

        ttk.Label(self, text="Name").grid(row=0, column=0, sticky="w", **pad)
        self.name_var = tk.StringVar(value=initial_name)
        ttk.Entry(self, textvariable=self.name_var).grid(row=0, column=1, **pad)

        ttk.Label(self, text="Type").grid(row=1, column=0, sticky="w", **pad)
        self.type_var = tk.StringVar(value=initial_type)
        ttk.Combobox(
            self,
            textvariable=self.type_var,
            values=["income", "expense"],
            state="readonly",
        ).grid(row=1, column=1, **pad)

        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="Save", command=self._save).pack(side="right", padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side="right")

    def _save(self):
        name = self.name_var.get().strip()
        ctype = self.type_var.get().strip()
        if not name:
            messagebox.showerror("Error", "Name is required.")
            return

        if self.cat_id is None:
            add_category(name, ctype)
        else:
            update_category(self.cat_id, name, ctype)

        if self.on_save:
            self.on_save()
        self.destroy()
