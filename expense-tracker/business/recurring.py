from datetime import date, timedelta

from dateutil.relativedelta import relativedelta

from db.repository import (
    get_recurring_rules,
    add_transaction,
    update_recurring_rule_next_date,
)


def _advance_date(current: date, frequency: str) -> date:
    frequency = frequency.lower()
    if frequency == "daily":
        return current + timedelta(days=1)
    if frequency == "weekly":
        return current + timedelta(weeks=1)
    if frequency == "monthly":
        return current + relativedelta(months=1)
    if frequency == "yearly":
        return current + relativedelta(years=1)
    # default: monthly
    return current + relativedelta(months=1)


def apply_recurring_rules() -> None:
    """
    For each recurring rule:
    - If next_date <= today, create transactions until next_date > today
    - Update next_date in DB
    """
    today = date.today()

    for rule in get_recurring_rules():
        rule_id = rule["id"]
        next_date_str = rule["next_date"]
        freq = rule["frequency"]
        current_date = date.fromisoformat(next_date_str)

        while current_date <= today:
            # Create transaction for this occurrence
            add_transaction(
                date=current_date.isoformat(),
                amount=float(rule["amount"]),
                tx_type=rule["type"],
                category_id=rule["category_id"],
                payment_method=rule["payment_method"] or "",
                tags=rule["tags"] or "",
                note=rule["note"] or "",
                recurring_id=rule_id,
            )

            # Move to next occurrence
            current_date = _advance_date(current_date, freq)

        # Save new next_date back to DB
        update_recurring_rule_next_date(rule_id, current_date.isoformat())
