from aria.domain.order import OrderStatus


class OrderError(Exception):
    pass


class VerificationFailed(OrderError):
    pass


class CancellationNotAllowed(OrderError):
    def __init__(self, status: OrderStatus) -> None:
        super().__init__(f"order is {status} and cannot be cancelled")
        self.status = status
