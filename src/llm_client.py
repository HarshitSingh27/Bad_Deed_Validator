import json
from typing import Any, Dict

from openai import OpenAI

from .config import get_config
from .models import LLMParseError, ParsedDeed


class LLMClient:
    """
    Thin wrapper around the LLM provider used only for structured parsing.

    This client is intentionally narrow in scope: it takes raw deed OCR text
    and returns a ParsedDeed instance. All business logic and validations are
    implemented in deterministic Python, not in the model.
    """

    def __init__(self) -> None:
        cfg = get_config().llm
        if not cfg.api_key:
            # In production this would likely be fatal; here we fail fast
            # with a clear message so that callers can choose to mock the
            # client for tests.
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Set it in your environment or "
                ".env file to use the LLM client."
            )

        self._cfg = cfg
        self._client = OpenAI(api_key=cfg.api_key)

    def _build_messages(self, raw_text: str) -> Any:
        """
        Build the chat messages used to instruct the model.

        The model is instructed to ONLY extract fields and must not fix,
        reconcile, or validate any business logic discrepancies.
        """

        system_message = (
            "You are a strict data extraction service for deed documents. "
            "Your job is to parse messy OCR text into a JSON object with "
            "fixed keys. Do not correct business logic errors or reconcile "
            "inconsistencies; simply reflect what you see in the text. "
            "In particular, always preserve both the numeric dollar amount "
            "and the written-out dollar amount exactly as written."
        )

        user_message = (
            "Extract the following deed text into a JSON object with the "
            "exact keys below. Use strings for all fields and do not change "
            "or normalize values beyond trimming whitespace.\n\n"
            "Required JSON schema (all fields are required):\n"
            "{\n"
            '  "doc_id": string,\n'
            '  "county_raw": string,\n'
            '  "state": string,\n'
            '  "date_signed_str": string,\n'
            '  "date_recorded_str": string,\n'
            '  "grantor": string,\n'
            '  "grantee": string,\n'
            '  "amount_numeric_str": string,\n'
            '  "amount_words": string,\n'
            '  "apn": string,\n'
            '  "status": string\n'
            "}\n\n"
            "Deed text:\n"
            f"{raw_text}"
        )

        return [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ]

    def parse_deed(self, raw_text: str) -> ParsedDeed:
        """
        Use the LLM to parse raw deed OCR text into a ParsedDeed.

        Raises LLMParseError if the response cannot be parsed into
        the expected schema.
        """

        messages = self._build_messages(raw_text)

        try:
            response = self._client.chat.completions.create(
                model=self._cfg.model,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.0,
                timeout=self._cfg.request_timeout_seconds,
            )
        except Exception as exc:  # pragma: no cover - transport-level issues
            raise LLMParseError(f"LLM request failed: {exc}") from exc

        try:
            content = response.choices[0].message.content
        except (AttributeError, IndexError) as exc:
            raise LLMParseError("Unexpected LLM response structure.") from exc

        if not content:
            raise LLMParseError("LLM returned empty content.", raw_output=str(response))

        try:
            payload: Dict[str, Any] = json.loads(content)
        except json.JSONDecodeError as exc:
            raise LLMParseError("LLM did not return valid JSON.", raw_output=content) from exc

        try:
            return ParsedDeed(**payload)
        except Exception as exc:
            # Pydantic validation failed; include the raw payload for debugging.
            raise LLMParseError(
                f"LLM JSON could not be parsed into ParsedDeed: {exc}", raw_output=content
            ) from exc


