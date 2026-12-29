from aria.services.cancellation import CancellationGate


def test_cancels_only_after_the_customer_replies():
    gate = CancellationGate()
    assert not gate.confirm("ORD-103", 2)
    assert not gate.confirm("ORD-103", 2)
    assert gate.confirm("ORD-103", 3)


def test_old_request_asks_again():
    gate = CancellationGate()
    assert not gate.confirm("ORD-103", 2)
    assert not gate.confirm("ORD-103", 5)
    assert gate.confirm("ORD-103", 6)