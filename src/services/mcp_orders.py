"""
mcp_orders.py - FastMCP-compatible mock order backend.

If fastmcp is installed, run this file to expose MCP tools. The plain Python
functions are also used directly by tests and the local deterministic agents.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any

ORDERS: dict[str, dict[str, Any]] = {
    "ORD-001": {
        "order_id": "ORD-001",
        "customer": "Aarav Sharma",
        "items": [{"product_id": "PHONE-RN13", "name": "Redmi Note 13", "qty": 1}],
        "status": "Out for delivery",
        "eta": "2026-06-15",
        "can_cancel": False,
        "invoice_url": "https://example.local/invoices/ORD-001.pdf",
    },
    "ORD-002": {
        "order_id": "ORD-002",
        "customer": "Maya Rao",
        "items": [{"product_id": "TV-SAM55", "name": "Samsung Crystal 55 inch 4K TV", "qty": 1}],
        "status": "Processing",
        "eta": "2026-06-18",
        "can_cancel": True,
        "invoice_url": "https://example.local/invoices/ORD-002.pdf",
    },
    "ORD-003": {
        "order_id": "ORD-003",
        "customer": "Leena Fernandes",
        "items": [{"product_id": "ACC-C65", "name": "65 W USB-C Fast Charger", "qty": 2}],
        "status": "Delivered",
        "eta": "Delivered on 2026-06-10",
        "can_cancel": False,
        "invoice_url": "https://example.local/invoices/ORD-003.pdf",
    },
}


def _clean_order_id(order_id: str) -> str:
    return (order_id or "").strip().upper()


def get_order_status(order_id: str) -> dict[str, Any]:
    order_id = _clean_order_id(order_id)
    if order_id == "ORD-TIMEOUT":
        return {"found": False, "error_type": "timeout", "message": "Order service timed out."}
    order = ORDERS.get(order_id)
    if not order:
        return {"found": False, "error_type": "not_found", "order_id": order_id}
    return {"found": True, **deepcopy(order)}


def cancel_order(order_id: str) -> dict[str, Any]:
    order_id = _clean_order_id(order_id)
    if order_id == "ORD-500":
        return {"cancelled": False, "error_type": "server_error", "message": "Order service failed."}
    order = ORDERS.get(order_id)
    if not order:
        return {"cancelled": False, "error_type": "not_found", "order_id": order_id}
    if not order["can_cancel"]:
        return {
            "cancelled": False,
            "error_type": "not_allowed",
            "order_id": order_id,
            "message": "This order cannot be cancelled because it has already shipped or completed.",
        }
    return {"cancelled": True, "order_id": order_id, "message": f"Order {order_id} has been cancelled."}


def get_invoice(order_id: str) -> dict[str, Any]:
    order = get_order_status(order_id)
    if not order.get("found"):
        return order
    return {"found": True, "order_id": order["order_id"], "invoice_url": order["invoice_url"]}


def build_fastmcp_server():
    """Build a FastMCP server when fastmcp is available."""
    try:
        from fastmcp import FastMCP
    except ImportError as exc:
        raise RuntimeError("fastmcp is not installed. Install optional MCP dependencies first.") from exc

    server = FastMCP("ecombot-orders")
    server.tool(get_order_status)
    server.tool(cancel_order)
    server.tool(get_invoice)
    return server


if __name__ == "__main__":
    build_fastmcp_server().run()
