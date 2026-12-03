"""Odoo adapters. The real adapter can create drafts, never confirm orders."""

from __future__ import annotations

import json
import threading
import xmlrpc.client
from pathlib import Path
from typing import Protocol

from app.models import CatalogProduct, Customer, MatchedLine


class OdooGateway(Protocol):
    mode: str

    def find_customer(self, email: str | None, name: str | None) -> Customer | None:
        ...

    def list_products(self) -> list[CatalogProduct]:
        ...

    def create_draft_quotation(
        self,
        customer: Customer,
        lines: list[MatchedLine],
        reference: str,
        note: str,
    ) -> tuple[int, str, str | None]:
        ...


class DemoOdooGateway:
    """Local JSON-backed stand-in with the same behavior as the Odoo adapter."""

    mode = "demo"

    def __init__(
        self,
        products_path: str | Path,
        customers_path: str | Path,
        quote_store: str | Path,
    ) -> None:
        self.products = [
            CatalogProduct.model_validate(item)
            for item in json.loads(Path(products_path).read_text(encoding="utf-8"))
        ]
        self.customers = [
            Customer.model_validate(item)
            for item in json.loads(Path(customers_path).read_text(encoding="utf-8"))
        ]
        self.quote_store = Path(quote_store)
        self._lock = threading.Lock()

    def find_customer(self, email: str | None, name: str | None) -> Customer | None:
        if email:
            for customer in self.customers:
                if customer.email and customer.email.casefold() == email.casefold():
                    return customer
        if name:
            normalized = " ".join(name.casefold().split())
            for customer in self.customers:
                if customer.name.casefold() == normalized:
                    return customer
        return None

    def list_products(self) -> list[CatalogProduct]:
        return self.products

    def create_draft_quotation(
        self,
        customer: Customer,
        lines: list[MatchedLine],
        reference: str,
        note: str,
    ) -> tuple[int, str, str | None]:
        with self._lock:
            quotes = []
            if self.quote_store.exists():
                quotes = json.loads(self.quote_store.read_text(encoding="utf-8"))
            quote_id = max((row["id"] for row in quotes), default=1000) + 1
            quote_name = f"S-DEMO-{quote_id:05d}"
            quotes.append(
                {
                    "id": quote_id,
                    "name": quote_name,
                    "state": "draft",
                    "customer": customer.model_dump(),
                    "reference": reference,
                    "note": note,
                    "lines": [
                        {**line.model_dump(), "subtotal": line.subtotal}
                        for line in lines
                    ],
                }
            )
            self.quote_store.parent.mkdir(parents=True, exist_ok=True)
            self.quote_store.write_text(json.dumps(quotes, indent=2), encoding="utf-8")
        return quote_id, quote_name, None


class XmlRpcOdooGateway:
    """Odoo external API adapter using a user-supplied API key.

    Security property: this class intentionally has no action_confirm method.
    Sale orders are created in Odoo's default draft/quotation state.
    """

    mode = "odoo"

    def __init__(
        self,
        url: str,
        database: str,
        username: str,
        api_key: str,
        timeout: float = 30,
    ) -> None:
        self.url = url.rstrip("/")
        self.database = database
        self.username = username
        self.api_key = api_key
        self.timeout = timeout
        self._uid: int | None = None

    def _proxy(self, path: str):
        # xmlrpc.client has no per-proxy timeout argument. A transport keeps
        # network behavior bounded while preserving the standard library API.
        transport = xmlrpc.client.Transport()
        original = transport.make_connection

        def make_connection(host):
            connection = original(host)
            connection.timeout = self.timeout
            return connection

        transport.make_connection = make_connection  # type: ignore[method-assign]
        return xmlrpc.client.ServerProxy(
            f"{self.url}{path}", transport=transport, allow_none=True
        )

    @property
    def uid(self) -> int:
        if self._uid is None:
            common = self._proxy("/xmlrpc/2/common")
            self._uid = common.authenticate(
                self.database, self.username, self.api_key, {}
            )
            if not self._uid:
                raise PermissionError("Odoo authentication failed. Check credentials.")
        return self._uid

    def _execute(self, model: str, method: str, *args, **kwargs):
        models = self._proxy("/xmlrpc/2/object")
        return models.execute_kw(
            self.database,
            self.uid,
            self.api_key,
            model,
            method,
            list(args),
            kwargs,
        )

    def find_customer(self, email: str | None, name: str | None) -> Customer | None:
        domain = None
        if email:
            domain = [("email", "=ilike", email)]
        elif name:
            domain = [("name", "ilike", name)]
        if not domain:
            return None
        rows = self._execute(
            "res.partner",
            "search_read",
            domain,
            fields=["id", "name", "email"],
            limit=2,
        )
        if len(rows) != 1:
            return None
        return Customer.model_validate(rows[0])

    def list_products(self) -> list[CatalogProduct]:
        rows = self._execute(
            "product.product",
            "search_read",
            [("sale_ok", "=", True), ("active", "=", True)],
            fields=["id", "name", "default_code", "list_price", "qty_available"],
            limit=2000,
        )
        return [
            CatalogProduct(
                id=row["id"],
                name=row["name"],
                sku=row.get("default_code") or f"ODOO-{row['id']}",
                list_price=float(row.get("list_price") or 0),
                qty_available=float(row.get("qty_available") or 0),
            )
            for row in rows
        ]

    def create_draft_quotation(
        self,
        customer: Customer,
        lines: list[MatchedLine],
        reference: str,
        note: str,
    ) -> tuple[int, str, str | None]:
        order_lines = [
            (
                0,
                0,
                {
                    "product_id": line.product_id,
                    "product_uom_qty": line.quantity,
                    "price_unit": line.unit_price,
                },
            )
            for line in lines
        ]
        quotation_id = self._execute(
            "sale.order",
            "create",
            {
                "partner_id": customer.id,
                "client_order_ref": reference,
                "note": note,
                "order_line": order_lines,
            },
        )
        rows = self._execute(
            "sale.order",
            "read",
            [quotation_id],
            fields=["name", "state"],
        )
        if not rows or rows[0].get("state") not in {"draft", "sent"}:
            raise RuntimeError("Odoo did not return a draft quotation; review it manually.")
        url = f"{self.url}/web#id={quotation_id}&model=sale.order&view_type=form"
        return int(quotation_id), rows[0]["name"], url
