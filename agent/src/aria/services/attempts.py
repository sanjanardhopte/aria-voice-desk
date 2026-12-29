MAX_FAILED_ATTEMPTS = 3


class AttemptLimiter:
    def __init__(self) -> None:
        self._failed: set[tuple[str, str]] = set()

    def record(self, order_id: str, phone_last4: str) -> None:
        self._failed.add((order_id, phone_last4))

    @property
    def is_locked(self) -> bool:
        return len(self._failed) >= MAX_FAILED_ATTEMPTS
        