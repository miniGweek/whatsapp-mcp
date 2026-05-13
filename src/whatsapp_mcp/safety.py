from __future__ import annotations


DEFAULT_LIMIT = 20
MAX_LIMIT = 100


def clamp_limit(limit: int, *, default: int = DEFAULT_LIMIT, maximum: int = MAX_LIMIT) -> int:
    if limit < 1:
        return default
    return min(limit, maximum)


def redact_whatsapp_address(address: str) -> str:
    if not address.startswith("whatsapp:"):
        return "***"
    digits = "".join(character for character in address if character.isdigit())
    suffix = digits[-4:] if len(digits) >= 4 else "****"
    return f"whatsapp:***{suffix}"
