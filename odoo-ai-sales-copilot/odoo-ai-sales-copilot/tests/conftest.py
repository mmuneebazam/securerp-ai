from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.config import BASE_DIR
from app.extractor import HeuristicExtractor
from app.odoo_client import DemoOdooGateway
from app.service import QuotationService


@pytest.fixture()
def gateway(tmp_path: Path) -> DemoOdooGateway:
    return DemoOdooGateway(
        products_path=BASE_DIR / "samples" / "products.json",
        customers_path=BASE_DIR / "samples" / "customers.json",
        quote_store=tmp_path / "quotes.json",
    )


@pytest.fixture()
def service(gateway: DemoOdooGateway, tmp_path: Path) -> QuotationService:
    return QuotationService(
        extractor=HeuristicExtractor(),
        gateway=gateway,
        match_threshold=0.78,
        extraction_threshold=0.70,
        audit_log=tmp_path / "audit.jsonl",
    )


@pytest.fixture()
def sample_email() -> str:
    return (BASE_DIR / "samples" / "customer_email.txt").read_text(encoding="utf-8")


@pytest.fixture()
def stored_quotes(gateway: DemoOdooGateway):
    def read():
        if not gateway.quote_store.exists():
            return []
        return json.loads(gateway.quote_store.read_text(encoding="utf-8"))
    return read
