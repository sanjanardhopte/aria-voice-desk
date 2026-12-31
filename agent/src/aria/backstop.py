import re

HUMAN = re.compile(r"human|ह्यूमन|इंसान", re.IGNORECASE)
COMMITS = re.compile(
    r"connecting you|connect you|prepared your|करवा देती|करवा रही|कर रही हूँ|तैयार कर",
    re.IGNORECASE,
)


def promised_handoff(text: str) -> bool:
    """true when aria says she is handing over, rather than offering to."""
    return "?" not in text and bool(HUMAN.search(text) and COMMITS.search(text))
