"""
mcp_inventory.py - FastMCP-compatible mock inventory backend.
"""

from __future__ import annotations

from typing import Any

from rag.retriever import find_product_by_name_or_id, load_products


def check_stock(product_id: str) -> dict[str, Any]:
    product = find_product_by_name_or_id(product_id)
    if not product:
        return {"found": False, "error_type": "not_found", "product_id": product_id}
    return {
        "found": True,
        "product_id": product["id"],
        "sku": product.get("sku"),
        "name": product["name"],
        "stock": product["stock"],
        "available": product["stock"] > 0,
    }


def list_variants(product_family: str) -> dict[str, Any]:
    family = (product_family or "").strip().lower()
    matches = [p for p in load_products() if family in p["name"].lower() or family in p["category"].lower()]
    if not matches:
        return {"found": False, "error_type": "not_found", "product_family": product_family}
    return {
        "found": True,
        "product_family": product_family,
        "variants": [
            {"product_id": p["id"], "sku": p.get("sku"), "name": p["name"], "price_inr": p["price_inr"], "stock": p["stock"]}
            for p in matches
        ],
    }


def build_fastmcp_server():
    try:
        from fastmcp import FastMCP
    except ImportError as exc:
        raise RuntimeError("fastmcp is not installed. Install optional MCP dependencies first.") from exc

    server = FastMCP("ecombot-inventory")
    server.tool(check_stock)
    server.tool(list_variants)
    return server


if __name__ == "__main__":
    build_fastmcp_server().run()
