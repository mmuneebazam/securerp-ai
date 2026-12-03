"""Deterministic product matching with explainable confidence scores."""

from __future__ import annotations

import json
import re
from difflib import SequenceMatcher
from pathlib import Path

from app.models import CatalogProduct


def normalize(value: str) -> str:
    value = value.casefold().replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def load_products(path: str | Path) -> list[CatalogProduct]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [CatalogProduct.model_validate(item) for item in raw]


def _score(query: str, candidate: str) -> float:
    q, c = normalize(query), normalize(candidate)
    if not q or not c:
        return 0.0
    if q == c:
        return 1.0
    if q in c or c in q:
        shorter = min(len(q), len(c))
        longer = max(len(q), len(c))
        return 0.82 + 0.16 * (shorter / longer)
    q_tokens, c_tokens = set(q.split()), set(c.split())
    overlap = len(q_tokens & c_tokens) / max(1, len(q_tokens | c_tokens))
    sequence = SequenceMatcher(None, q, c).ratio()
    return round(0.55 * sequence + 0.45 * overlap, 4)


def match_product(
    description: str,
    sku: str | None,
    products: list[CatalogProduct],
    threshold: float,
) -> tuple[CatalogProduct | None, float, str, list[str]]:
    """Return (product, score, explanation, warnings).

    Exact SKU and exact alias matches are favored. Fuzzy matches below the
    configured threshold are never sent to Odoo.
    """
    warnings: list[str] = []
    if sku:
        for product in products:
            if normalize(product.sku) == normalize(sku):
                return product, 1.0, f"Exact SKU match: {product.sku}", warnings
        warnings.append(f"SKU '{sku}' was not found; tried name matching.")

    scored: list[tuple[float, CatalogProduct, str]] = []
    for product in products:
        candidates = [(product.name, "name")]
        candidates += [(alias, "alias") for alias in product.aliases]
        for candidate, kind in candidates:
            score = _score(description, candidate)
            scored.append((score, product, f"Matched {kind} '{candidate}'"))

    if not scored:
        return None, 0.0, "The product catalog is empty.", warnings

    scored.sort(key=lambda row: row[0], reverse=True)
    best_score, best_product, reason = scored[0]
    distinct_runners_up = {
        product.id: score
        for score, product, _ in scored[1:]
        if product.id != best_product.id
    }
    runner_up = max(distinct_runners_up.values(), default=0.0)

    if best_score < threshold:
        return None, best_score, f"Best match was below {threshold:.0%}: {reason}", warnings
    if runner_up >= threshold and best_score - runner_up < 0.04:
        warnings.append(
            f"Ambiguous product '{description}': another catalog item scored {runner_up:.0%}."
        )
        return None, best_score, "Top product matches were too close to choose safely.", warnings
    return best_product, best_score, reason, warnings
