"""Order tool wrappers with input validation and user-safe errors."""

from __future__ import annotations

import re
from typing import Any

from services.mcp_orders import cancel_order, get_invoice, get_order_status

ORDER_ID_PATTERN = re.compile(r"^ORD-[0-9A-Z]{3,}$")


def validate_order_id(order_id: str) -> tuple[bool, str]:
    clean = (order_id or "").strip().upper()
    return bool(ORDER_ID_PATTERN.match(clean)), clean


def safe_get_order_status(order_id: str) -> dict[str, Any]:
    valid, clean = validate_order_id(order_id)
    if not valid:
        return {"found": False, "error_type": "validation", "message": "Please provide an order ID like ORD-001."}
    return get_order_status(clean)


def safe_cancel_order(order_id: str) -> dict[str, Any]:
    valid, clean = validate_order_id(order_id)
    if not valid:
        return {"cancelled": False, "error_type": "validation", "message": "Please provide an order ID like ORD-002."}
    return cancel_order(clean)


def safe_get_invoice(order_id: str) -> dict[str, Any]:
    valid, clean = validate_order_id(order_id)
    if not valid:
        return {"found": False, "error_type": "validation", "message": "Please provide an order ID like ORD-001."}
    return get_invoice(clean)

