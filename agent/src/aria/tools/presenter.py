from datetime import datetime

from aria.domain.order import Order
from aria.domain.policy import is_cancellable, is_damage_window_open, is_return_window_open


def order_details(order: Order, now: datetime) -> dict[str, str | int | bool | None]:
    return {
        "order_id": order.id,
        "customer": order.customer,
        "customer_verified": True,
        "item": order.item,
        "value_in_rupees": order.value,
        "payment": order.payment,
        "status": order.status,
        "courier": order.courier,
        "tracking_id": order.tracking_id,
        "expected_delivery": order.expected_delivery,
        "days_since_delivery": (now - order.delivered_at).days if order.delivered_at else None,
        "can_cancel": is_cancellable(order),
        "return_window_open": is_return_window_open(order, now),
        "damage_report_open": is_damage_window_open(order, now),
    }