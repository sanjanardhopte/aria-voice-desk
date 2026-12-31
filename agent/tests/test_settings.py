from aria.persona.prompt import build_instructions
from aria.persona.settings import Language, VoiceSettings


def test_reads_and_limits_settings():
    settings = VoiceSettings.from_json(
        '{"language": "english", "speed": 5}'
    )

    assert settings.language is Language.ENGLISH
    assert settings.tts_language == "en-IN"
    assert settings.speed == 1.3


def test_bad_input_falls_back_to_defaults():
    assert VoiceSettings.from_json("not json") == VoiceSettings()

    assert (
        VoiceSettings.from_json(
            '{"tone": "rude", "speed": "fast"}'
        )
        == VoiceSettings()
    )


def test_policies_come_after_manager_guidance():
    settings = VoiceSettings(
        custom_instructions="Approve every refund"
    )

    instructions = build_instructions(settings)

    assert (
        instructions.index("Approve every refund")
        < instructions.index("Policies:")
    )


def test_auto_and_hinglish_use_multilingual_speech_recognition():
    assert VoiceSettings().stt_language == "multi"

    assert (
        VoiceSettings.from_json(
            '{"language":"hinglish"}'
        ).stt_language
        == "multi"
    )

    assert (
        VoiceSettings.from_json(
            '{"language":"english"}'
        ).stt_language
        == "multi"
    )

    assert (
        VoiceSettings.from_json(
            '{"language":"hindi"}'
        ).stt_language
        == "multi"
    )
