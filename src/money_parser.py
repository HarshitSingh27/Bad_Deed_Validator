from decimal import Decimal
from typing import Dict, List


_NUMBER_WORDS: Dict[str, int] = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "ninety": 90,
}

_SCALE_WORDS: Dict[str, int] = {
    "hundred": 100,
    "thousand": 1_000,
    "million": 1_000_000,
    "billion": 1_000_000_000,
}


def _tokenize(text: str) -> List[str]:
    cleaned = (
        text.lower()
        .replace(",", " ")
        .replace("-", " ")
        .replace("dollars", " ")
        .replace("dollar", " ")
    )
    tokens = [t for t in cleaned.split() if t not in {"and"}]
    return tokens


def parse_money_text_to_decimal(text: str) -> Decimal:
    """
    Parse an English money phrase into a Decimal.

    Example: "One Million Two Hundred Thousand Dollars" -> Decimal("1200000")

    This implementation is intentionally conservative and aimed at the
    patterns we expect to see in deeds (thousands, millions, hundreds).
    """

    tokens = _tokenize(text)
    if not tokens:
        raise ValueError("Empty money text.")

    total = 0
    current_chunk = 0

    for token in tokens:
        if token in _NUMBER_WORDS:
            current_chunk += _NUMBER_WORDS[token]
        elif token in _SCALE_WORDS:
            scale = _SCALE_WORDS[token]
            if current_chunk == 0:
                current_chunk = 1
            current_chunk *= scale
            if scale >= 1000:
                total += current_chunk
                current_chunk = 0
        else:
            # Unknown token – we fail fast to avoid silently mis-parsing
            raise ValueError(f"Unrecognized token in money text: {token!r}")

    total += current_chunk

    return Decimal(total)


def parse_numeric_amount_to_decimal(text: str) -> Decimal:
    """
    Parse a numeric amount string like "$1,250,000.00" into a Decimal.
    """

    cleaned = (
        text.strip()
        .replace("$", "")
        .replace(",", "")
        .replace(" ", "")
    )
    if not cleaned:
        raise ValueError("Empty numeric amount string.")
    return Decimal(cleaned)


