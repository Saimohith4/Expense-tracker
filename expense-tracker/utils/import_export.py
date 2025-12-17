import csv
import json
import shutil
from pathlib import Path
from typing import Dict

from openpyxl import load_workbook

from db.repository import (
    get_transactions,
    add_transaction,
    get_categories,
    add_category,
    DB_PATH,
)

# ---------- Helpers ----------

def _get_category_map() -> Dict[str, int]:
    categories = get_categories()
    return {c["name"]: c["id"] for c in categories}


def _get_or_create_category(name: str, tx_type: str) -> int | None:
    if not name:
        return None

    category_map = _get_category_map()
    if name in category_map:
        return category_map[name]

    return add_category(name, tx_type)


# ---------- CSV EXPORT ----------

def export_transactions_csv(path: Path) -> None:
    rows = get_transactions()
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["date", "type", "category", "amount", "payment_method", "tags", "note"]
        )
        for r in rows:
            writer.writerow(
                [
                    r["date"],
                    r["type"],
                    r["category"],
                    r["amount"],
                    r["payment_method"],
                    r["tags"],
                    r["note"],
                ]
            )


# ---------- CSV IMPORT ----------

def import_transactions_csv(path: Path) -> int:
    count = 0
    with path.open("r", newline="", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)

        for row in reader:
            try:
                amount = float(row.get("amount", 0))
            except ValueError:
                continue

            tx_type = (row.get("type") or "expense").lower()
            category_name = row.get("category") or ""

            category_id = _get_or_create_category(category_name, tx_type)

            add_transaction(
                date=row.get("date", ""),
                amount=amount,
                tx_type=tx_type,
                category_id=category_id,
                payment_method=row.get("payment_method", ""),
                tags=row.get("tags", ""),
                note=row.get("note", ""),
            )
            count += 1

    return count


# ---------- XLSX IMPORT ----------

def import_transactions_excel(path: Path) -> int:
    wb = load_workbook(path)
    ws = wb.active

    headers = [str(c.value).strip().lower() for c in ws[1]]
    count = 0

    for row in ws.iter_rows(min_row=2, values_only=True):
        data = dict(zip(headers, row))

        try:
            amount = float(data.get("amount", 0))
        except Exception:
            continue

        tx_type = (data.get("type") or "expense").lower()
        category_name = data.get("category") or ""

        category_id = _get_or_create_category(category_name, tx_type)

        add_transaction(
            date=str(data.get("date") or ""),
            amount=amount,
            tx_type=tx_type,
            category_id=category_id,
            payment_method=str(data.get("payment_method") or ""),
            tags=str(data.get("tags") or ""),
            note=str(data.get("note") or ""),
        )

        count += 1

    return count


# ---------- JSON EXPORT ----------

def export_transactions_json(path: Path) -> None:
    rows = get_transactions()
    with path.open("w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)


# ---------- BACKUP / RESTORE ----------

def backup_db(target_path: Path) -> None:
    shutil.copy2(DB_PATH, target_path)


def restore_db(source_path: Path) -> None:
    shutil.copy2(source_path, DB_PATH)
