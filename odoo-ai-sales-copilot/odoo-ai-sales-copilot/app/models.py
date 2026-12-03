"""Typed contracts shared by the extraction, matching, and Odoo layers."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, computed_field, field_validator


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ExtractedItem(BaseModel):
    description: str = Field(min_length=1, max_length=300)
    quantity: float = Field(gt=0, le=1_000_000)
    sku: str | None = Field(default=None, max_length=100)


class ExtractedEmail(BaseModel):
    customer_name: str | None = Field(default=None, max_length=200)
    email: str | None = Field(default=None, max_length=320)
    phone: str | None = Field(default=None, max_length=80)
    delivery_city: str | None = Field(default=None, max_length=120)
    notes: str | None = Field(default=None, max_length=2000)
    items: list[ExtractedItem] = Field(default_factory=list, max_length=100)
    missing_fields: list[str] = Field(default_factory=list, max_length=20)
    confidence: float = Field(default=0.0, ge=0, le=1)


class CatalogProduct(BaseModel):
    id: int
    name: str
    sku: str
    list_price: float = Field(ge=0)
    currency: str = "USD"
    qty_available: float = 0
    aliases: list[str] = Field(default_factory=list)


class Customer(BaseModel):
    id: int
    name: str
    email: str | None = None


class MatchedLine(BaseModel):
    requested: str
    product_id: int
    product_name: str
    sku: str
    quantity: float
    unit_price: float
    currency: str
    confidence: float = Field(ge=0, le=1)
    match_reason: str

    @computed_field
    @property
    def subtotal(self) -> float:
        """Serialized so API consumers and the UI receive the same line total."""
        return round(self.quantity * self.unit_price, 2)


class QuoteStatus(str, Enum):
    DRAFT_CREATED = "draft_created"
    NEEDS_REVIEW = "needs_review"
    ERROR = "error"


class QuoteResult(BaseModel):
    request_id: str = Field(default_factory=lambda: uuid4().hex[:12])
    created_at: datetime = Field(default_factory=utc_now)
    status: QuoteStatus
    mode: Literal["demo", "odoo"]
    extraction: ExtractedEmail
    customer: Customer | None = None
    lines: list[MatchedLine] = Field(default_factory=list)
    unmatched_items: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    subtotal: float = 0
    currency: str = "USD"
    quotation_id: int | None = None
    quotation_name: str | None = None
    quotation_url: str | None = None


class ProcessRequest(BaseModel):
    email_text: str = Field(min_length=10, max_length=50_000)

    @field_validator("email_text")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("email_text cannot be blank")
        return value.strip()
