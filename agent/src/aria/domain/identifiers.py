import re
import unicodedata

DIGIT_WORDS = {
    "zero": "0", "oh": "0",
    "one": "1", "two": "2", "three": "3",
    "four": "4", "five": "5", "six": "6",
    "seven": "7", "eight": "8", "nine": "9",
    "shunya": "0", "shoonya": "0",
    "ek": "1", "do": "2", "teen": "3",
    "char": "4", "chaar": "4",
    "paanch": "5", "panch": "5",
    "chhe": "6", "cheh": "6", "chhah": "6",
    "saat": "7", "aath": "8", "nau": "9",
    "शून्य": "0", "एक": "1", "दो": "2", "तीन": "3",
    "चार": "4", "पांच": "5", "पाँच": "5",
    "छह": "6", "छः": "6", "सात": "7",
    "आठ": "8", "नौ": "9",
}

PREFIXES = {
    "order", "ord", "id", "number",
    "phone", "mobile", "digits", "digit", "last",
    "ऑर्डर", "आर्डर", "आईडी", "नंबर", "फोन", "मोबाइल",
}


def _digits(raw: str) -> str | None:
    """Convert a sequence of digits or spoken single-digit words.

    Ambiguous phrases and unrecognized words are rejected rather than guessed.
    """
    if not isinstance(raw, str):
        return None

    text = raw.lower().strip()
    text = re.sub(r"last\s+four\s+digits?", " ", text)
    text = re.sub(r"phone\s+number", " ", text)
    text = re.sub(r"mobile\s+number", " ", text)
    text = re.sub(r"order\s+number", " ", text)

    tokens = re.findall(r"[a-z]+|\d+|[\u0900-\u097f]+", text)
    result: list[str] = []

    for token in tokens:
        if token in PREFIXES:
            continue

        if token in DIGIT_WORDS:
            result.append(DIGIT_WORDS[token])
            continue

        if token.isdecimal():
            try:
                result.extend(str(unicodedata.digit(char)) for char in token)
            except (TypeError, ValueError):
                return None
            continue

        return None

    return "".join(result) if result else None


def normalize_order_id(raw: str) -> str | None:
    digits = _digits(raw)
    return f"ORD-{digits}" if digits and len(digits) == 3 else None


def normalize_phone_digits(raw: str) -> str | None:
    digits = _digits(raw)
    return digits if digits and len(digits) == 4 else None
