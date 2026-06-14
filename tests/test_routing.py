import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agents.orchestrator import Orchestrator
from shared.models import SessionState


def test_order_status_routes_to_support_agent():
    response = Orchestrator().handle("Where is my order ORD-001?", SessionState())
    assert response.agent == "Support Agent"
    assert response.intent == "order_status"
    assert response.cards[0]["type"] == "order_status"
    assert "Out for delivery" in response.text


def test_product_recommendation_routes_to_sales_agent():
    response = Orchestrator().handle("What phone should I buy under 20000?", SessionState())
    assert response.agent == "Sales Agent"
    assert response.intent == "recommendation"
    assert response.reasoning
    assert any(card["type"] == "product" for card in response.cards)


def test_multi_turn_state_keeps_order_context():
    bot = Orchestrator()
    state = SessionState()
    first = bot.handle("Where is my order ORD-002?", state)
    second = bot.handle("Cancel my order", state)
    assert first.intent == "order_status"
    assert second.intent == "cancel_order"
    assert "ORD-002" in second.text

