from aria.backstop import promised_handoff


def test_a_promise_counts_but_an_offer_does_not():
    assert promised_handoff("I am connecting you to human support.")
    assert promised_handoff("मैं आपकी मदद के लिए ह्यूमन सपोर्ट से बात करवा देती हूँ।")
    assert not promised_handoff("Would you like me to connect you with human support?")
    assert not promised_handoff("Your order is out for delivery.")
