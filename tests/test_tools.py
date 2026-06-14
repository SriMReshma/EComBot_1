import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tools.order_tools import safe_cancel_order, safe_get_order_status
from tools.product_tools import safe_check_stock


def test_order_status_success_and_not_found():
    ok = safe_get_order_status("ORD-001")
    missing = safe_get_order_status("ORD-FAKE99")
    assert ok["found"] is True
    assert missing["found"] is False
    assert missing["error_type"] == "not_found"


def test_order_timeout_is_controlled():
    result = safe_get_order_status("ORD-TIMEOUT")
    assert result["found"] is False
    assert result["error_type"] == "timeout"


def test_cancel_order_success():
    result = safe_cancel_order("ORD-002")
    assert result["cancelled"] is True


def test_inventory_stock_success():
    result = safe_check_stock("PHONE-RN13")
    assert result["found"] is True
    assert result["stock"] > 0

