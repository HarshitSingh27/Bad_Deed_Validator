from functools import lru_cache
from pathlib import Path
from typing import Dict, Tuple

from rapidfuzz import fuzz

from .models import UnknownCountyError


PROJECT_ROOT = Path(__file__).resolve().parent.parent
COUNTIES_PATH = PROJECT_ROOT / "counties.json"


def _normalize_token(token: str) -> str:
    return token.lower().replace(".", "").strip()


def _normalize_county_string(raw: str) -> str:
    """
    Normalize a county string for fuzzy matching.

    - Lowercase
    - Remove periods
    - Collapse extra whitespace
    - Expand common single-letter abbreviations heuristically
    """

    cleaned = " ".join(_normalize_token(part) for part in raw.split())

    # Heuristic expansion for leading single-letter tokens like "S Clara"
    parts = cleaned.split()
    if parts and len(parts[0]) == 1:
        first = parts[0]
        if first == "s":
            # Could be "Santa" or "San" – we leave it ambiguous for fuzzy match
            # but prefer "santa" as it matches the example.
            parts[0] = "santa"

    return " ".join(parts)


@lru_cache(maxsize=1)
def load_counties() -> Dict[str, float]:
    """
    Load county tax rates from the local JSON file.

    Returns a mapping of canonical county name -> tax rate.
    """

    import json

    if not COUNTIES_PATH.exists():
        raise FileNotFoundError(f"counties.json not found at {COUNTIES_PATH}")

    with COUNTIES_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)

    result: Dict[str, float] = {}
    for entry in data:
        name = entry["name"]
        tax_rate = float(entry["tax_rate"])
        result[name] = tax_rate

    return result


def resolve_county(county_raw: str, *, min_score: int = 80) -> Tuple[str, float]:
    """
    Resolve a raw county string (e.g. 'S. Clara') to a canonical county
    name and tax rate from counties.json using fuzzy matching.

    Raises UnknownCountyError if no match meets the minimum score.
    """

    counties = load_counties()
    norm_target = _normalize_county_string(county_raw)

    best_name = None
    best_score = -1

    for canonical_name in counties.keys():
        norm_candidate = _normalize_county_string(canonical_name)
        score = fuzz.ratio(norm_target, norm_candidate)
        if score > best_score:
            best_score = score
            best_name = canonical_name

    if best_name is None or best_score < min_score:
        raise UnknownCountyError(county_raw)

    return best_name, counties[best_name]


