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


def detect_explicit_language_request(text: str) -> str | None:
    """Detect a direct request to change the assistant's reply language."""
    value = text.strip().lower()

    english_patterns = (
        (r"\b(?:speak|talk|reply|respond|continue|switch|change|use)"
         r"\b.{0,40}\benglish\b"),
        r"\benglish\s+(?:please|only)\b",
        r"\bin\s+english\b",
    )
    hindi_patterns = (
        (r"(?:हिंदी|हिन्दी).{0,35}(?:में|मे).{0,25}"
         r"(?:बात|बोल|जवाब|कह)"),
        r"(?:बात|बोलिए|बोलो|बोलें).{0,25}(?:हिंदी|हिन्दी)",
    )
    hinglish_patterns = (
        (r"\b(?:speak|talk|reply|respond|switch|continue)"
         r"\b.{0,40}\bhinglish\b"),
        r"\bhinglish\s+please\b",
        (r"\b(?:hindi|hinglish)\s+mein\b"
         r".{0,35}\b(?:baat|bolo|bol|jawab|reply)\b"),
    )

    if any(re.search(pattern, value) for pattern in english_patterns):
        return "English"

    if any(re.search(pattern, value) for pattern in hindi_patterns):
        return "Hindi in Devanagari, keeping common English words"

    if any(re.search(pattern, value) for pattern in hinglish_patterns):
        return "Hinglish (Roman-script Hindi mixed with English)"

    return None

