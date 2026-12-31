import json
from dataclasses import asdict
from typing import Literal

from livekit.agents import RunContext, function_tool

from aria.call import CallSession, Handoff
from aria.tools.publisher import publish


@function_tool
async def transfer_to_human(
    context: RunContext[CallSession],
    reason: Literal["damaged_item", "customer_request", "not_covered", "verification_failed", "return_request"],
    summary: str,
    order_id: str | None = None,
) -> dict:
    """Prepare a human-support handoff.

    Args:
        reason: Why the customer needs human support.
        summary: One or two concise sentences describing the customer's request.
        order_id: Optional order reference. Verified session data takes precedence.
    """
    call = context.userdata

    if call.handoff is not None:
        return {
            "result": "already_prepared",
            "next_step": "The handoff is already prepared. Do not announce another transfer or claim that a human agent has joined.",
        }

    # Never trust an order ID supplied only by the language model.
    verified = call.verified_order
    call.handoff = Handoff(
        reason=reason,
        summary=summary[:1000],
        customer=verified.customer if verified else None,
        order_id=verified.id if verified else None,
        customer_verified=verified is not None,
    )

    context.session.input.set_audio_enabled(False)
    await publish(handoff=json.dumps(asdict(call.handoff), ensure_ascii=False))

    return {
        "result": "handoff_prepared",
        "next_step": (
            "Tell the customer their request has been prepared for human support. "
            "The demo has no staffed support queue. Do not claim that the case was sent to a queue, that a human has joined, or that a live transfer is complete."
        ),
    }
