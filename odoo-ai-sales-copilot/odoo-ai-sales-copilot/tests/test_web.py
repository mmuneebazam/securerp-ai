from __future__ import annotations

import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

from app.web import app


@pytest.fixture()
def client():
    return TestClient(app)


def test_health_reports_safe_defaults(client):
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["auto_confirm"] is False


def test_browser_ui_is_served(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Email in. Draft quotation out." in response.text


def test_sample_email_endpoint(client):
    response = client.get("/api/sample-email")

    assert response.status_code == 200
    assert "ergonomic office chairs" in response.json()["email"]


def test_invalid_short_input_is_rejected(client):
    response = client.post("/api/quotations/draft", json={"email_text": "short"})

    assert response.status_code == 422


def test_api_serializes_line_subtotals(client):
    response = client.post(
        "/api/quotations/draft",
        json={
            "email_text": (
                "Please quote 2 ergonomic office chairs. "
                "My email is ayesha@example.com."
            )
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["lines"][0]["subtotal"] == 498.0
    assert body["subtotal"] == 498.0


def test_api_returns_safe_review_for_unknown_product(client):
    response = client.post(
        "/api/quotations/draft",
        json={
            "email_text": (
                "Please quote 3 premium conference tables. "
                "My email is ayesha@example.com."
            )
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "needs_review"
    assert body["quotation_id"] is None
