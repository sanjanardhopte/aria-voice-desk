import os
from datetime import UTC, datetime

from supabase import acreate_client

from aria.data.memory import InMemoryOrderRepository
from aria.data.repository import OrderRepository
from aria.data.seed import seed_orders
from aria.data.supabase import SupabaseOrderRepository


async def create_order_repository() -> OrderRepository:
    url, key = os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_SECRET_KEY")
    if not (url and key):
        return InMemoryOrderRepository(_fresh_orders)
    return SupabaseOrderRepository(await acreate_client(url, key), _fresh_orders)


def _fresh_orders():
    return seed_orders(datetime.now(UTC))