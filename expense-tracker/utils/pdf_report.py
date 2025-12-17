from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from pathlib import Path
from datetime import date

from db.repository import get_transactions, get_month_summary
from utils.currency import get_currency_symbol
from utils.app_settings import load_settings


def export_monthly_report_pdf(path: Path, period: str):
    settings = load_settings()
    symbol = get_currency_symbol(settings.get("currency", "INR"))

    c = canvas.Canvas(str(path), pagesize=A4)
    width, height = A4

    # -------- Title --------
    c.setFont("Helvetica-Bold", 16)
    c.drawString(2 * cm, height - 2 * cm, "Monthly Expense Report")

    c.setFont("Helvetica", 10)
    c.drawString(2 * cm, height - 2.8 * cm, f"Period: {period}")
    c.drawString(
        2 * cm,
        height - 3.4 * cm,
        f"Generated on: {date.today().isoformat()}",
    )

    # -------- Summary --------
    summary = get_month_summary(period)

    c.setFont("Helvetica-Bold", 11)
    c.drawString(2 * cm, height - 4.5 * cm, "Summary")

    c.setFont("Helvetica", 10)
    c.drawString(2 * cm, height - 5.2 * cm, f"Income: {symbol}{summary['income']:.2f}")
    c.drawString(2 * cm, height - 5.8 * cm, f"Expense: {symbol}{summary['expense']:.2f}")
    c.drawString(2 * cm, height - 6.4 * cm, f"Net: {symbol}{summary['net']:.2f}")

    # -------- Table Header --------
    y = height - 7.5 * cm
    c.setFont("Helvetica-Bold", 9)

    headers = ["Date", "Type", "Category", "Amount", "Payment", "Note"]
    x_positions = [2, 4.5, 7.5, 11, 13.5, 16]

    for header, x in zip(headers, x_positions):
        c.drawString(x * cm, y, header)

    y -= 0.5 * cm
    c.setFont("Helvetica", 9)

    # -------- Transactions --------
    rows = get_transactions()

    for r in rows:
        if not r["date"].startswith(period):
            continue

        values = [
            r["date"],
            r["type"],
            r["category"] or "",
            f"{symbol}{r['amount']:.2f}",
            r["payment_method"] or "",
            (r["note"] or "")[:20],
        ]

        for value, x in zip(values, x_positions):
            c.drawString(x * cm, y, str(value))

        y -= 0.4 * cm

        if y < 2 * cm:
            c.showPage()
            c.setFont("Helvetica", 9)
            y = height - 2 * cm

    c.save()
