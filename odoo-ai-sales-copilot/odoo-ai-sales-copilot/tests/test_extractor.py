from __future__ import annotations

from app.extractor import HeuristicExtractor


def test_extracts_customer_items_and_delivery_city(sample_email: str):
    result = HeuristicExtractor().extract(sample_email)

    assert result.email == "ayesha@example.com"
    assert result.customer_name == "Ayesha Khan"
    assert result.delivery_city == "Lahore"
    assert len(result.items) >= 2
    assert any(
        item.description.casefold() == "ergonomic office chairs" and item.quantity == 20
        for item in result.items
    )
    assert result.confidence >= 0.70


def test_missing_items_is_visible_not_invented():
    result = HeuristicExtractor().extract(
        "Hello, could you send me your latest catalog? Thanks, Sam sam@example.com"
    )

    assert result.items == []
    assert "products and quantities" in result.missing_fields


def test_quoted_history_is_not_processed_as_new_request():
    email = """Please quote 2 ergonomic office chairs. ayesha@example.com
On Monday, someone wrote:
Please quote 999 electric standing desks.
"""
    result = HeuristicExtractor().extract(email)

    assert all(item.quantity != 999 for item in result.items)


def test_zero_quantity_is_not_accepted():
    result = HeuristicExtractor().extract(
        "Please quote 0 ergonomic office chairs. ayesha@example.com"
    )

    assert all(item.quantity > 0 for item in result.items)
