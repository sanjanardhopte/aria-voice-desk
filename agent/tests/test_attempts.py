from aria.services.attempts import MAX_FAILED_ATTEMPTS, AttemptLimiter


def test_repeated_identical_failures_count_towards_lockout():
    attempts = AttemptLimiter()

    for _ in range(MAX_FAILED_ATTEMPTS - 1):
        attempts.record("ORD-105", "0000")
        assert not attempts.is_locked

    attempts.record("ORD-105", "0000")
    assert attempts.is_locked


def test_different_failures_also_count_towards_lockout():
    attempts = AttemptLimiter()

    attempts.record("ORD-101", "0000")
    attempts.record("ORD-102", "0000")
    attempts.record("ORD-103", "0000")

    assert attempts.is_locked
