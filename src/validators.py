from datetime import date
from typing import List

from .models import EnrichedDeed, ValidationIssue, ValidationResult


def _validate_required_fields(deed: EnrichedDeed, issues: List[ValidationIssue]) -> None:
    required_fields = [
        "doc_id",
        "grantor",
        "grantee",
        "apn",
        "county_raw",
        "state",
    ]

    for field_name in required_fields:
        value = getattr(deed, field_name, None)
        if value is None or (isinstance(value, str) and not value.strip()):
            issues.append(
                ValidationIssue(
                    code="REQUIRED_FIELD_MISSING",
                    field=field_name,
                    message=f"Required field '{field_name}' is missing or empty.",
                )
            )


def _validate_dates(deed: EnrichedDeed, issues: List[ValidationIssue]) -> None:
    signed_str = deed.date_signed_str
    recorded_str = deed.date_recorded_str

    signed_date: date | None = None
    recorded_date: date | None = None

    # Parse dates deterministically; do not trust any LLM-provided parsing.
    try:
        signed_date = date.fromisoformat(signed_str)
        deed.signed_date = signed_date
    except Exception:
        issues.append(
            ValidationIssue(
                code="DATE_PARSE_ERROR",
                field="date_signed_str",
                message=f"Could not parse signed date from value {signed_str!r}.",
            )
        )

    try:
        recorded_date = date.fromisoformat(recorded_str)
        deed.recorded_date = recorded_date
    except Exception:
        issues.append(
            ValidationIssue(
                code="DATE_PARSE_ERROR",
                field="date_recorded_str",
                message=f"Could not parse recorded date from value {recorded_str!r}.",
            )
        )

    if signed_date and recorded_date:
        if recorded_date < signed_date:
            issues.append(
                ValidationIssue(
                    code="DATE_ORDER_INVALID",
                    field="date_recorded_str",
                    message=(
                        "Date Recorded is before Date Signed, which is impossible. "
                        f"signed={signed_date.isoformat()}, "
                        f"recorded={recorded_date.isoformat()}."
                    ),
                )
            )


def _validate_amounts(deed: EnrichedDeed, issues: List[ValidationIssue]) -> None:
    numeric = deed.amount_numeric
    words_value = deed.amount_words_value

    if numeric is None:
        issues.append(
            ValidationIssue(
                code="AMOUNT_PARSE_ERROR",
                field="amount_numeric_str",
                message=f"Could not parse numeric amount from {deed.amount_numeric_str!r}.",
            )
        )
        return

    if words_value is None:
        issues.append(
            ValidationIssue(
                code="AMOUNT_PARSE_ERROR",
                field="amount_words",
                message=f"Could not parse written amount from {deed.amount_words!r}.",
            )
        )
        return

    if numeric != words_value:
        issues.append(
            ValidationIssue(
                code="AMOUNT_MISMATCH",
                field="amount_numeric_str",
                message=(
                    "Numeric amount does not match written-out amount. "
                    f"numeric={numeric}, written={words_value}."
                ),
            )
        )


def run_validations(deed: EnrichedDeed) -> ValidationResult:
    """
    Run all configured validations on an EnrichedDeed.

    Returns a ValidationResult containing any issues found. The deed is
    considered valid only if there are no error-level issues.
    """

    issues: List[ValidationIssue] = []

    _validate_required_fields(deed, issues)
    _validate_dates(deed, issues)
    _validate_amounts(deed, issues)

    is_valid = not any(issue.level == "error" for issue in issues)

    return ValidationResult(is_valid=is_valid, issues=issues, deed=deed if is_valid else None)


