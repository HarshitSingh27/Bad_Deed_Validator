from typing import Optional

from .llm_client import LLMClient
from .money_parser import parse_money_text_to_decimal, parse_numeric_amount_to_decimal
from .models import EnrichedDeed, ParsedDeed, ValidationResult
from .normalization import resolve_county
from .validators import run_validations


RAW_DEED_TEXT = """*** RECORDING REQ ***
Doc: DEED-TRUST-0042
County: S. Clara  |  State: CA
Date Signed: 2024-01-15
Date Recorded: 2024-01-10
Grantor:  T.E.S.L.A. Holdings LLC
Grantee:  John  &  Sarah  Connor
Amount: $1,250,000.00 (One Million Two Hundred Thousand Dollars)
APN: 992-001-XA
Status: PRELIMINARY
*** END ***"""


def _build_enriched_deed(parsed: ParsedDeed) -> EnrichedDeed:
    """
    Convert a ParsedDeed into an EnrichedDeed by:
    - Resolving the county name and tax rate using local reference data.
    - Parsing numeric and written amounts into Decimals.
    """

    county_name, tax_rate = resolve_county(parsed.county_raw)

    amount_numeric = None
    amount_words_value = None

    try:
        amount_numeric = parse_numeric_amount_to_decimal(parsed.amount_numeric_str)
    except Exception:
        amount_numeric = None

    try:
        amount_words_value = parse_money_text_to_decimal(parsed.amount_words)
    except Exception:
        amount_words_value = None

    return EnrichedDeed(
        doc_id=parsed.doc_id,
        county_raw=parsed.county_raw,
        state=parsed.state,
        date_signed_str=parsed.date_signed_str,
        date_recorded_str=parsed.date_recorded_str,
        grantor=parsed.grantor,
        grantee=parsed.grantee,
        amount_numeric_str=parsed.amount_numeric_str,
        amount_words=parsed.amount_words,
        apn=parsed.apn,
        status=parsed.status,
        county_name=county_name,
        tax_rate=tax_rate,
        amount_numeric=amount_numeric,
        amount_words_value=amount_words_value,
    )


def run_deed_validation(
    raw_text: Optional[str] = None,
    client: Optional[LLMClient] = None,
) -> ValidationResult:
    """
    Orchestrate the full deed validation workflow for the given raw text.

    1. Use the LLM client to parse the raw OCR text into a ParsedDeed.
    2. Enrich the parsed deed with county, tax rate, and parsed amounts.
    3. Run deterministic validators to catch date and money inconsistencies.
    """

    if raw_text is None:
        raw_text = RAW_DEED_TEXT

    if client is None:
        client = LLMClient()

    parsed = client.parse_deed(raw_text)
    enriched = _build_enriched_deed(parsed)
    result = run_validations(enriched)
    return result


