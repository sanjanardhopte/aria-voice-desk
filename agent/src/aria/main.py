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

    await session.say(greeting_for(settings))


if __name__ == "__main__":
    agents.cli.run_app(server)

