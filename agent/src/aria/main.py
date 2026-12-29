from dotenv import find_dotenv, load_dotenv
from livekit import agents
from livekit.agents import AgentServer, AgentSession, TurnHandlingOptions, inference
from livekit.plugins import deepgram, google, sarvam

from aria.agent import Aria
from aria.call import CallSession
from aria.persona.prompt import GREETING

load_dotenv(find_dotenv(usecwd=True))

server = AgentServer()


@server.rtc_session(agent_name="aria")
async def handle_call(ctx: agents.JobContext) -> None:
    session = AgentSession[CallSession](
        userdata=CallSession.create(),
        stt=deepgram.STT(model="nova-3", language="multi"),
        llm=google.LLM(model="gemini-3.5-flash-lite"),
        tts=sarvam.TTS(target_language_code="hi-IN", model="bulbul:v3", speaker="priya"),
        turn_handling=TurnHandlingOptions(turn_detection=inference.TurnDetector()),
    )
    await session.start(room=ctx.room, agent=Aria())
    await session.say(GREETING)


if __name__ == "__main__":
    agents.cli.run_app(server)