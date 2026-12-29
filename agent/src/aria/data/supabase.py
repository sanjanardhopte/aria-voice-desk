from collections.abc import Callable

from supabase import AsyncClient

from aria.data.rows import to_order, to_row
from aria.domain.order import Order, OrderStatus

TABLE = "orders"


class SupabaseOrderRepository:
    def __init__(self, client: AsyncClient, seed: Callable[[], list[Order]]) -> None:
        self._client = client
        self._seed = seed

    async def get(self, order_id: str) -> Order | None:
        query = self._client.table(TABLE).select("*").eq("id", order_id).limit(1)
        response = await query.execute()
        return to_order(response.data[0]) if response.data else None

    async def transition(
        self, order_id: str, current: OrderStatus, target: OrderStatus
    ) -> Order | None:
        query = self._client.table(TABLE).update({"status": target})
        response = await query.eq("id", order_id).eq("status", current).execute()
        return to_order(response.data[0]) if response.data else None

    async def reset(self) -> None:
        rows = [to_row(order) for order in self._seed()]
        await self._client.table(TABLE).upsert(rows).execute()