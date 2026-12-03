"""Application orchestration: extract, validate, match, and create a draft."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from app.catalog import match_product
from app.extractor import Extractor
from app.models import MatchedLine, QuoteResult, QuoteStatus
from app.odoo_client import OdooGateway


class QuotationService:
    def __init__(
        self,
        extractor: Extractor,
        gateway: OdooGateway,
        match_threshold: float = 0.78,
        extraction_threshold: float = 0.70,
        audit_log: str | Path | None = None,
    ) -> None:
        self.extractor = extractor
        self.gateway = gateway
        self.match_threshold = match_threshold
        self.extraction_threshold = extraction_threshold
        self.audit_log = Path(audit_log) if audit_log else None

    def process(self, email_text: str) -> QuoteResult:
        extraction = self.extractor.extract(email_text)
        warnings = list(extraction.missing_fields)
        if extraction.missing_fields:
            warnings = [f"Missing: {field}" for field in extraction.missing_fields]

        customer = self.gateway.find_customer(extraction.email, extraction.customer_name)
        if not customer:
            warnings.append("No unique existing Odoo customer matched; human review required.")

        products = self.gateway.list_products()
        lines: list[MatchedLine] = []
        unmatched: list[str] = []
        for item in extraction.items:
            product, score, reason, match_warnings = match_product(
                item.description,
                item.sku,
                products,
                self.match_threshold,
            )
            warnings.extend(match_warnings)
            if not product:
                unmatched.append(item.description)
                continue
            lines.append(
                MatchedLine(
                    requested=item.description,
                    product_id=product.id,
                    product_name=product.name,
                    sku=product.sku,
                    quantity=item.quantity,
                    unit_price=product.list_price,
                    currency=product.currency,
                    confidence=score,
                    match_reason=reason,
                )
            )
            if product.qty_available and item.quantity > product.qty_available:
                warnings.append(
                    f"{product.name}: requested {item.quantity:g}, "
                    f"only {product.qty_available:g} currently on hand."
                )

        needs_review = (
            extraction.confidence < self.extraction_threshold
            or bool(extraction.missing_fields)
            or not extraction.items
            or bool(unmatched)
            or not customer
        )
        subtotal = round(sum(line.subtotal for line in lines), 2)
        currency = lines[0].currency if lines else "USD"

        if needs_review:
            result = QuoteResult(
                status=QuoteStatus.NEEDS_REVIEW,
                mode=self.gateway.mode,
                extraction=extraction,
                customer=customer,
                lines=lines,
                unmatched_items=unmatched,
                warnings=warnings,
                subtotal=subtotal,
                currency=currency,
            )
        else:
            note = self._quotation_note(extraction)
            quote_id, quote_name, quote_url = self.gateway.create_draft_quotation(
                customer=customer,
                lines=lines,
                reference=f"AI-EMAIL-{datetime.now(timezone.utc):%Y%m%d}-{extraction.confidence:.2f}",
                note=note,
            )
            result = QuoteResult(
                status=QuoteStatus.DRAFT_CREATED,
                mode=self.gateway.mode,
                extraction=extraction,
                customer=customer,
                lines=lines,
                warnings=warnings,
                subtotal=subtotal,
                currency=currency,
                quotation_id=quote_id,
                quotation_name=quote_name,
                quotation_url=quote_url,
            )
        self._audit(result)
        return result

    @staticmethod
    def _quotation_note(extraction) -> str:
        details = [
            "Created by AI Email-to-Quotation Copilot. Human review required.",
            f"Extraction confidence: {extraction.confidence:.0%}",
        ]
        if extraction.delivery_city:
            details.append(f"Requested delivery city: {extraction.delivery_city}")
        if extraction.notes:
            details.append(f"Source summary: {extraction.notes[:1000]}")
        return "\n".join(details)

    def _audit(self, result: QuoteResult) -> None:
        if not self.audit_log:
            return
        self.audit_log.parent.mkdir(parents=True, exist_ok=True)
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "request_id": result.request_id,
            "status": result.status.value,
            "mode": result.mode,
            "extractor": self.extractor.name,
            "extraction_confidence": result.extraction.confidence,
            "customer_id": result.customer.id if result.customer else None,
            "quotation_id": result.quotation_id,
            "line_count": len(result.lines),
            "unmatched_count": len(result.unmatched_items),
            "subtotal": result.subtotal,
        }
        with self.audit_log.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event) + "\n")
