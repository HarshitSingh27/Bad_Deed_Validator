import argparse
import json
from pathlib import Path
from typing import Optional

from .workflow import RAW_DEED_TEXT, run_deed_validation


def _read_text_from_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Bad Deed Validator - validate messy deed OCR text."
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Path to a text file containing raw deed OCR text. "
        "If omitted, the built-in sample deed is used.",
    )

    args = parser.parse_args(argv)

    if args.file:
        raw_text = _read_text_from_file(Path(args.file))
    else:
        raw_text = RAW_DEED_TEXT

    # Note: LLMClient is constructed inside run_deed_validation.
    result = run_deed_validation(raw_text=raw_text)

    print(json.dumps(result.dict(), indent=2, default=str))


if __name__ == "__main__":
    main()


