from datetime import datetime, timedelta

from aria.domain.order import Order, OrderStatus

RETURN_WINDOW = timedelta(days=7)
DAMAGE_REPORT_WINDOW = timedelta(hours=48)


def is_cancellable(order: Order) -> bool:
    return order.status is OrderStatus.PROCESSING


def is_return_window_open(order: Order, now: datetime) -> bool:
    if order.delivered_at is None:
        return False
    elapsed = now - order.delivered_at
    return timedelta(0) <= elapsed <= RETURN_WINDOW


def is_damage_window_open(order: Order, now: datetime) -> bool:
    if order.delivered_at is None:
        return False
    elapsed = now - order.delivered_at
    return timedelta(0) <= elapsed <= DAMAGE_REPORT_WINDOW
