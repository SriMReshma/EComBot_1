import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agents.orchestrator import Orchestrator
from rag.retriever import retrieve


def test_tv_warranty_is_grounded_in_faq():
    response = Orchestrator().handle("What is the warranty on the Samsung TV?")
    assert response.agent == "Support Agent"
    assert "warranty" in response.text.lower()
    assert "faq-tv-warranty" in response.sources


def test_unknown_product_gets_graceful_fallback():
    response = Orchestrator().handle("Tell me about the Phantom Nebula Phone 99")
    assert "do not have a grounded catalog match" in response.text.lower()


def test_retrieval_returns_product_source():
    chunks = retrieve("Redmi Note 13 phone under 20000")
    assert any(chunk["source"] == "PHONE-RN13" for chunk in chunks)

