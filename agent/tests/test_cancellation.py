import asyncio
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from aria.call import CallSession
from aria.data.memory import InMemoryOrderRepository
from aria.data.seed import seed_orders
from aria.domain.order import OrderStatus
from aria.persona.settings import Language
from aria.services.cancellation import CancellationGate, Confirmation, Execution
from aria.services.cancellation_flow import confirmation_question, resolve_cancellation
from aria.services.confirmation import classify_reply
from aria.services.orders import OrderService


class Clock:
    now = 100.0

    def __call__(self):
        return self.now


class FakeModel:
    # stands in for gemini: these tests check what the code does with a label
    def __init__(self, answer="CONFIRM", delay=0.0):
        self.answer, self.delay, self.calls = answer, delay, 0

    def chat(self, chat_ctx):
        self.calls += 1
        return self

    async def collect(self):
        await asyncio.sleep(self.delay)
        if isinstance(self.answer, Exception):
            raise self.answer
        return SimpleNamespace(text=self.answer)


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def call(clock):
    repository = InMemoryOrderRepository(lambda: seed_orders(datetime.now(UTC)))
    return CallSession(OrderService(repository), cancellations=CancellationGate(clock))


def ask(call, clock, interrupted=False):
    action = call.cancellations.start("ORD-103", "1177", "Cancel order 103?")
    clock.now += 2
    call.cancellations.question_finished(action.action_id, interrupted)
    return action


async def answer(call, clock, model, reply="haan kar do", spoke_at=None, speaking=False):
    spoke_at = clock.now + 1 if spoke_at is None else spoke_at
    return await resolve_cancellation(call, model, [], reply, spoke_at, lambda: speaking)


async def status(call):
    return (await call.orders.find_verified("ORD-103", "1177")).status


async def test_confirm_cancels(call, clock):
    action = ask(call, clock)
    await answer(call, clock, FakeModel())
    assert await status(call) is OrderStatus.CANCELLED
    assert action.execution is Execution.SUCCEEDED


@pytest.mark.parametrize(
    "label", ["DENY", "UNCLEAR", "CHANGE_REQUEST", "yes", "CONFIRM or DENY", "", RuntimeError()]
)
async def test_anything_else_clears_the_action(call, clock, label):
    ask(call, clock)
    await answer(call, clock, FakeModel(label))
    assert call.cancellations.pending is None
    assert await status(call) is OrderStatus.PROCESSING


async def test_interrupted_question_never_reaches_the_model(call, clock):
    ask(call, clock, interrupted=True)
    model = FakeModel()
    await answer(call, clock, model)
    assert model.calls == 0
    assert await status(call) is OrderStatus.PROCESSING


async def test_reply_that_started_during_the_question_is_ignored(call, clock):
    ask(call, clock)
    await answer(call, clock, FakeModel(), spoke_at=clock.now - 1)
    assert await status(call) is OrderStatus.PROCESSING


async def test_still_speaking_blocks_execution(call, clock):
    ask(call, clock)
    await answer(call, clock, FakeModel(), speaking=True)
    assert await status(call) is OrderStatus.PROCESSING


async def test_stale_confirmation(call, clock):
    ask(call, clock)
    clock.now += 61
    await answer(call, clock, FakeModel())
    assert await status(call) is OrderStatus.PROCESSING


async def test_one_confirmation_cannot_be_replayed(call, clock):
    action = ask(call, clock)
    model = FakeModel()
    await answer(call, clock, model)
    assert await answer(call, clock, model) is None
    assert not call.cancellations.claim(action.action_id, Confirmation.CONFIRM, clock.now + 1)
    assert model.calls == 1


def test_older_question_cannot_authorise_a_newer_order(call, clock):
    old = ask(call, clock)
    new = call.cancellations.start("ORD-999", "0000", "Cancel order 999?")
    assert not call.cancellations.claim(old.action_id, Confirmation.CONFIRM, clock.now + 1)
    assert call.cancellations.pending is new


def test_does_not_ask_twice_while_asking(call):
    assert call.cancellations.start("ORD-103", "1177", "q")
    assert call.cancellations.start("ORD-103", "1177", "q") is None


async def test_backend_rechecks_eligibility(call, clock):
    ask(call, clock)
    await call.orders.cancel("ORD-103", "1177")
    assert "not cancelled" in await answer(call, clock, FakeModel())


async def test_slow_model_fails_closed():
    result = await classify_reply(FakeModel(delay=1), "q", "yes", [], timeout=0.01)
    assert result is Confirmation.UNCLEAR


async def test_question_follows_the_language(call):
    order = await call.orders.find_verified("ORD-103", "1177")
    assert confirmation_question(order, Language.AUTO, "cancel it").startswith("Do you")
    assert "क्या" in confirmation_question(order, Language.AUTO, "कैंसल करो")
