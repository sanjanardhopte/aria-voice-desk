from aria.services.attempts import AttemptLimiter


def test_locks_after_three_different_wrong_attempts():
    limiter = AttemptLimiter()
    for digits in ["0000", "0000", "4000"]:
        limiter.record("ORD-103", digits)
    assert not limiter.is_locked
    limiter.record("ORD-103", "9999")
    assert limiter.is_locked