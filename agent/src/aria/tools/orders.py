from livekit.agents import RunContext, function_tool
from livekit.agents.llm import ToolError

from aria.call import CallSession
from aria.domain.errors import VerificationFailed
from aria.domain.identifiers import normalize_order_id, normalize_phone_digits
from aria.domain.order import Order
from aria.domain.policy import is_cancellable
from aria.services.cancellation_flow import confirmation_question
from aria.tools.publisher import publish_order

REPLY_HINT = (
    "Say only the status and delivery details, then ask how you can help. "
    "Do not mention cancellation, returns or damage unless the customer asks."
)

INCOMPLETE = "Ask for a three digit order ID and exactly four phone digits. Do not guess."
MISMATCH = (
    "The details did not match. Tell the customer this, then ask for both again. "
    "Do not reuse earlier values."
)
LOCKED = (
    "Verification is locked for this call. Do not try again. "
    "Tell the customer and call transfer_to_human with reason verification_failed."
)


@function_tool
async def get_order_details(
    context: RunContext[CallSession], order_id: str, phone_last4: str
) -> dict:
    """Look up an order after the customer has given both values.

    Args:
        order_id: Order ID spoken by the customer, such as ORD-103.
        phone_last4: Last four digits of the customer's phone number.
    """
    order = await _verified_order(context.userdata, order_id, phone_last4)
    return {**await publish_order(order), "reply_hint": REPLY_HINT}


@function_tool
async def cancel_order(context: RunContext[CallSession], order_id: str, phone_last4: str) -> None:
    """Use only when the customer asks to cancel. It asks them to confirm aloud by itself.

    Args:
        order_id: Order ID spoken by the customer.
        phone_last4: Last four digits of the customer's phone number.
    """
    call = context.userdata
    order = await _verified_order(call, order_id, phone_last4)
    if not is_cancellable(order):
        raise ToolError(f"{order.id} is {order.status} and cannot be cancelled.")
    question = confirmation_question(order, call.language, _latest_speech(context))
    action = call.cancellations.start(order.id, order.phone_last4, question)
    if action is None:
        return
    # not awaited: the question plays after this tool has finished
    handle = context.session.say(question)
    handle.add_done_callback(
        lambda done: call.cancellations.question_finished(
            action.action_id, done.interrupted or done.exception() is not None
        )
    )


async def _verified_order(call: CallSession, order_id: str, phone_last4: str) -> Order:
    if call.attempts.is_locked:
        raise ToolError(LOCKED)
    normalized_id = normalize_order_id(order_id)
    digits = normalize_phone_digits(phone_last4)
    if not (normalized_id and digits):
        raise ToolError(INCOMPLETE)
    try:
        order = await call.orders.find_verified(normalized_id, digits)
    except VerificationFailed as error:
        call.attempts.record(normalized_id, digits)
        raise ToolError(LOCKED if call.attempts.is_locked else MISMATCH) from error
    call.customers[order.id] = order.customer
    return order


def _latest_speech(context: RunContext[CallSession]) -> str:
    for item in reversed(context.session.history.items):
        if item.type == "message" and item.role == "user":
            return item.text_content or ""
    return ""
