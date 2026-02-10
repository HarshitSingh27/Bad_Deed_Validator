from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .llm_client import LLMClient
from .workflow import run_deed_validation


app = FastAPI(title="Bad Deed Validator")


class DeedRequest(BaseModel):
    raw_text: str


@app.post("/validate-deed")
def validate_deed(request: DeedRequest):
    """
    Validate the provided deed OCR text and return a structured result.
    """

    try:
        client = LLMClient()
        result = run_deed_validation(raw_text=request.raw_text, client=client)
    except RuntimeError as exc:
        # Configuration/LLM issues are surfaced as 500s with a clear message.
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {exc}") from exc

    return result.dict()


