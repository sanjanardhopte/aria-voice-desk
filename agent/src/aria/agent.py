from livekit.agents import Agent

from aria.persona.prompt import build_instructions
from aria.persona.settings import VoiceSettings
from aria.tools.handoff import transfer_to_human
from aria.tools.orders import cancel_order, get_order_details


class Aria(Agent):
    def __init__(self, settings: VoiceSettings) -> None:
        super().__init__(
            instructions=build_instructions(settings),
            tools=[get_order_details, cancel_order, transfer_to_human],
        )