from typing import Literal

from livekit.agents import RunContext, function_tool

from aria.call import CallSession, Handoff
from aria.domain.identifiers import normalize_order_id

import json
from dataclasses import asdict 
from aria.tools.publisher import publish

@function_tool
async def transfer_to_human(
    context: RunContext[CallSession],
    reason: Literal["damaged_item", "customer_request", "not_covered", "verification_failed"],
    summary: str,
    order_id: str | None = None,
) -> dict:
    """Hand the call to a human support person.

    Args:
        reason: Why the call is being handed over.
        summary: One or two English sentences so the customer need not repeat themselves.
        order_id: Related order ID, if known.
    """
    call = context.userdata
    if call.handoff:
        return {
            "result": "already_transferred",
            "next_step": "Do not announce it again. Answer what the customer just said.",
        }
    normalized_id = normalize_order_id(order_id or "")
    call.handoff = Handoff(reason, summary, call.customers.get(normalized_id), normalized_id)
    context.session.input.set_audio_enabled(False)
    await publish(handoff=json.dumps(asdict(call.handoff)))
    return {"result": "transferred", "next_step": "Say once you are connecting them, then stop."}
