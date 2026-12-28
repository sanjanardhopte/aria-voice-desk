def _digits(raw: str) -> str:
    return "".join(str(int(char)) for char in raw if char.isdecimal())


def normalize_order_id(raw: str) -> str | None:
    digits = _digits(raw)
    return f"ORD-{digits}" if len(digits) == 3 else None


def normalize_phone_digits(raw: str) -> str | None:
    digits = _digits(raw)
    return digits if len(digits) == 4 else None
