from dataclasses import dataclass, field

from aria.data.factory import create_order_repository
from aria.domain.order import Order
from aria.persona.settings import Language
from aria.services.attempts import AttemptLimiter
from aria.services.cancellation import CancellationGate
from aria.services.orders import OrderService


@dataclass(frozen=True, slots=True)
class Handoff:
    reason: str
    summary: str
    customer: str | None
    order_id: str | None
    customer_verified: bool = False


@dataclass(slots=True)
class CallSession:
    orders: OrderService
    cancellations: CancellationGate = field(default_factory=CancellationGate)
    attempts: AttemptLimiter = field(default_factory=AttemptLimiter)
    customers: dict[str, str] = field(default_factory=dict)
    verified_order: Order | None = None
    handoff: Handoff | None = None
    language: Language = Language.AUTO

    @classmethod
    async def create(cls, language: Language = Language.AUTO) -> "CallSession":
        return cls(OrderService(await create_order_repository()), language=language)
