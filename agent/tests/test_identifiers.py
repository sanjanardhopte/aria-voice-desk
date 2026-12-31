import pytest

from aria.domain.identifiers import normalize_order_id, normalize_phone_digits


@pytest.mark.parametrize(
    ("spoken", "expected"),
    [
        ("ORD-105", "ORD-105"),
        ("order number 105", "ORD-105"),
        ("one zero five", "ORD-105"),
        ("One Zero Five", "ORD-105"),
        ("एक शून्य पाँच", "ORD-105"),
        ("ORD १०५", "ORD-105"),
    ],
)
def test_normalizes_spoken_order_ids(spoken, expected):
    assert normalize_order_id(spoken) == expected


@pytest.mark.parametrize(
    ("spoken", "expected"),
    [
        ("7345", "7345"),
        ("seven three four five", "7345"),
        ("phone number seven three four five", "7345"),
        ("last four digits seven three four five", "7345"),
        ("सात तीन चार पाँच", "7345"),
    ],
)
def test_normalizes_spoken_phone_digits(spoken, expected):
    assert normalize_phone_digits(spoken) == expected


@pytest.mark.parametrize(
    "spoken",
    [
        "",
        "one hundred five",
        "one zero",
        "one zero five six",
        "one apple five",
    ],
)
def test_rejects_ambiguous_or_wrong_length_order_ids(spoken):
    assert normalize_order_id(spoken) is None


@pytest.mark.parametrize(
    "spoken",
    [
        "",
        "one two three",
        "one two three four five",
        "seven hello four five",
    ],
)
def test_rejects_ambiguous_or_wrong_length_phone_digits(spoken):
    assert normalize_phone_digits(spoken) is None
