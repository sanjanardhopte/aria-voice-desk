from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class OrderStatus(StrEnum):
    PROCESSING = "Processing"
    SHIPPED = "Shipped"
    OUT_FOR_DELIVERY = "Out for Delivery"
    DELIVERED = "Delivered"
    CANCELLED = "Cancelled"


class PaymentMethod(StrEnum):
    PREPAID = "Prepaid"
    COD = "COD"


@dataclass(frozen=True, slots=True)
class Order:
    id: str
    customer: str
    phone_last4: str
    item: str
    value: int
    payment: PaymentMethod
    status: OrderStatus
    courier: str | None = None
    tracking_id: str | None = None
    ordered_at: datetime | None = None
    delivered_at: datetime | None = None
    expected_delivery: str | None = None
