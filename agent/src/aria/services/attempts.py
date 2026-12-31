MAX_FAILED_ATTEMPTS = 3


class AttemptLimiter:
    def __init__(self) -> None:
        self._failed = 0

    def record(self, order_id: str, phone_last4: str) -> None:
        # Count every failed verification, including repeated identical values.
        self._failed += 1

    @property
    def is_locked(self) -> bool:
        return self._failed >= MAX_FAILED_ATTEMPTS
