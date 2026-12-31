from aria.persona.language import detect_explicit_language_request, detect_language


def test_numbers_do_not_change_the_language():
    assert detect_language("two four six eight.") is None
    assert detect_language("दो चार छह आठ.") is None


def test_detects_the_spoken_language():
    assert (
        detect_language("But I never talked about it")
        == "English"
    )

    assert (
        detect_language("But मैंने return की बात नहीं की")
        .startswith("Hindi")
    )


def test_detects_common_roman_hinglish_without_treating_numbers_as_language():
    assert (
        detect_language("haan mujhe order cancel karna hai")
        .startswith("Hinglish")
    )

    assert (
        detect_language("nahi ruk jao")
        .startswith("Hinglish")
    )


def test_detects_explicit_english_switch_request():
    assert (
        detect_explicit_language_request("Can you please speak in English?")
        == "English"
    )
    assert detect_explicit_language_request("English please") == "English"
    assert detect_explicit_language_request("Talk in English.") == "English"
    assert detect_explicit_language_request("Speak English.") == "English"


def test_detects_explicit_hindi_and_hinglish_switch_requests():
    assert detect_explicit_language_request("हिंदी में बात कीजिए").startswith(
        "Hindi"
    )
    assert detect_explicit_language_request(
        "Please Hinglish mein baat karo"
    ).startswith("Hinglish")


def test_does_not_treat_ordinary_language_mentions_as_switch_requests():
    assert detect_explicit_language_request("I understand English") is None
    assert detect_explicit_language_request("My order is delayed") is None
