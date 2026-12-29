from datetime import UTC, datetime

from aria.data.rows import to_order, to_row
from aria.data.seed import seed_orders


def test_orders_survive_a_database_round_trip():
    for order in seed_orders(datetime(2026, 12, 29, tzinfo=UTC)):
        assert to_order(to_row(order)) == order