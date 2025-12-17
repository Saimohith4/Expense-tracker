import sqlite3
from pathlib import Path
from typing import List, Optional, Dict, Any

from .models import SCHEMA_SQL

DB_PATH = Path("expense.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create database and tables if they don't exist."""
    with get_connection() as conn:
        conn.executescript(SCHEMA_SQL)
        # Insert some default categories if empty
        cur = conn.execute("SELECT COUNT(*) AS c FROM categories")
        if cur.fetchone()["c"] == 0:
            conn.executemany(
                "INSERT INTO categories (name, type) VALUES (?, ?)",
                [
                    ("Salary", "income"),
                    ("Freelance", "income"),
                    ("Food", "expense"),
                    ("Rent", "expense"),
                    ("Transport", "expense"),
                ],
            )
        conn.commit()


# ---------- CATEGORY OPERATIONS ----------

def get_categories(category_type: Optional[str] = None) -> List[sqlite3.Row]:
    query = "SELECT * FROM categories"
    params = []
    if category_type in ("income", "expense"):
        query += " WHERE type = ?"
        params.append(category_type)

    query += " ORDER BY type, name"

    with get_connection() as conn:
        cur = conn.execute(query, params)
        return cur.fetchall()


def add_category(name: str, category_type: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO categories (name, type) VALUES (?, ?)",
            (name, category_type),
        )
        conn.commit()
        return cur.lastrowid


def update_category(cat_id: int, name: str, category_type: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE categories SET name = ?, type = ? WHERE id = ?",
            (name, category_type, cat_id),
        )
        conn.commit()


def delete_category(cat_id: int) -> None:
    with get_connection() as conn:
        # Optional: set category_id to NULL in transactions using this category
        conn.execute("UPDATE transactions SET category_id = NULL WHERE category_id = ?", (cat_id,))
        conn.execute("DELETE FROM categories WHERE id = ?", (cat_id,))
        conn.commit()

def get_category_budgets():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT name, monthly_budget FROM categories WHERE monthly_budget > 0"
        ).fetchall()
        return {r["name"]: r["monthly_budget"] for r in rows}


def get_month_category_spending(period: str):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT c.name, SUM(t.amount) as spent
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            WHERE t.type='expense' AND strftime('%Y-%m', t.date)=?
            GROUP BY c.name
            """,
            (period,),
        ).fetchall()
        return {r["name"]: r["spent"] or 0 for r in rows}



# ---------- TRANSACTION OPERATIONS ----------

def add_transaction(
    date: str,
    amount: float,
    tx_type: str,
    category_id: Optional[int],
    payment_method: str = "",
    tags: str = "",
    note: str = "",
    recurring_id: Optional[int] = None,
) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO transactions
            (date, amount, type, category_id, payment_method, tags, note, recurring_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            ,
            (date, amount, tx_type, category_id, payment_method, tags, note, recurring_id),
        )
        conn.commit()
        return cur.lastrowid
    
    
def update_transaction(
    tx_id: int,
    date: str,
    amount: float,
    tx_type: str,
    category_id: int | None,
    payment_method: str,
    tags: str,
    note: str,
) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE transactions
            SET date = ?, amount = ?, type = ?, category_id = ?,
                payment_method = ?, tags = ?, note = ?
            WHERE id = ?
            """,
            (
                date,
                amount,
                tx_type,
                category_id,
                payment_method,
                tags,
                note,
                tx_id,
            ),
        )
        conn.commit()



def get_transactions() -> List[sqlite3.Row]:
    """Return all transactions ordered by date desc."""
    with get_connection() as conn:
        cur = conn.execute(
            """
                SELECT
                    transactions.id AS id,
                    transactions.date,
                    transactions.type,
                    categories.name AS category,
                    transactions.amount,
                    transactions.payment_method,
                    transactions.tags,
                    transactions.note
                FROM transactions
                LEFT JOIN categories
                    ON transactions.category_id = categories.id
                ORDER BY transactions.date DESC

            """
        )
        return cur.fetchall()


def get_transactions_filtered(
    date_from="",
    date_to="",
    tx_type="",
    category="",
    search="",
    min_amount=None,
    max_amount=None,
):
    query = """
        SELECT t.id, t.date, t.type, c.name AS category,
               t.amount, t.payment_method, t.tags, t.note
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        WHERE 1=1
    """
    params = []

    if date_from:
        query += " AND date(t.date) >= date(?)"
        params.append(date_from)

    if date_to:
        query += " AND date(t.date) <= date(?)"
        params.append(date_to)

    if tx_type:
        query += " AND t.type = ?"
        params.append(tx_type)

    if category:
        query += " AND c.name = ?"
        params.append(category)

    if search:
        query += " AND (t.tags LIKE ? OR t.note LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])

    if min_amount is not None:
        query += " AND t.amount >= ?"
        params.append(min_amount)

    if max_amount is not None:
        query += " AND t.amount <= ?"
        params.append(max_amount)

    query += " ORDER BY t.date DESC, t.id DESC"

    with get_connection() as conn:
        return conn.execute(query, params).fetchall()



def delete_transaction(tx_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
        conn.commit()


# ---------- BUDGETS & REPORTING ----------

def upsert_budget(category_id: int, period: str, amount: float) -> None:
    """Insert or update a budget for a given category and period (YYYY-MM)."""
    with get_connection() as conn:
        # simple approach: delete existing row for category + period, then insert
        conn.execute(
            "DELETE FROM budgets WHERE category_id = ? AND period = ?",
            (category_id, period),
        )
        conn.execute(
            "INSERT INTO budgets (category_id, amount, period) VALUES (?, ?, ?)",
            (category_id, amount, period),
        )
        conn.commit()


def get_budgets_with_spent(period: str) -> List[sqlite3.Row]:
    """
    Return rows: category_id, category_name, budget_amount, spent_amount for given YYYY-MM.
    """
    with get_connection() as conn:
        cur = conn.execute(
            """
            SELECT
                b.category_id,
                c.name AS category_name,
                b.amount AS budget_amount,
                IFNULL(SUM(t.amount), 0) AS spent_amount
            FROM budgets b
            JOIN categories c ON c.id = b.category_id
            LEFT JOIN transactions t
              ON t.category_id = b.category_id
             AND t.type = 'expense'
             AND substr(t.date, 1, 7) = b.period
            WHERE b.period = ?
            GROUP BY b.id, b.category_id, c.name, b.amount
            ORDER BY c.name
            """
            ,
            (period,),
        )
        return cur.fetchall()


def get_month_summary(period: str) -> Dict[str, float]:
    """
    period: 'YYYY-MM'
    Returns dict: {'income': x, 'expense': y, 'net': z}
    """
    result: Dict[str, float] = {"income": 0.0, "expense": 0.0, "net": 0.0}
    with get_connection() as conn:
        cur = conn.execute(
            """
            SELECT type, SUM(amount) AS total
            FROM transactions
            WHERE substr(date, 1, 7) = ?
            GROUP BY type
            """
            ,
            (period,),
        )
        for row in cur.fetchall():
            result[row["type"]] = row["total"] or 0.0
    result["net"] = result["income"] - result["expense"]
    return result


def get_category_breakdown(period: str) -> List[sqlite3.Row]:
    """
    Expense breakdown by category for a given period 'YYYY-MM'.
    """
    with get_connection() as conn:
        cur = conn.execute(
            """
            SELECT c.name AS category, IFNULL(SUM(t.amount), 0) AS total
            FROM categories c
            LEFT JOIN transactions t
              ON t.category_id = c.id
             AND t.type = 'expense'
             AND substr(t.date, 1, 7) = ?
            GROUP BY c.id, c.name
            HAVING total > 0
            ORDER BY total DESC
            """
            ,
            (period,),
        )
        return cur.fetchall()


def get_monthly_expense_trend(limit: int = 6) -> List[sqlite3.Row]:
    """
    Returns up to 'limit' months of expense totals (most recent first).
    """
    with get_connection() as conn:
        cur = conn.execute(
            """
            SELECT substr(date, 1, 7) AS period, SUM(amount) AS total
            FROM transactions
            WHERE type = 'expense'
            GROUP BY period
            ORDER BY period DESC
            LIMIT ?
            """
            ,
            (limit,),
        )
        rows = cur.fetchall()
        # Reverse to oldest -> newest for charts
        return list(reversed(rows))


# ---------- RECURRING RULES ----------

def get_recurring_rules() -> List[sqlite3.Row]:
    with get_connection() as conn:
        cur = conn.execute(
            """
            SELECT rr.*, c.name AS category_name
            FROM recurring_rules rr
            LEFT JOIN categories c ON c.id = rr.category_id
            ORDER BY rr.next_date
            """
        )
        return cur.fetchall()


def add_recurring_rule(
    frequency: str,
    next_date: str,
    amount: float,
    tx_type: str,
    category_id: Optional[int],
    payment_method: str,
    tags: str,
    note: str,
) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO recurring_rules
            (frequency, next_date, amount, type, category_id, payment_method, tags, note)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            ,
            (frequency, next_date, amount, tx_type, category_id, payment_method, tags, note),
        )
        conn.commit()
        return cur.lastrowid


def update_recurring_rule_next_date(rule_id: int, next_date: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE recurring_rules SET next_date = ? WHERE id = ?",
            (next_date, rule_id),
        )
        conn.commit()


def delete_recurring_rule(rule_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM recurring_rules WHERE id = ?", (rule_id,))
        conn.commit()
