import json
import math
import time
from dataclasses import replace

from livekit import rtc
from livekit.agents import Agent, llm

from aria.persona.language import detect_explicit_language_request, detect_language
from aria.persona.prompt import build_instructions
from aria.persona.settings import Language, Tone, VoiceSettings
from aria.services.cancellation import Execution
from aria.services.cancellation_flow import resolve_cancellation
from aria.tools.handoff import transfer_to_human
from aria.tools.orders import cancel_order, get_order_details, request_return
from aria.tools.publisher import publish_order

RETURN_RULES = (
    "\n\nRETURN REQUEST RULES: For a return request, first use "
    "request_return to verify the order and seven-day delivery window. "
    "Ask whether the item is unopened, unused, and in its original "
    "packaging. Only when all three are confirmed may you prepare a "
    "human handoff using reason return_request. Never claim that a "
    "return was approved, submitted, refunded, or completed. A human "
    "support integration is required."
)


def _agent_instructions(
    settings: VoiceSettings,
    reply_language: str | None,
) -> str:
    instructions = build_instructions(settings) + RETURN_RULES

    if reply_language:
        instructions += (
            "\n\nACTIVE LANGUAGE REQUIREMENT: "
            f"Reply entirely in {reply_language}. "
            "This is the customer's explicit language preference. "
            "It overrides automatic language detection and any previous "
            "language preference. Keep using this language until the "
            "customer explicitly requests another supported language. "
            "Never claim that company policy requires a different language. "
            "English, Hindi and Hinglish are all supported."
        )

    return instructions


class Aria(Agent):
    def __init__(self, settings: VoiceSettings) -> None:
        self._settings = settings
        super().__init__(
            instructions=_agent_instructions(settings, None),
            tools=[get_order_details, cancel_order, request_return, transfer_to_human],
        )
        self._auto_language = settings.language is Language.AUTO
        self._reply_language: str | None = None
        self._explicit_language: str | None = None

    async def handle_live_settings_rpc(
        self,
        data: rtc.RpcInvocationData,
    ) -> str:
        """Apply the two settings supported during an active call."""

        def response(ok: bool, message: str) -> str:
            return json.dumps({"ok": ok, "message": message})

        # Browser participant identities are generated with this prefix.
        if not data.caller_identity.startswith("caller-"):
            return response(False, "Unauthorized participant.")

        if len(data.payload) > 256:
            return response(False, "Settings payload is too large.")

        try:
            payload = json.loads(data.payload)
        except (json.JSONDecodeError, TypeError):
            return response(False, "Invalid settings payload.")

        if not isinstance(payload, dict) or set(payload) != {"speed", "tone"}:
            return response(False, "Only speed and tone can be changed live.")

        speed = payload["speed"]
        if isinstance(speed, bool) or not isinstance(speed, int | float):
            return response(False, "Speed must be a number between 0.7 and 1.3.")

        try:
            speed = float(speed)
        except (OverflowError, ValueError):
            return response(False, "Speed must be a number between 0.7 and 1.3.")

        if not math.isfinite(speed) or not 0.7 <= speed <= 1.3:
            return response(False, "Speed must be between 0.7 and 1.3.")

        try:
            tone = Tone(payload["tone"])
        except (ValueError, TypeError):
            return response(False, "Unsupported speaking tone.")

        updated = replace(self._settings, speed=speed, tone=tone)

        try:
            await self.update_instructions(
                _agent_instructions(updated, self._reply_language)
            )
            self.session.tts.update_options(pace=updated.speed)
        except (ValueError, RuntimeError, AttributeError):
            return response(False, "The live settings could not be applied.")

        self._settings = updated
        return response(True, "Live settings updated.")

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
                # Update the agent's active instructions, not just this turn.
                await self.update_instructions(
                    _agent_instructions(self._settings, self._reply_language)
                )

                # Match speech synthesis to the selected language.
                code = "en-IN" if self._reply_language == "English" else "hi-IN"
                self.session.tts.update_options(target_language_code=code)
        else:
            # the manager's choice wins, whatever the customer speaks
            chosen = self._settings.language.value.title()
            turn_ctx.add_message(
                role="system",
                content=f"Reply only in {chosen}, even if the customer used another language.",
            )
