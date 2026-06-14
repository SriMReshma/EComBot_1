"""Product and inventory tools."""

from __future__ import annotations

from typing import Any

from rag.retriever import find_product_by_name_or_id, load_products, products_under_budget
from services.mcp_inventory import check_stock, list_variants


def lookup_product(value: str) -> dict[str, Any]:
    product = find_product_by_name_or_id(value)
    if not product:
        return {"found": False, "error_type": "not_found", "query": value}
    return {"found": True, **product}


def find_products(category: str | None = None, budget_inr: int | None = None) -> list[dict[str, Any]]:
    if budget_inr is not None:
        return products_under_budget(category, budget_inr)
    products = load_products()
    if category:
        products = [p for p in products if p["category"].lower() == category.lower()]
    return sorted(products, key=lambda p: p["price_inr"])


def safe_check_stock(value: str) -> dict[str, Any]:
    if not value or not value.strip():
        return {"found": False, "error_type": "validation", "message": "Please provide a product name or product ID."}
    return check_stock(value)


def safe_list_variants(value: str) -> dict[str, Any]:
    if not value or not value.strip():
        return {"found": False, "error_type": "validation", "message": "Please provide a product family."}
    return list_variants(value)
