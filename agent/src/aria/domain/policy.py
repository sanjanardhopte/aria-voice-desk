from datetime import datetime, timedelta

from aria.domain.order import Order, OrderStatus

RETURN_WINDOW = timedelta(days=7)
DAMAGE_REPORT_WINDOW = timedelta(hours=48)


def is_cancellable(order: Order) -> bool:
    return order.status is OrderStatus.PROCESSING


def is_return_window_open(order: Order, now: datetime) -> bool:
    return order.delivered_at is not None and now - order.delivered_at <= RETURN_WINDOW


def is_damage_window_open(order: Order, now: datetime) -> bool:
    return order.delivered_at is not None and now - order.delivered_at <= DAMAGE_REPORT_WINDOW
