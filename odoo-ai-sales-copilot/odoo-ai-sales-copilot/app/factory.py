"""Composition root for CLI and web entry points."""

from __future__ import annotations

from app.config import BASE_DIR, Settings, settings
from app.extractor import build_extractor
from app.odoo_client import DemoOdooGateway, XmlRpcOdooGateway
from app.service import QuotationService


def build_service(config: Settings = settings) -> QuotationService:
    extractor = build_extractor(config)
    if config.is_demo:
        gateway = DemoOdooGateway(
            products_path=BASE_DIR / "samples" / "products.json",
            customers_path=BASE_DIR / "samples" / "customers.json",
            quote_store=config.quote_store,
        )
    else:
        if not config.odoo_api_key:
            raise ValueError("ODOO_API_KEY is required when APP_MODE=odoo")
        gateway = XmlRpcOdooGateway(
            url=config.odoo_url,
            database=config.odoo_db,
            username=config.odoo_username,
            api_key=config.odoo_api_key,
        )
    return QuotationService(
        extractor=extractor,
        gateway=gateway,
        match_threshold=config.match_threshold,
        extraction_threshold=config.extraction_threshold,
        audit_log=config.audit_log,
    )
