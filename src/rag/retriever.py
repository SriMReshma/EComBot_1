"""
retriever.py - Lightweight local retrieval for product and FAQ grounding.

This mirrors the course RAG contract while avoiding external embedding calls in
the final submission. The scoring is token overlap plus exact phrase boosts,
which keeps tests deterministic and answers grounded in local JSON data.
"""

from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path
import re
from typing import Any

DATA_DIR = Path(__file__).parent / "data"


def _tokens(text: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", text.lower()) if len(token) > 2}


@lru_cache(maxsize=1)
def load_products() -> list[dict[str, Any]]:
    return json.loads((DATA_DIR / "products.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_faq() -> list[dict[str, str]]:
    return json.loads((DATA_DIR / "faq.json").read_text(encoding="utf-8"))


def retrieve(query: str, top_k: int = 3) -> list[dict[str, Any]]:
    """Return grounded product/FAQ snippets relevant to the query."""
    query_tokens = _tokens(query)
    if not query_tokens:
        return []

    docs: list[dict[str, Any]] = []
    for product in load_products():
        text = " ".join(
            [
                product["name"],
                product.get("sku", ""),
                product["category"],
                str(product["price_inr"]),
                product["best_for"],
                " ".join(product["features"]),
            ]
        )
        docs.append({"type": "product", "source": product["id"], "text": text, "data": product})

    for item in load_faq():
        docs.append(
            {
                "type": "faq",
                "source": item["id"],
                "text": f"{item['question']} {item['answer']}",
                "data": item,
            }
        )

    scored = []
    lowered = query.lower()
    for doc in docs:
        doc_tokens = _tokens(doc["text"])
        score = len(query_tokens & doc_tokens)
        if doc["data"].get("name", "").lower() in lowered:
            score += 5
        if doc["data"].get("question", "").lower() in lowered:
            score += 4
        if score > 0:
            scored.append((score, doc))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [doc for _, doc in scored[:top_k]]


def find_product_by_name_or_id(value: str) -> dict[str, Any] | None:
    """Find a product by ID, exact-ish name, or salient model words."""
    needle = value.strip().lower()
    if not needle:
        return None
    for product in load_products():
        if product["id"].lower() == needle or product.get("sku", "").lower() == needle or product["name"].lower() == needle:
            return product
        if all(part in product["name"].lower() for part in _tokens(needle)):
            return product
    return None


def products_under_budget(category: str | None, budget_inr: int) -> list[dict[str, Any]]:
    products = load_products()
    if category:
        products = [p for p in products if p["category"].lower() == category.lower()]
    return sorted([p for p in products if p["price_inr"] <= budget_inr], key=lambda p: p["price_inr"])
