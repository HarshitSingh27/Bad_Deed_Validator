from datetime import date
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel


class ParsedDeed(BaseModel):
    """Direct output schema expected from the LLM parsing step."""

    doc_id: str
    county_raw: str
    state: str
    date_signed_str: str
    date_recorded_str: str
    grantor: str
    grantee: str
    amount_numeric_str: str
    amount_words: str
    apn: str
    status: str


class EnrichedDeed(BaseModel):
    """
    Parsed deed plus deterministic, code-computed enrichments.

    Critical derived fields (dates, numeric amounts, county, tax rate)
    are computed by our code and never trusted directly from the LLM.
    """

    # Original parsed fields (for traceability)
    doc_id: str
    county_raw: str
    state: str
    date_signed_str: str
    date_recorded_str: str
    grantor: str
    grantee: str
    amount_numeric_str: str
    amount_words: str
    apn: str
    status: str

    # Enriched / normalized fields
    county_name: Optional[str] = None
    tax_rate: Optional[Decimal] = None

    # Deterministically parsed amounts and dates
    signed_date: Optional[date] = None
    recorded_date: Optional[date] = None
    amount_numeric: Optional[Decimal] = None
    amount_words_value: Optional[Decimal] = None


class ValidationIssue(BaseModel):
    """
    A single validation issue detected during sanity checks.

    `code` is machine-readable; `message` is human-readable context.
    """

    code: str
    field: Optional[str] = None
    message: str
    level: str = "error"  # could be "error" or "warning"


class ValidationResult(BaseModel):
    """
    Outcome of running validations against an EnrichedDeed.

    The deed is only considered valid if there are no error-level issues.
    """

    is_valid: bool
    issues: List[ValidationIssue]
    deed: Optional[EnrichedDeed] = None


class BadDeedError(Exception):
    """Base exception for the Bad Deed Validator domain."""


class LLMParseError(BadDeedError):
    """Raised when the LLM output cannot be parsed into the expected schema."""

    def __init__(self, message: str, raw_output: Optional[str] = None):
        super().__init__(message)
        self.raw_output = raw_output


class UnknownCountyError(BadDeedError):
    """Raised when a county name cannot be resolved against reference data."""

    def __init__(self, county_raw: str):
        super().__init__(f"Unknown county from OCR/LLM output: {county_raw!r}")
        self.county_raw = county_raw


class ValidationErrorAggregate(BadDeedError):
    """
    Raised when validations produce one or more issues that should be surfaced
    as an exception instead of (or in addition to) a structured result.
    """

    def __init__(self, issues: List[ValidationIssue]):
        super().__init__("Validation produced one or more issues.")
        self.issues = issues


