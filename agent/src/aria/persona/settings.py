import json
import math
from dataclasses import dataclass
from enum import StrEnum

MIN_SPEED, MAX_SPEED = 0.7, 1.3
MAX_CUSTOM_LENGTH = 500


class Tone(StrEnum):
    FRIENDLY = "friendly"
    FORMAL = "formal"
    EMPATHETIC = "empathetic"


class Language(StrEnum):
    AUTO = "auto"
    ENGLISH = "english"
    HINDI = "hindi"
    HINGLISH = "hinglish"


class ReplyLength(StrEnum):
    SHORT = "short"
    DETAILED = "detailed"


class Voice(StrEnum):
    PRIYA = "priya"
    RITU = "ritu"


@dataclass(frozen=True, slots=True)
class VoiceSettings:
    speed: float = 1.0
    tone: Tone = Tone.FRIENDLY
    voice: Voice = Voice.PRIYA
    language: Language = Language.AUTO
    reply_length: ReplyLength = ReplyLength.SHORT
    custom_instructions: str = ""

    @property
    def stt_language(self) -> str:
        return {
            Language.AUTO: "multi",
            Language.ENGLISH: "multi",
            Language.HINDI: "multi",
            Language.HINGLISH: "multi",
        }[self.language]

    @property
    def tts_language(self) -> str:
        hindi = self.language in (Language.HINDI, Language.HINGLISH)
        return "hi-IN" if hindi else "en-IN"

    @classmethod
    def from_json(cls, raw: str) -> "VoiceSettings":
        try:
            data = json.loads(raw or "{}")
        except json.JSONDecodeError:
            return cls()

        if not isinstance(data, dict):
            return cls()

        return cls(
            speed=_speed(data.get("speed")),
            tone=_choice(Tone, data.get("tone"), Tone.FRIENDLY),
            voice=_choice(Voice, data.get("voice"), Voice.PRIYA),
            language=_choice(Language, data.get("language"), Language.AUTO),
            reply_length=_choice(
                ReplyLength,
                data.get("reply_length"),
                ReplyLength.SHORT,
            ),
            custom_instructions=str(
                data.get("custom_instructions") or ""
            )[:MAX_CUSTOM_LENGTH],
        )


def _speed(value: object) -> float:
    if not isinstance(value, int | float) or not math.isfinite(value):
        return 1.0

    return min(max(float(value), MIN_SPEED), MAX_SPEED)


def _choice[T: StrEnum](
    options: type[T],
    value: object,
    default: T,
) -> T:
    return next(
        (option for option in options if option == value),
        default,
    )

