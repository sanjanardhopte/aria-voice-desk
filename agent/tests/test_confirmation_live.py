# opt-in check against the real model, because it uses api quota
import os

import pytest
from dotenv import find_dotenv, load_dotenv
from livekit.plugins import google

from aria.services.confirmation import classify_reply

load_dotenv(find_dotenv(usecwd=True))
pytestmark = pytest.mark.skipif(not os.getenv("RUN_LIVE_TESTS"), reason="uses api quota")

CASES = [
    ("Yes, cancel it.", "CONFIRM"),
    ("Actually, cancel it.", "CONFIRM"),
    ("Haan, kar do", "CONFIRM"),
    ("हाँ, कर दो", "CONFIRM"),
    ("Nahi, rehne do", "DENY"),
    ("Abhi mat karna", "DENY"),
    ("अभी मत करना", "DENY"),
    ("I don't want to cancel", "DENY"),
    ("Wait, let me think", "UNCLEAR"),
    ("Yes, but wait", "UNCLEAR"),
    ("Haan, agar refund aaj mile toh", "UNCLEAR"),
    ("सेवन", "UNCLEAR"),
    ("No, cancel my other order instead", "CHANGE_REQUEST"),
]


@pytest.mark.parametrize(("reply", "expected"), CASES)
async def test_real_model(reply, expected):
    model = google.LLM(model="gemini-3.5-flash-lite")
    question = "Do you want me to cancel order 103?"
    assert await classify_reply(model, question, reply, [], timeout=15) == expected
