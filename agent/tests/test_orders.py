from datetime import UTC, datetime

import pytest

from aria.data.memory import InMemoryOrderRepository
from aria.data.seed import seed_orders
from aria.domain.errors import CancellationNotAllowed, VerificationFailed
from aria.domain.order import OrderStatus
from aria.domain.policy import is_damage_window_open, is_return_window_open
from aria.services.orders import OrderService

NOW = datetime(2026, 12, 29, 12, tzinfo=UTC)


@pytest.fixture
def repository():
    return InMemoryOrderRepository(lambda: seed_orders(NOW))


@pytest.fixture
def service(repository):
    return OrderService(repository)


@pytest.mark.parametrize(
    ("order_id", "digits"), [("ORD-103", "0000"), ("ORD-999", "1177"), ("", "")]
)
async def test_wrong_details_reveal_nothing(service, order_id, digits):
    with pytest.raises(VerificationFailed):
        await service.find_verified(order_id, digits)


async def test_cancels_processing_order(service):
    await service.cancel("ORD-103", "1177")
    order = await service.find_verified("ORD-103", "1177")
    assert order.status is OrderStatus.CANCELLED


@pytest.mark.parametrize(
    ("order_id", "digits"),
    [("101", "4321"), ("102", "8890"), ("104", "5602"), ("105", "7345"), ("106", "2468")],
)
async def test_refuses_to_cancel_outside_processing(service, order_id, digits):
    with pytest.raises(CancellationNotAllowed):
        await service.cancel(order_id, digits)


async def test_reset_restores_cancelled_order(service, repository):
    await service.cancel("ORD-103", "1177")
    await repository.reset()
    order = await service.find_verified("ORD-103", "1177")
    assert order.status is OrderStatus.PROCESSING


async def test_policy_windows(service):
    recent = await service.find_verified("ORD-106", "2468")
    old = await service.find_verified("ORD-102", "8890")
    assert is_damage_window_open(recent, NOW) and is_return_window_open(recent, NOW)
    assert not is_damage_window_open(old, NOW) and not is_return_window_open(old, NOW)
