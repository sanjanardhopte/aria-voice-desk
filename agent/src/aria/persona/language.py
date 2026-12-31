import re

NEUTRAL = {
    "order",
    "id",
    "ord",
    "phone",
    "number",
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "hundred",
    "double",
    "triple",
    "शून्य",
    "एक",
    "दो",
    "तीन",
    "चार",
    "पांच",
    "पाँच",
    "छह",
    "सात",
    "आठ",
    "नौ",
    "दस",
    "सौ",
    "डबल",
    "ऑर्डर",
    "आईडी",
    "नंबर",
    "फोन",
}


def detect_language(text: str) -> str | None:
    words = [
        word
        for word in re.split(r"[\s.,!?।-]+", text.lower())
        if len(word) > 1 and word not in NEUTRAL and not word.isdigit()
    ]
    if any("\u0900" <= char <= "\u097f" for word in words for char in word):
        return "Hindi in Devanagari, keeping common English words"
    return "English" if words else None
