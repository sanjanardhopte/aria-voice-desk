from dataclasses import asdict
from datetime import datetime

from aria.domain.order import Order, OrderStatus, PaymentMethod


def to_row(order: Order) -> dict:
    row = asdict(order)
    for key in ("ordered_at", "delivered_at"):
        row[key] = row[key].isoformat() if row[key] else None
    return row


def to_order(row: dict) -> Order:
    return Order(
        **{
            **row,
            "payment": PaymentMethod(row["payment"]),
            "status": OrderStatus(row["status"]),
            "ordered_at": _time(row["ordered_at"]),
            "delivered_at": _time(row["delivered_at"]),
        }
    )


def _time(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None