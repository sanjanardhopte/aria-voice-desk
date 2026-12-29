import pytest

from aria.domain.identifiers import normalize_order_id, normalize_phone_digits


@pytest.mark.parametrize("raw", ["ORD-103", "ord 103", "103", "ORD-१०३"])
def test_accepts_spoken_order_id_variants(raw):
    assert normalize_order_id(raw) == "ORD-103"


@pytest.mark.parametrize("raw", ["", "ORD-", "10", "ORD-1030"])
def test_rejects_incomplete_order_ids(raw):
    assert normalize_order_id(raw) is None


def test_phone_needs_exactly_four_digits():
    assert normalize_phone_digits("11 77") == "1177"
    assert normalize_phone_digits("177") is None
