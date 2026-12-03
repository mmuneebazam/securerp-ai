"""FastAPI application with a small, dependency-free browser interface."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from app.config import BASE_DIR, settings
from app.factory import build_service
from app.models import ProcessRequest, QuoteResult

app = FastAPI(
    title="AI Email-to-Quotation Copilot",
    version="0.1.0",
    description="Extract customer emails and create draft Odoo quotations with human review.",
)


@app.get("/health")

def health() -> dict:
    return {
        "status": "ok",
        "mode": "demo" if settings.is_demo else "odoo",
        "extractor": "llm" if settings.llm_enabled else "offline-heuristic",
        "auto_confirm": False,
    }


@app.get("/api/sample-email")

def sample_email() -> dict:
    return {
        "email": (BASE_DIR / "samples" / "customer_email.txt").read_text(
            encoding="utf-8"
        )
    }


@app.post("/api/quotations/draft", response_model=QuoteResult)

def create_draft(request: ProcessRequest) -> QuoteResult:
    try:
        return build_service().process(request.email_text)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Quotation workflow failed safely: {type(exc).__name__}: {exc}",
        ) from exc


@app.get("/api/demo/quotations")
def demo_quotations() -> list[dict]:
    if not settings.is_demo:
        raise HTTPException(status_code=404, detail="Only available in demo mode.")
    if not settings.quote_store.exists():
        return []
    return json.loads(settings.quote_store.read_text(encoding="utf-8"))


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return (Path(__file__).parent / "static" / "index.html").read_text(encoding="utf-8")
