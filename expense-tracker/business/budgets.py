from datetime import date
from typing import List, Dict, Any
from tkinter import messagebox
from db.repository import get_month_category_spending, get_category_budgets

from db.repository import get_budgets_with_spent


def get_current_period() -> str:
    """Return current month as 'YYYY-MM'."""
    today = date.today()
    return today.strftime("%Y-%m")


def calculate_budget_status(period: str | None = None) -> List[Dict[str, Any]]:
    """
    Returns list of dicts:
    {category_name, budget_amount, spent_amount, remaining, percent_used}
    """
    if period is None:
        period = get_current_period()

    rows = get_budgets_with_spent(period)
    result: List[Dict[str, Any]] = []
    for r in rows:
        budget = float(r["budget_amount"])
        spent = float(r["spent_amount"])
        remaining = budget - spent
        percent = (spent / budget * 100) if budget > 0 else 0.0
        result.append(
            {
                "category_name": r["category_name"],
                "budget_amount": budget,
                "spent_amount": spent,
                "remaining": remaining,
                "percent_used": percent,
            }
        )
    return result

def check_budget_alerts(period: str, alerted_cache: set):
    """
    Shows budget alerts once per session.
    alerted_cache keeps track of shown alerts.
    """
    budgets = get_category_budgets()
    spending = get_month_category_spending(period)

    for category, budget in budgets.items():
        spent = spending.get(category, 0)

        if budget <= 0:
            continue

        key = f"{period}:{category}"

        # Exceeded
        if spent > budget and key not in alerted_cache:
            messagebox.showerror(
                "Budget Exceeded",
                f"Category '{category}' exceeded budget!\n"
                f"Budget: {budget:.2f}\nSpent: {spent:.2f}"
            )
            alerted_cache.add(key)

        # Warning (90%)
        elif spent >= 0.9 * budget and key not in alerted_cache:
            messagebox.showwarning(
                "Budget Warning",
                f"Category '{category}' is nearing budget limit.\n"
                f"Budget: {budget:.2f}\nSpent: {spent:.2f}"
            )
            alerted_cache.add(key)
