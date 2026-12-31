import asyncio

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
from aria.call import CallSession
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
        await session.say("Are you still there?")
        await asyncio.sleep(8)
        await session.say("I will end the call now. Thank you for contacting Aura Skincare.")
        await ctx.delete_room()

    def on_user_state(event) -> None:
        nonlocal silence
        if event.new_state == "speaking" and silence:
            silence.cancel()
            silence = None
        elif event.new_state == "away" and not silence and not session.userdata.handoff:
            silence = run(follow_up())

    def on_item(event) -> None:
        latency = getattr(event.item, "metrics", {}).get("e2e_latency")
        if latency:
            run(ctx.room.local_participant.set_attributes({"latency": f"{latency:.1f}"}))

    session.on("user_state_changed", on_user_state)
    session.on("conversation_item_added", on_item)

    await session.say(greeting_for(settings))


if __name__ == "__main__":
    agents.cli.run_app(server)

