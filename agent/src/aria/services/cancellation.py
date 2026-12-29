class CancellationGate:
    def __init__(self) -> None:
        self._asked_at: dict[str, int] = {}

    def confirm(self, order_id: str, turn: int) -> bool:
        if self._asked_at.pop(order_id, None) == turn - 1:
            return True
        self._asked_at[order_id] = turn
        return False