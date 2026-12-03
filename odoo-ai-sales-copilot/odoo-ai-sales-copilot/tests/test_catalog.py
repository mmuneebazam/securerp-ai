from __future__ import annotations

import pytest

from app.catalog import load_products, match_product, normalize
from app.config import BASE_DIR


@pytest.fixture()
def products():
    return load_products(BASE_DIR / "samples" / "products.json")


def test_normalize_handles_punctuation_and_case():
    assert normalize("  27-inch, 4K Monitor! ") == "27 inch 4k monitor"


def test_exact_sku_wins(products):
    product, score, reason, warnings = match_product(
        "something unclear", "chair-erg-01", products, 0.78
    )

    assert product is not None
    assert product.id == 101
    assert score == 1.0
    assert "Exact SKU" in reason
    assert warnings == []


def test_alias_match(products):
    product, score, _, _ = match_product("standing desks", None, products, 0.78)

    assert product is not None
    assert product.id == 102
    assert score >= 0.95


def test_unknown_product_is_not_guessed(products):
    product, score, reason, _ = match_product(
        "premium conference tables", None, products, 0.78
    )

    assert product is None
    assert score < 0.78
    assert "below" in reason


def test_unknown_sku_falls_back_with_warning(products):
    product, _, _, warnings = match_product(
        "LED desk lamp", "DOES-NOT-EXIST", products, 0.78
    )

    assert product is not None
    assert product.id == 103
    assert any("was not found" in warning for warning in warnings)
