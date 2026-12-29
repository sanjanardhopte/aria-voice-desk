from datetime import UTC, datetime

from aria.data.seed import seed_orders
from aria.tools.presenter import order_details


def test_recent_delivery_keeps_windows_open():
    now = datetime(2026, 12, 29, 12, tzinfo=UTC)
    orders = {order.id: order for order in seed_orders(now)}
    details = order_details(orders["ORD-106"], now)
    assert details["damage_report_open"] and details["return_window_open"]
    assert not details["can_cancel"]