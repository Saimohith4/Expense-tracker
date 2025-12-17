import matplotlib.pyplot as plt

from db.repository import get_month_summary, get_category_breakdown, get_monthly_expense_trend


def monthly_summary_fig(period: str):
    data = get_month_summary(period)
    labels = ["Income", "Expense"]
    values = [data["income"], data["expense"]]

    fig, ax = plt.subplots()
    ax.bar(labels, values)
    ax.set_title(f"Monthly Summary ({period})")
    ax.set_ylabel("Amount")
    return fig


def category_breakdown_fig(period: str):
    rows = get_category_breakdown(period)
    labels = [r["category"] for r in rows]
    values = [r["total"] for r in rows]

    fig, ax = plt.subplots()
    if values:
        ax.pie(values, labels=labels, autopct="%1.1f%%")
    ax.set_title(f"Expense by Category ({period})")
    return fig


def expense_trend_fig():
    rows = get_monthly_expense_trend()
    periods = [r["period"] for r in rows]
    totals = [r["total"] for r in rows]

    fig, ax = plt.subplots()
    if periods:
        ax.plot(periods, totals, marker="o")
    ax.set_title("Expense Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Total Expense")
    ax.grid(True, linestyle="--", alpha=0.5)
    return fig
