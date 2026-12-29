MAX_REPLY_PARTS = 2


class CancellationGate:
    def __init__(self) -> None:
        self._asked_at: dict[str, int] = {}

    def confirm(self, order_id: str, roles: list[str]) -> bool:
        asked_at = self._asked_at.get(order_id)
        if asked_at is not None:
            since = roles[asked_at:]
            if "assistant" not in since:
                return False
            replies = since[since.index("assistant") + 1 :]
            if not replies:
                return False
            if len(replies) <= MAX_REPLY_PARTS and set(replies) == {"user"}:
                del self._asked_at[order_id]
                return True
        self._asked_at[order_id] = len(roles)
        return False