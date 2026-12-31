import time

from livekit.agents import Agent, llm

from aria.persona.language import detect_explicit_language_request, detect_language
from aria.persona.prompt import build_instructions
from aria.persona.settings import Language, VoiceSettings
from aria.services.cancellation import Execution
from aria.services.cancellation_flow import resolve_cancellation
from aria.tools.handoff import transfer_to_human
from aria.tools.orders import cancel_order, get_order_details, request_return
from aria.tools.publisher import publish_order


class Aria(Agent):
    def __init__(self, settings: VoiceSettings) -> None:
        super().__init__(
            instructions=(
                build_instructions(settings)
                + "\n\nRETURN REQUEST RULES: For a return request, first use "
                "request_return to verify the order and seven-day delivery window. "
                "Ask whether the item is unopened, unused, and in its original "
                "packaging. Only when all three are confirmed may you prepare a "
                "human handoff using reason return_request. Never claim that a "
                "return was approved, submitted, refunded, or completed. A human "
                "support integration is required."
            ),
            tools=[get_order_details, cancel_order, request_return, transfer_to_human],
        )
        self._auto_language = settings.language is Language.AUTO
        self._reply_language: str | None = None
        self._explicit_language: str | None = None

    async def on_user_turn_completed(
        self, turn_ctx: llm.ChatContext, new_message: llm.ChatMessage
    ) -> None:
        # runs once per finished turn, never on partial transcripts
        call = self.session.userdata
        pending = call.cancellations.pending

        note = await resolve_cancellation(
            self.session.userdata,
            self.session.llm,
            [
                f"{item.role}: {item.text_content}"
                for item in turn_ctx.items
                if item.type == "message" and item.role in ("user", "assistant")
            ],
            new_message.text_content or "",
            new_message.metrics.get("started_speaking_at", time.time()),
            lambda: self.session.user_state == "speaking",
        )
        if note:
            turn_ctx.add_message(role="system", content=note)

        if pending and pending.execution is Execution.SUCCEEDED:
            order = await call.orders.find_verified(pending.order_id, pending.phone_last4)
            await publish_order(order)

        if self._auto_language:
            spoken_text = new_message.text_content or ""

            requested_language = detect_explicit_language_request(spoken_text)
            if requested_language:
                self._explicit_language = requested_language

            if self._explicit_language:
                self._reply_language = self._explicit_language
            else:
                heard = detect_language(spoken_text)
                self._reply_language = heard or self._reply_language

            if self._reply_language:
                # the voice reads digits in this language
                code = "en-IN" if self._reply_language == "English" else "hi-IN"
                self.session.tts.update_options(target_language_code=code)
                turn_ctx.add_message(
                    role="system",
                    content=(
                        f"LANGUAGE REQUIREMENT: Reply entirely in "
                        f"{self._reply_language}. This language is supported. "
                        "An explicit customer language preference remains in "
                        "effect until another language is explicitly requested. "
                        "Do not switch based only on incidental words, names, "
                        "or order details. Do not claim that you can only speak "
                        "English or that another supported language is "
                        "unavailable."
                    ),
                )
