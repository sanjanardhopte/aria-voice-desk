from dataclasses import dataclass, field
from datetime import UTC, datetime

from aria.data.memory import InMemoryOrderRepository
from aria.data.seed import seed_orders
from aria.services.cancellation import CancellationGate
from aria.services.orders import OrderService


@dataclass(frozen=True, slots=True)
class Handoff:
    reason: str
    summary: str
    customer: str | None
    order_id: str | None


@dataclass(slots=True)
class CallSession:
    orders: OrderService
    cancellations: CancellationGate = field(default_factory=CancellationGate)
    customers: dict[str, str] = field(default_factory=dict)
    handoff: Handoff | None = None

    @classmethod
    def create(cls) -> "CallSession":
        repository = InMemoryOrderRepository(lambda: seed_orders(datetime.now(UTC)))
        return cls(OrderService(repository))