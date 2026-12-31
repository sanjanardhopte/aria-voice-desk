import logging
from collections.abc import Callable

from livekit.agents import llm

from aria.call import CallSession
from aria.domain.errors import OrderError
from aria.domain.order import Order
from aria.persona.settings import Language
from aria.services.cancellation import Confirmation, Execution
from aria.services.confirmation import classify_reply

HISTORY_LIMIT = 6

logger = logging.getLogger(__name__)


def confirmation_question(order: Order, language: Language, latest_speech: str) -> str:
    number = order.id.removeprefix("ORD-")
    hindi = language in (Language.HINDI, Language.HINGLISH) or (
        language is Language.AUTO and any("\u0900" <= char <= "\u097f" for char in latest_speech)
    )
    if hindi:
        return f"क्या मैं आपका order {number}, {order.item}, cancel कर दूँ?"
    return f"Do you want me to cancel order {number}, {order.item}?"


async def resolve_cancellation(
    call: CallSession,
    model: llm.LLM,
    history: list[str],
    reply: str,
    spoke_at: float,
    still_speaking: Callable[[], bool],
) -> str | None:
    """handle one finished customer turn and return a note for the reply model."""
    action = call.cancellations.pending
    if action is None:
        return None

    verdict = Confirmation.UNCLEAR
    if action.heard_before(spoke_at):
        recent = history[-HISTORY_LIMIT:]
        verdict = await classify_reply(model, action.question, reply, recent)
        # they carried on talking, so this reply was not their last word
        if still_speaking():
            verdict = Confirmation.UNCLEAR

    if not call.cancellations.claim(action.action_id, verdict, spoke_at):
        return _not_cancelled(action.order_id, verdict)

    try:
        await call.orders.cancel(action.order_id, action.phone_last4)
    except OrderError as error:
        action.execution = Execution.FAILED
        return f"Order {action.order_id} was not cancelled: {error}. Tell the customer."
    except Exception:
        action.execution = Execution.FAILED
        logger.exception("cancellation failed for %s", action.order_id)
        return (
            f"It is unknown whether order {action.order_id} was cancelled. Do not claim either "
            "way. Check with get_order_details or offer a human."
        )
    action.execution = Execution.SUCCEEDED
    return f"Order {action.order_id} is now cancelled. Tell the customer once."


def _not_cancelled(order_id: str, verdict: Confirmation) -> str:
    note = f"Order {order_id} has NOT been cancelled. "
    if verdict is Confirmation.DENY:
        return note + "The customer declined. Acknowledge it and do not call cancel_order."
    if verdict is Confirmation.CHANGE_REQUEST:
        return note + "The customer wants something else. Help with that."
    return note + (
        "There was no clear answer to a fully heard question. Respond to what they said. "
        "If they still want to cancel, call cancel_order to ask again."
    )
