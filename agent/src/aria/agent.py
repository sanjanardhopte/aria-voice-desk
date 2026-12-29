from livekit.agents import Agent

from aria.persona.prompt import INSTRUCTIONS
from aria.tools.handoff import transfer_to_human
from aria.tools.orders import cancel_order, get_order_details


class Aria(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=INSTRUCTIONS,
            tools=[get_order_details, cancel_order, transfer_to_human],
        )