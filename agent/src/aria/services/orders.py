from aria.data.repository import OrderRepository
from aria.domain.errors import CancellationNotAllowed, VerificationFailed
from aria.domain.identifiers import normalize_order_id, normalize_phone_digits
from aria.domain.order import Order, OrderStatus
from aria.domain.policy import is_cancellable


class OrderService:
    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    async def find_verified(self, order_id: str, phone_last4: str) -> Order:
        normalized_id = normalize_order_id(order_id)
        order = await self._repository.get(normalized_id) if normalized_id else None
        if order is None or order.phone_last4 != normalize_phone_digits(phone_last4):
            raise VerificationFailed
        return order

    async def cancel(self, order_id: str, phone_last4: str) -> Order:
        order = await self.find_verified(order_id, phone_last4)
        if not is_cancellable(order):
            raise CancellationNotAllowed(order.status)
        cancelled = await self._repository.transition(
            order.id, order.status, OrderStatus.CANCELLED
        )
        if cancelled is None:
            latest = await self.find_verified(order_id, phone_last4)
            raise CancellationNotAllowed(latest.status)
        return cancelled
