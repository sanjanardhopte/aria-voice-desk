from collections.abc import Callable
from dataclasses import replace

from aria.domain.order import Order, OrderStatus


class InMemoryOrderRepository:
    def __init__(self, seed: Callable[[], list[Order]]) -> None:
        self._seed = seed
        self._orders: dict[str, Order] = {}
        self._load()

    async def get(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)

    async def transition(
        self, order_id: str, current: OrderStatus, target: OrderStatus
    ) -> Order | None:
        order = self._orders.get(order_id)
        if order is None or order.status is not current:
            return None
        self._orders[order_id] = replace(order, status=target)
        return self._orders[order_id]

    async def reset(self) -> None:
        self._load()

    def _load(self) -> None:
        self._orders = {order.id: order for order in self._seed()}
