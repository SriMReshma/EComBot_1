"""Support Agent - Day 1-8 eComBot v5 single-agent implementation."""

from __future__ import annotations

import re

from agents.model_router import route_model
from rag.retriever import retrieve
from shared.models import AgentResponse, SessionState
from tools.order_tools import safe_cancel_order, safe_get_invoice, safe_get_order_status
from tools.product_tools import lookup_product, safe_check_stock, safe_list_variants

ORDER_RE = re.compile(r"\bORD-[0-9A-Z]{3,}\b", re.I)
PRODUCT_ID_RE = re.compile(r"\bPRD-[0-9A-Z]{3,}\b|\bPHONE-[0-9A-Z]{2,}\b|\bTV-[0-9A-Z]{2,}\b|\bDECODER-[0-9A-Z]{1,}\b|\bACC-[0-9A-Z]{2,}\b", re.I)


def _extract_order_id(text: str, state: SessionState) -> str | None:
    match = ORDER_RE.search(text or "")
    if match:
        return match.group(0).upper()
    return state.last_order_id


def _order_card(order: dict) -> dict:
    return {
        "type": "order_status",
        "order_id": order["order_id"],
        "status": order["status"],
        "eta": order["eta"],
        "can_cancel": order["can_cancel"],
        "items": order["items"],
    }


class SupportAgent:
    name = "Support Agent"

    def handle(self, text: str, state: SessionState | None = None, intent: str | None = None) -> AgentResponse:
        state = state or SessionState()
        intent = intent or classify_intent(text)
        model, cost, model_trace = route_model(text)
        trace = ["single support agent handled request", *model_trace]
        lowered = text.lower()

        name = _extract_name(text)
        if name:
            state.customer_name = name
            return AgentResponse(
                text=f"Hi {name}, I have saved your name for this session. How can I help with your electronics order or product today?",
                agent=self.name,
                intent="save_customer_name",
                model=model,
                trace=trace,
                cost_usd=cost,
            )

        if any(word in lowered for word in ("cancel", "cancellation")):
            return self._cancel_order(text, state, model, cost, trace)
        if "invoice" in lowered or "bill" in lowered:
            return self._invoice(text, state, model, cost, trace)
        if any(word in lowered for word in ("stock", "available", "availability", "variant")):
            return self._inventory(text, state, model, cost, trace)
        if any(word in lowered for word in ("product", "price", "phone", "tv", "decoder", "charger", "prd-", "phone-", "acc-", "tv-")):
            return self._product_lookup(text, state, model, cost, trace)
        if any(word in lowered for word in ("order", "delivery", "status", "eta")):
            return self._order_status(text, state, model, cost, trace)
        return self._faq_answer(text, model, cost, trace, intent)

    def _order_status(self, text: str, state: SessionState, model: str, cost: float, trace: list[str]) -> AgentResponse:
        order_id = _extract_order_id(text, state)
        if not order_id:
            return AgentResponse(
                text="Please share your order ID in the format ORD-001 so I can check it.",
                agent=self.name,
                intent="order_status",
                model=model,
                trace=trace,
                cost_usd=cost,
            )
        result = safe_get_order_status(order_id)
        tool_call = {"name": "get_order_status", "args": {"order_id": order_id}, "result": result}
        if result.get("found"):
            state.last_order_id = result["order_id"]
            greeting = f"{state.customer_name}, " if state.customer_name else ""
            text_out = f"{greeting}Order {result['order_id']} is {result['status']}. ETA: {result['eta']}."
            return AgentResponse(
                text=text_out,
                agent=self.name,
                intent="order_status",
                model=model,
                trace=trace,
                tool_calls=[tool_call],
                cards=[_order_card(result)],
                cost_usd=cost,
            )
        message = _friendly_tool_error(result, "I could not find that order. Please check the order ID and try again.")
        return AgentResponse(
            text=message,
            agent=self.name,
            intent="order_status",
            model=model,
            trace=trace,
            tool_calls=[tool_call],
            cost_usd=cost,
        )

    def _cancel_order(self, text: str, state: SessionState, model: str, cost: float, trace: list[str]) -> AgentResponse:
        order_id = _extract_order_id(text, state)
        if not order_id:
            return AgentResponse(
                text="Please share the order ID you want to cancel, such as ORD-002.",
                agent=self.name,
                intent="cancel_order",
                model=model,
                trace=trace,
                cost_usd=cost,
            )
        result = safe_cancel_order(order_id)
        tool_call = {"name": "cancel_order", "args": {"order_id": order_id}, "result": result}
        if result.get("cancelled"):
            state.last_order_id = result["order_id"]
            return AgentResponse(
                text=result["message"],
                agent=self.name,
                intent="cancel_order",
                model=model,
                trace=trace,
                tool_calls=[tool_call],
                cards=[{"type": "order_status", "order_id": result["order_id"], "status": "Cancelled", "eta": "N/A"}],
                cost_usd=cost,
            )
        message = _friendly_tool_error(result, result.get("message", "I could not cancel that order."))
        return AgentResponse(
            text=message,
            agent=self.name,
            intent="cancel_order",
            model=model,
            trace=trace,
            tool_calls=[tool_call],
            cost_usd=cost,
        )

    def _invoice(self, text: str, state: SessionState, model: str, cost: float, trace: list[str]) -> AgentResponse:
        order_id = _extract_order_id(text, state)
        if not order_id:
            return AgentResponse(
                text="Please share your order ID so I can fetch the invoice.",
                agent=self.name,
                intent="invoice",
                model=model,
                trace=trace,
                cost_usd=cost,
            )
        result = safe_get_invoice(order_id)
        tool_call = {"name": "get_invoice", "args": {"order_id": order_id}, "result": result}
        if result.get("found"):
            state.last_order_id = result["order_id"]
            return AgentResponse(
                text=f"Invoice for {result['order_id']}: {result['invoice_url']}",
                agent=self.name,
                intent="invoice",
                model=model,
                trace=trace,
                tool_calls=[tool_call],
                cost_usd=cost,
            )
        return AgentResponse(
            text=_friendly_tool_error(result, "I could not find an invoice for that order."),
            agent=self.name,
            intent="invoice",
            model=model,
            trace=trace,
            tool_calls=[tool_call],
            cost_usd=cost,
        )

    def _product_lookup(self, text: str, state: SessionState, model: str, cost: float, trace: list[str]) -> AgentResponse:
        product_key = _extract_product_key(text, state)
        if not product_key:
            return AgentResponse(
                text="Please share a product name or product ID such as PRD-101 or PHONE-RN13.",
                agent=self.name,
                intent="product_lookup",
                model=model,
                trace=trace,
                cost_usd=cost,
            )
        result = lookup_product(product_key)
        tool_call = {"name": "lookup_product", "args": {"product_name": product_key}, "result": result}
        if result.get("found"):
            state.last_product_id = result["id"]
            return AgentResponse(
                text=f"{result['name']} costs Rs {result['price_inr']} and has {result['stock']} units in stock.",
                agent=self.name,
                intent="product_lookup",
                model=model,
                trace=trace,
                tool_calls=[tool_call],
                sources=[result["id"]],
                cost_usd=cost,
            )
        return AgentResponse(
            text="I could not find that product in the current catalog. Please check the product name or ID.",
            agent=self.name,
            intent="product_lookup",
            model=model,
            trace=trace,
            tool_calls=[tool_call],
            cost_usd=cost,
        )

    def _inventory(self, text: str, state: SessionState, model: str, cost: float, trace: list[str]) -> AgentResponse:
        product_key = _extract_product_key(text, state)
        if not product_key:
            return AgentResponse(
                text="Please share the product name, SKU, or family you want me to check.",
                agent=self.name,
                intent="inventory",
                model=model,
                trace=trace,
                cost_usd=cost,
            )
        if "variant" in text.lower():
            result = safe_list_variants(product_key)
            tool_name = "list_variants"
        else:
            result = safe_check_stock(product_key)
            tool_name = "check_stock"
        tool_call = {"name": tool_name, "args": {"product": product_key}, "result": result}
        if result.get("found") and tool_name == "check_stock":
            state.last_product_id = result["product_id"]
            return AgentResponse(
                text=f"{result['name']} is {'available' if result['available'] else 'out of stock'} with {result['stock']} units in stock.",
                agent=self.name,
                intent="inventory",
                model=model,
                trace=trace,
                tool_calls=[tool_call],
                cost_usd=cost,
            )
        if result.get("found"):
            variants = ", ".join(item["name"] for item in result["variants"])
            return AgentResponse(
                text=f"Available variants: {variants}.",
                agent=self.name,
                intent="inventory",
                model=model,
                trace=trace,
                tool_calls=[tool_call],
                cost_usd=cost,
            )
        return AgentResponse(
            text="I could not find that item in inventory. Please check the name, SKU, or family.",
            agent=self.name,
            intent="inventory",
            model=model,
            trace=trace,
            tool_calls=[tool_call],
            cost_usd=cost,
        )

    def _faq_answer(self, text: str, model: str, cost: float, trace: list[str], intent: str) -> AgentResponse:
        chunks = [chunk for chunk in retrieve(text) if chunk["type"] == "faq"]
        if not chunks:
            return AgentResponse(
                text="I do not have grounded support information for that. I can help with orders, cancellations, invoices, warranty, delivery, and returns.",
                agent=self.name,
                intent=intent,
                model=model,
                trace=trace,
                cost_usd=cost,
            )
        faq = chunks[0]["data"]
        return AgentResponse(
            text=faq["answer"],
            agent=self.name,
            intent=intent,
            model=model,
            trace=[*trace, f"grounded answer from {faq['id']}"],
            sources=[faq["id"]],
            cost_usd=cost,
        )


def _friendly_tool_error(result: dict, fallback: str) -> str:
    error_type = result.get("error_type")
    if error_type == "timeout":
        return "The order service is taking too long right now. Please try again shortly."
    if error_type == "server_error":
        return "The order service is temporarily unavailable. Please try again shortly."
    if error_type == "validation":
        return result.get("message", fallback)
    if error_type == "not_found":
        return fallback
    return result.get("message", fallback)


def classify_intent(text: str) -> str:
    lowered = (text or "").lower()
    if any(word in lowered for word in ("cancel", "cancellation")):
        return "cancel_order"
    if "invoice" in lowered or "bill" in lowered:
        return "invoice"
    if any(word in lowered for word in ("stock", "available", "variant")):
        return "inventory"
    if any(word in lowered for word in ("order", "track", "delivery", "status", "eta", "ord-")):
        return "order_status"
    if any(word in lowered for word in ("product", "price", "phone", "tv", "decoder", "charger", "prd-")):
        return "product_lookup"
    if "warranty" in lowered or "return" in lowered or "shipping" in lowered or "delivery" in lowered:
        return "rag_support"
    return "support"


def _extract_name(text: str) -> str | None:
    match = re.search(r"\bmy name is ([A-Za-z][A-Za-z -]{1,40})", text or "", re.I)
    if not match:
        return None
    return match.group(1).strip().title()


def _extract_product_key(text: str, state: SessionState) -> str | None:
    match = PRODUCT_ID_RE.search(text or "")
    if match:
        return match.group(0).upper()
    for chunk in retrieve(text):
        if chunk["type"] == "product":
            return chunk["data"]["id"]
    return state.last_product_id


root_agent = SupportAgent()
