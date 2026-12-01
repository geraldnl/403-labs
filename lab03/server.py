import csv
from datetime import date, datetime
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("pharmacy-stock")
DATA_PATH = Path(__file__).resolve().parent / "data" / "pharmacy_stock.csv"


def load_rows() -> list[dict]:
    with open(DATA_PATH, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_rows(rows: list[dict], fieldnames: list[str]) -> None:
    with open(DATA_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _parse_date(raw: str) -> date | None:
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(raw.strip(), fmt).date()
        except ValueError:
            continue
    return None


@mcp.tool()
def check_stock(item: str, strength: str = "") -> list[dict]:
    """Return stock rows whose item name contains item (and strength, if given)."""
    rows = [r for r in load_rows() if item.lower() in r["item"].lower()]
    if strength:
        rows = [r for r in rows if strength.lower() in r["strength"].lower()]
    return rows


@mcp.tool()
def search_items(query: str) -> list[dict]:
    """Search pharmacy stock by matching query against item name, strength, or form."""
    q = query.strip().lower()
    if not q:
        return []
    return [
        r
        for r in load_rows()
        if q in r.get("item", "").lower()
        or q in r.get("strength", "").lower()
        or q in r.get("form", "").lower()
    ]


@mcp.tool()
def list_expiring(days: int = 60) -> list[dict]:
    """Return items whose expiry_date falls within the next `days` calendar days."""
    if days < 0:
        return [{"error": "days must be non-negative"}]
    today = date.today()
    expiring = []
    for r in load_rows():
        exp = _parse_date(r.get("expiry_date", ""))
        if exp is not None:
            days_left = (exp - today).days
            if days_left <= days:
                item_copy = dict(r)
                item_copy["days_until_expiry"] = days_left
                expiring.append(item_copy)
    return expiring


@mcp.tool()
def record_sale(item: str, strength: str = "", qty: int = 1) -> dict:
    """Record a pharmacy sale of `qty` packs for `item` (optional `strength`).

    Refuses the sale if `qty` is not positive, the item is not found, or
    available stock is less than `qty`. Never allows negative stock.
    """
    if qty <= 0:
        return {"status": "refused", "reason": "Quantity must be greater than zero."}

    with open(DATA_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        rows = list(reader)

    matches = [
        idx
        for idx, r in enumerate(rows)
        if item.lower() in r.get("item", "").lower()
        and (not strength or strength.lower() in r.get("strength", "").lower())
    ]

    if not matches:
        return {
            "status": "refused",
            "reason": f"No stock item found matching '{item}' {strength}".strip(),
        }

    idx = matches[0]
    current_qty = int(float(rows[idx].get("quantity", "0")))
    if qty > current_qty:
        return {
            "status": "refused",
            "reason": (
                f"Insufficient stock for {rows[idx]['item']} {rows[idx].get('strength', '')}: "
                f"requested {qty}, available {current_qty}."
            ).strip(),
        }

    new_qty = current_qty - qty
    rows[idx]["quantity"] = str(new_qty)
    save_rows(rows, fieldnames)

    unit_price = float(rows[idx].get("unit_price_ghs", "0") or 0)
    total_ghs = round(qty * unit_price, 2)
    return {
        "status": "recorded",
        "item": rows[idx]["item"],
        "strength": rows[idx].get("strength", ""),
        "qty_sold": qty,
        "remaining_qty": new_qty,
        "total_price_ghs": total_ghs,
    }


if __name__ == "__main__":
    mcp.run()