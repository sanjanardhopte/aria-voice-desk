import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

PENDING_TTL_SECONDS = 60.0


class Confirmation(StrEnum):
    CONFIRM = "CONFIRM"
    DENY = "DENY"
    UNCLEAR = "UNCLEAR"
    CHANGE_REQUEST = "CHANGE_REQUEST"


class Execution(StrEnum):
    NOT_STARTED = "not_started"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


@dataclass(slots=True)
class PendingCancellation:
    action_id: str
    order_id: str
    phone_last4: str
    question: str
    created_at: float
    expires_at: float
    # set only after the whole question has been played
    asked_at: float | None = None
    interrupted: bool = False
    confirmation: Confirmation | None = None
    execution: Execution = Execution.NOT_STARTED

    def heard_before(self, spoke_at: float) -> bool:
        # a reply that started before the question ended cannot answer it
        return not self.interrupted and self.asked_at is not None and spoke_at >= self.asked_at


class CancellationGate:
    def __init__(
        self, clock: Callable[[], float] = time.time, ttl: float = PENDING_TTL_SECONDS
    ) -> None:
        self._clock = clock
        self._ttl = ttl
        self.pending: PendingCancellation | None = None

    def start(self, order_id: str, phone_last4: str, question: str) -> PendingCancellation | None:
        current = self.pending
        if current and current.order_id == order_id and self._still_asking(current):
            return None
        now = self._clock()
        self.pending = PendingCancellation(
            uuid.uuid4().hex, order_id, phone_last4, question, now, now + self._ttl
        )
        return self.pending

    def question_finished(self, action_id: str, interrupted: bool) -> None:
        action = self._current(action_id)
        if action is None:
            return
        action.interrupted = interrupted
        if not interrupted:
            action.asked_at = self._clock()

    def claim(self, action_id: str, confirmation: Confirmation, spoke_at: float) -> bool:
        """consume the pending action; true only if it may be executed now."""
        action = self._current(action_id)
        if action is None:
            return False
        # one reply per question, whatever the outcome
        self.pending = None
        action.confirmation = confirmation
        allowed = (
            confirmation is Confirmation.CONFIRM
            and action.heard_before(spoke_at)
            and self._clock() < action.expires_at
        )
        if allowed:
            action.execution = Execution.RUNNING
        return allowed

    def _current(self, action_id: str) -> PendingCancellation | None:
        return self.pending if self.pending and self.pending.action_id == action_id else None

    def _still_asking(self, action: PendingCancellation) -> bool:
        return (
            action.asked_at is None and not action.interrupted and self._clock() < action.expires_at
        )