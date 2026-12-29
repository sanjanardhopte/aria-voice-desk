from datetime import UTC, datetime

from livekit.agents import RunContext, function_tool
from livekit.agents.llm import ToolError

from aria.call import CallSession
from aria.domain.errors import CancellationNotAllowed, VerificationFailed
from aria.domain.identifiers import normalize_order_id, normalize_phone_digits
from aria.domain.order import Order
from aria.domain.policy import is_cancellable
from aria.tools.presenter import order_details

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
    return order_details(order, datetime.now(UTC))


@function_tool
async def cancel_order(
    context: RunContext[CallSession], order_id: str, phone_last4: str
) -> dict:
    """Use only when the customer asks to cancel. Call again after a clear yes.

    Args:
        order_id: Order ID spoken by the customer.
        phone_last4: Last four digits of the customer's phone number.
    """
    call = context.userdata
    order = await _verified_order(call, order_id, phone_last4)
    if not is_cancellable(order):
        raise ToolError(f"{order.id} is {order.status} and cannot be cancelled.")
    if not call.cancellations.confirm(order.id, _message_roles(context)):
        return {
            "result": "confirmation_required",
            "order_id": order.id,
            "item": order.item,
            "next_step": "Ask for confirmation and wait. Do not call again until they answer.",
        }
    try:
        cancelled = await call.orders.cancel(order.id, phone_last4)
    except CancellationNotAllowed as error:
        raise ToolError(str(error)) from error
    return {"result": "cancelled", "order_id": cancelled.id}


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


def _message_roles(context: RunContext[CallSession]) -> list[str]:
    return [item.role for item in context.session.history.items if item.type == "message"]

    