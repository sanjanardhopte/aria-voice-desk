from aria.services.cancellation import CancellationGate

ASKED = ["user", "assistant"]


def gate_after_request(roles):
    gate = CancellationGate()
    assert not gate.confirm("ORD-103", roles)
    return gate


def test_needs_a_reply_after_the_question():
    gate = gate_after_request(["user"])
    assert not gate.confirm("ORD-103", ["user"])
    assert not gate.confirm("ORD-103", ASKED)
    assert gate.confirm("ORD-103", [*ASKED, "user"])


def test_accepts_a_request_and_reply_split_by_speech():
    gate = gate_after_request(["user"])
    assert gate.confirm("ORD-103", ["user", "user", "assistant", "user", "user"])


def test_old_request_asks_again():
    gate = gate_after_request(["user"])
    assert not gate.confirm("ORD-103", [*ASKED, "user", "assistant", "user"])