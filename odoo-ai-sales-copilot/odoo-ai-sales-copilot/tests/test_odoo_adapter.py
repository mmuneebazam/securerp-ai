from __future__ import annotations

import xmlrpc.client

import pytest

from app.models import Customer, MatchedLine
from app.odoo_client import XmlRpcOdooGateway


class FakeProxy:
    def __init__(self, calls):
        self.calls = calls

    def authenticate(self, db, username, key, options):
        self.calls.append(("authenticate", db, username))
        return 42

    def execute_kw(self, db, uid, key, model, method, args, kwargs):
        self.calls.append((model, method, args, kwargs))
        if model == "sale.order" and method == "create":
            return 777
        if model == "sale.order" and method == "read":
            return [{"name": "S00777", "state": "draft"}]
        return []


@pytest.fixture()
def gateway(monkeypatch):
    calls = []
    client = XmlRpcOdooGateway(
        "https://odoo.example", "erp", "integration", "secret"
    )
    monkeypatch.setattr(client, "_proxy", lambda path: FakeProxy(calls))
    return client, calls


def test_adapter_creates_draft_without_confirmation(gateway):
    client, calls = gateway
    line = MatchedLine(
        requested="chair",
        product_id=101,
        product_name="Ergonomic Office Chair",
        sku="CHAIR-ERG-01",
        quantity=2,
        unit_price=249,
        currency="USD",
        confidence=1,
        match_reason="Exact SKU",
    )
    quote_id, name, url = client.create_draft_quotation(
        Customer(id=201, name="Ayesha Khan", email="ayesha@example.com"),
        [line],
        "AI-EMAIL-TEST",
        "Review before sending",
    )

    assert (quote_id, name) == (777, "S00777")
    assert "id=777" in url
    methods = [(call[0], call[1]) for call in calls if call[0] == "sale.order"]
    assert methods == [("sale.order", "create"), ("sale.order", "read")]
    assert all(call[1] != "action_confirm" for call in calls if len(call) > 1)


def test_adapter_has_no_confirm_method(gateway):
    client, _ = gateway
    assert not hasattr(client, "action_confirm")


def test_authentication_failure_is_explicit(monkeypatch):
    class DeniedProxy:
        def authenticate(self, *args):
            return False

    client = XmlRpcOdooGateway("https://odoo.example", "erp", "bad", "bad")
    monkeypatch.setattr(client, "_proxy", lambda path: DeniedProxy())

    with pytest.raises(PermissionError, match="authentication failed"):
        _ = client.uid
