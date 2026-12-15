"""
Tests for KiranaGuard and Geniffy memory integration.
"""

import os
import uuid
import pytest
from fastapi.testclient import TestClient

from src.server.app import app, _evaluate_credit_from_memory, _evaluate_supplier_from_memory
from src.memory import memory


def test_homepage_and_stateless_credit_endpoint():
    client = TestClient(app)
    res = client.get("/")
    assert res.status_code == 200
    assert "KiranaGuard" in res.text

    check_res = client.post(
        "/api/credit/check",
        json={
            "customer_name": "Ramesh",
            "amount_inr": 2500,
            "items_note": "Rice",
            "use_memory": False,
        },
    )
    assert check_res.status_code == 200
    body = check_res.json()
    assert body["evaluation"]["decision"] == "APPROVE (STATELESS)"


def test_credit_fails_without_geniffy_and_caps_with_geniffy():
    # Geniffy OFF -> blind approval
    off_res = _evaluate_credit_from_memory(
        customer_name="Ramesh",
        amount_inr=2500,
        items_note="Rice and oil",
        memory_notes="",
        use_memory=False,
    )
    assert off_res["decision"] == "APPROVE (STATELESS)"
    assert off_res["recommended_cap_inr"] == 2500

    # Geniffy ON -> caps credit based on recalled late-payment memory
    on_res = _evaluate_credit_from_memory(
        customer_name="Ramesh",
        amount_inr=2500,
        items_note="Rice and oil",
        memory_notes="- Cleared ₹2,000 bill 14 days late. Prefers India Gate Basmati.",
        use_memory=True,
    )
    assert on_res["decision"] == "CAP CREDIT"
    assert on_res["recommended_cap_inr"] == 1000.0
    assert any("India Gate Basmati" in p for p in on_res["preferences"])


def test_supplier_warns_with_geniffy_memory():
    on_res = _evaluate_supplier_from_memory(
        supplier_name="Gupta Wholesale",
        item_name="Basmati Rice 25kg",
        quantity="10 bags",
        delivery_day="Tuesday",
        memory_notes="- Tuesday rice delivery was 2kg short per bag.",
        use_memory=True,
    )
    assert on_res["badge"] == "red"
    assert any("Tuesday" in a for a in on_res["alerts"])


@pytest.mark.skipif(
    not os.getenv("GENIFFY_API_KEY"),
    reason="GENIFFY_API_KEY not set; skipping live Geniffy round-trip test.",
)
def test_geniffy_round_trip_remember_wait_recall_forget():
    test_shop = f"test_shop_{uuid.uuid4().hex[:8]}"
    try:
        res = memory.remember(
            test_shop,
            "Customer Ramesh (udhaar/credit log): Paid 2000 INR 14 days late and only buys India Gate Basmati.",
            title="Test credit log",
        )
        source_id = res.get("source_id")
        if source_id:
            memory.wait_for_source(test_shop, source_id, timeout=90.0)

        briefing = memory.recall(test_shop, cue="Ramesh credit history and brand preference")
        assert "Ramesh" in briefing or "14 days late" in briefing or "India Gate" in briefing
    finally:
        memory.forget(test_shop)
