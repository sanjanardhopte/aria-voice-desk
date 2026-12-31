import json
from datetime import UTC, datetime

from livekit.agents import get_job_context

from aria.domain.order import Order
from aria.tools.presenter import order_details


async def publish(**attributes: str) -> None:
    await get_job_context().room.local_participant.set_attributes(attributes)


async def publish_order(order: Order) -> dict:
    details = order_details(order, datetime.now(UTC))
    await publish(order=json.dumps(details))
    return details
