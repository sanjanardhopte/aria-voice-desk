from aria.persona.language import detect_language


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
