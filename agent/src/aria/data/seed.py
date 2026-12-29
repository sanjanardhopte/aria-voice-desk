from datetime import datetime, timedelta

from aria.domain.order import Order, OrderStatus, PaymentMethod


def seed_orders(now: datetime) -> list[Order]:
    return [
        Order(
            "ORD-101", "Priya Sharma", "4321", "Vitamin C Serum (30ml)", 699,
            PaymentMethod.PREPAID, OrderStatus.OUT_FOR_DELIVERY,
            courier="BlueDart", tracking_id="BD-982103", expected_delivery="by 6 PM today",
        ),
        Order(
            "ORD-102", "Rahul Verma", "8890", "Hydrating Sunscreen SPF 50", 499,
            PaymentMethod.PREPAID, OrderStatus.DELIVERED,
            courier="Delhivery", tracking_id="DL-441029", delivered_at=now - timedelta(days=14),
        ),
        Order(
            "ORD-103", "Ananya Patel", "1177", "Green Tea Face Wash + Toner", 850,
            PaymentMethod.COD, OrderStatus.PROCESSING,
            ordered_at=now - timedelta(hours=3),
        ),
        Order(
            "ORD-104", "Karan Mehta", "5602", "Night Repair Cream", 1250,
            PaymentMethod.PREPAID, OrderStatus.DELIVERED,
            courier="BlueDart", tracking_id="BD-982377", delivered_at=now - timedelta(days=3),
        ),
        Order(
            "ORD-105", "Sneha Iyer", "7345", "Skincare Gift Box", 2799,
            PaymentMethod.PREPAID, OrderStatus.SHIPPED,
            courier="Delhivery", tracking_id="DL-441506", expected_delivery="in 2 days",
        ),
        Order(
            "ORD-106", "Imran Khan", "2468", "Rose Toner (glass bottle)", 450,
            PaymentMethod.COD, OrderStatus.DELIVERED,
            courier="BlueDart", tracking_id="BD-982410", delivered_at=now - timedelta(days=1),
        ),
    ]
