from decimal import Decimal
from datetime import date

from src.models import EnrichedDeed
from src.validators import run_validations


def _make_base_enriched_deed() -> EnrichedDeed:
    return EnrichedDeed(
        doc_id="DEED-TRUST-0042",
        county_raw="S. Clara",
        state="CA",
        date_signed_str="2024-01-15",
        date_recorded_str="2024-01-10",
        grantor="T.E.S.L.A. Holdings LLC",
        grantee="John & Sarah Connor",
        amount_numeric_str="$1,250,000.00",
        amount_words="One Million Two Hundred Thousand Dollars",
        apn="992-001-XA",
        status="PRELIMINARY",
        county_name="Santa Clara",
        tax_rate=Decimal("0.012"),
        signed_date=None,
        recorded_date=None,
        amount_numeric=Decimal("1250000.00"),
        amount_words_value=Decimal("1200000"),
    )


def test_date_order_invalid_is_flagged():
    deed = _make_base_enriched_deed()
    result = run_validations(deed)
    codes = {issue.code for issue in result.issues}
    assert "DATE_ORDER_INVALID" in codes
    assert "DATE_PARSE_ERROR" not in codes


def test_amount_mismatch_is_flagged():
    deed = _make_base_enriched_deed()
    result = run_validations(deed)
    codes = {issue.code for issue in result.issues}
    assert "AMOUNT_MISMATCH" in codes


def test_valid_deed_passes():
    deed = _make_base_enriched_deed()
    # Fix recorded date and amount mismatch
    deed.date_recorded_str = "2024-01-20"
    deed.amount_words_value = Decimal("1250000.00")
    deed.date_signed_str = "2024-01-15"

    result = run_validations(deed)
    assert result.is_valid is True
    assert result.issues == []
    assert isinstance(result.deed, EnrichedDeed)
    assert result.deed.signed_date == date(2024, 1, 15)
    assert result.deed.recorded_date == date(2024, 1, 20)


