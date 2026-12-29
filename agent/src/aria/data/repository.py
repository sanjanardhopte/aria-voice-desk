from typing import Protocol

from aria.domain.order import Order, OrderStatus


class OrderRepository(Protocol):
    async def get(self, order_id: str) -> Order | None: ...

    async def transition(
        self, order_id: str, current: OrderStatus, target: OrderStatus
    ) -> Order | None: ...

    async def reset(self) -> None: ...
