import asyncio
import json
from dataclasses import asdict

from dotenv import find_dotenv, load_dotenv
from livekit import agents
from livekit.agents import (
    AgentServer,
    AgentSession,
    TurnHandlingOptions,
    inference,
)
from livekit.plugins import deepgram, google, sarvam

from aria.agent import Aria
from aria.backstop import promised_handoff
from aria.call import CallSession, Handoff
from aria.data.factory import create_order_repository
from aria.persona.prompt import greeting_for
from aria.persona.settings import VoiceSettings

load_dotenv(find_dotenv(usecwd=True))

server = AgentServer()


@server.rtc_session(agent_name="aria")
async def handle_call(ctx: agents.JobContext) -> None:
    settings = VoiceSettings.from_json(ctx.job.metadata)

    session = AgentSession[CallSession](
        userdata=await CallSession.create(settings.language),

        stt=deepgram.STT(
            model="nova-3",
            language=settings.stt_language,
        ),

        llm=google.LLM(
            model="gemini-3.5-flash-lite",
        ),

        tts=sarvam.TTS(
            target_language_code=settings.tts_language,
            model="bulbul:v3",
            speaker=settings.voice,
            pace=settings.speed,
        ),

        user_away_timeout=10,
        turn_handling=TurnHandlingOptions(
            turn_detection=inference.TurnDetector(),
            endpointing={
                "min_delay": 0.6,
                "max_delay": 1.8,
            },
        ),
    )

    aria = Aria(settings)

    await session.start(
        room=ctx.room,
        agent=aria,
    )

    ctx.room.local_participant.register_rpc_method(
        "aria.update_live_settings",
        aria.handle_live_settings_rpc,
    )

    async def reset_demo(_data) -> str:
        await (await create_order_repository()).reset()
        return "ok"

    ctx.room.local_participant.register_rpc_method("aria.reset_demo", reset_demo)

    tasks: set[asyncio.Task] = set()
    silence: asyncio.Task | None = None

    def run(job) -> asyncio.Task:
        task = asyncio.create_task(job)
        tasks.add(task)
        task.add_done_callback(tasks.discard)
        return task

    async def follow_up() -> None:
        # check in once, then end the call politely
        hindi = settings.language.value in ("hindi", "hinglish") or (
            aria._reply_language or ""
        ).startswith("Hin")
        await session.say("क्या आप अभी भी हैं?" if hindi else "Are you still there?")
        await asyncio.sleep(8)
        await session.say(
            "मैं अब call बंद कर रही हूँ। धन्यवाद।"
            if hindi
            else "I will end the call now. Thank you for contacting Aura Skincare."
        )
        await ctx.delete_room()

    def on_user_state(event) -> None:
        nonlocal silence
        if event.new_state == "speaking" and silence:
            silence.cancel()
            silence = None
        elif event.new_state == "away" and not silence and not session.userdata.handoff:
            silence = run(follow_up())

    async def show_handoff(summary: str) -> None:
        # aria promised a person without calling the tool, so do it in code
        call = session.userdata
        order = call.verified_order
        call.handoff = Handoff(
            reason="customer_request",
            summary=summary[:1000],
            customer=order.customer if order else None,
            order_id=order.id if order else None,
            customer_verified=order is not None,
        )
        session.input.set_audio_enabled(False)
        data = json.dumps(asdict(call.handoff), ensure_ascii=False)
        await ctx.room.local_participant.set_attributes({"handoff": data})

    def on_item(event) -> None:
        item = event.item
        promised = getattr(item, "role", None) == "assistant" and promised_handoff(
            item.text_content or ""
        )
        if promised and not session.userdata.handoff:
            said = [
                i.text_content or ""
                for i in session.history.items
                if i.type == "message" and i.role == "user"
            ]
            run(show_handoff("Customer said: " + " ".join(said[-3:])))
        latency = getattr(event.item, "metrics", {}).get("e2e_latency")
        if latency:
            run(ctx.room.local_participant.set_attributes({"latency": f"{latency:.1f}"}))

    session.on("user_state_changed", on_user_state)
    session.on("conversation_item_added", on_item)

    await session.say(greeting_for(settings))


if __name__ == "__main__":
    agents.cli.run_app(server)

