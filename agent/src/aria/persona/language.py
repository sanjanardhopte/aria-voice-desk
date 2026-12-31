import re

NEUTRAL = {
    "order", "id", "ord", "phone", "number",
    "zero", "one", "two", "three", "four",
    "five", "six", "seven", "eight", "nine",
    "ten", "hundred", "double", "triple",
    "शून्य", "एक", "दो", "तीन", "चार",
    "पांच", "पाँच", "छह", "सात", "आठ",
    "नौ", "दस", "सौ", "डबल", "ऑर्डर",
    "आईडी", "नंबर", "फोन",
}

ROMAN_HINDI = {
    "haan", "han", "nahi", "nahin", "na",
    "hai", "hain", "ho", "kya", "kaise",
    "kab", "kyun", "mujhe", "mera", "meri",
    "mere", "aap", "apka", "aapka",
    "chahiye", "kar", "karo", "karna",
    "mat", "abhi", "theek", "thik",
    "achha", "accha", "batao", "bolo",
    "ruk", "jao",
}


def detect_language(text: str) -> str | None:
    words = [
        word
        for word in re.split(r"[\s.,!?।-]+", text.lower())
        if len(word) > 1
        and word not in NEUTRAL
        and not word.isdigit()
    ]

    if any(
        "\u0900" <= char <= "\u097f"
        for word in words
        for char in word
    ):
        return "Hindi in Devanagari, keeping common English words"

    roman_hindi_count = sum(
        word in ROMAN_HINDI for word in words
    )

    if roman_hindi_count >= 2 or (
        len(words) == 1
        and words[0] in {"haan", "nahi", "nahin"}
    ):
        return "Hinglish (Roman-script Hindi mixed with English)"

    return "English" if words else None

