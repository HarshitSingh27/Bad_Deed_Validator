## Bad Deed Validator

This project implements a small, production-style Python workflow that uses an LLM only for **structure extraction** from messy deed OCR text and then performs **paranoid, deterministic validation** in code before accepting the data.

The included example uses the following messy deed:

```text
*** RECORDING REQ ***
Doc: DEED-TRUST-0042
County: S. Clara  |  State: CA
Date Signed: 2024-01-15
Date Recorded: 2024-01-10
Grantor:  T.E.S.L.A. Holdings LLC
Grantee:  John  &  Sarah  Connor
Amount: $1,250,000.00 (One Million Two Hundred Thousand Dollars)
APN: 992-001-XA
Status: PRELIMINARY
*** END ***
```

The system will:

- Extract a structured `ParsedDeed` object via LLM (no business logic inside the model).
- Normalize `\"S. Clara\"` to `\"Santa Clara\"` and look up the tax rate from `counties.json`.
- Recompute dates and money in pure Python and run strict sanity checks:
  - **Date logic**: Recorded date cannot be before signed date.
  - **Money logic**: Numeric amount must match written-out amount.

If either of these checks fails, the document is **flagged** with explicit error codes instead of silently proceeding.

### Project layout

- `src/models.py`: Pydantic models for `ParsedDeed`, `EnrichedDeed`, `ValidationIssue`, `ValidationResult`, and domain exceptions.
- `src/llm_client.py`: Narrow LLM client that turns raw OCR text into a `ParsedDeed` JSON object.
- `src/normalization.py`: County normalization + fuzzy matching against `counties.json`.
- `src/money_parser.py`: Deterministic English-money and numeric amount parsers.
- `src/validators.py`: Date order, amount consistency, and required-field validators.
- `src/workflow.py`: Orchestration: raw text → LLM → enrich → validate.
- `src/cli.py`: CLI entrypoint for local runs.
- `src/api.py`: FastAPI app exposing `POST /validate-deed`.
- `counties.json`: Local reference data for county tax rates.
- `tests/`: Unit and integration tests.

### Setup

1. Create and activate a virtualenv (Python 3.10+ recommended):

```bash
cd "/Users/harshitsingh/Library/Mobile Documents/com~apple~CloudDocs/Personal"
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure your LLM credentials (for real LLM calls). For OpenAI:

```bash
export OPENAI_API_KEY=sk-...
export OPENAI_MODEL=gpt-4.1-mini
```

You can also create a `.env` file with these keys; `src/config.py` loads it via `python-dotenv`.

### Running the CLI

Run the validator against the built-in sample deed:

```bash
python -m src.cli
```

Or against your own OCR text file:

```bash
python -m src.cli --file path/to/ocr_deed.txt
```

The result is printed as JSON and includes:

- `is_valid`: Overall validity flag.
- `issues`: A list of `ValidationIssue` objects (e.g. `DATE_ORDER_INVALID`, `AMOUNT_MISMATCH`).
- `deed`: The enriched deed when no error-level issues are present.

### Running the API

Start the FastAPI server (development mode):

```bash
uvicorn src.api:app --reload
```

Then POST your raw OCR deed text:

```bash
curl -X POST http://localhost:8000/validate-deed \
  -H "Content-Type: application/json" \
  -d '{"raw_text": ".... your deed text ...."}'
```

You will receive the same structured `ValidationResult` JSON as the CLI.

### Testing

Tests are designed to run **without hitting a real LLM** by stubbing the client:

```bash
pytest
```

Key tests:

- `tests/test_money_parser.py`: Ensures numeric and written money parsing behaves as expected.
- `tests/test_normalization.py`: Confirms `\"S. Clara\"` resolves to `\"Santa Clara\"` with tax rate `0.012`.
- `tests/test_validators.py`: Checks date ordering, amount mismatch, and a fully valid deed scenario.
- `tests/test_workflow_example_deed.py`: Integration test that stubs the LLM and verifies both the date and money discrepancies are flagged for the sample deed.

### Design notes

- The LLM is treated as an **untrusted parser**: it only shapes text into JSON.
- All important semantics (dates, amounts, county lookup, tax rates) are recomputed or validated in code.
- Errors are always **explicit**, with machine-readable codes and human-readable messages, so bad deeds are never quietly recorded.


