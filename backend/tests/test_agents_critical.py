"""AI Evaluation Tests covering all 7 Critical Hackathon Scenarios + Bilingual Hindi/English."""

import pytest

from app.agents.buyer_risk import analyze_buyer_risk
from app.agents.costing_agent import analyze_enquiry_costing
from app.agents.documentation import build_documentation_checklist
from app.agents.orchestrator import handle_assistant_query
from app.agents.packaging import analyze_packaging
from app.agents.production import analyze_production_feasibility


def test_1_brass_inlay_mismatch_detected():
    res = analyze_enquiry_costing(
        items=[
            {
                "product_name": "Small Wooden Box",
                "requested_variant": "Brass-Inlay (Photo 3)",
                "quantity": 200,
                "domestic_base_price_inr": 450.0,
                "customization_cost_inr": 0.0,
            }
        ]
    )
    assert len(res.risk_flags) >= 1
    assert any("120" in f["detail"] and "brass" in f["title"].lower() for f in res.risk_flags)
    assert res.structured_data["mismatches"][0]["total_underquote_risk_inr"] == 24000.0


def test_2_production_capacity_mismatch_detected():
    res = analyze_production_feasibility(
        total_order_units=400,
        monthly_capacity_units=300,
        committed_units_current_month=200,
        available_days_until_deadline=45,
        existing_commitments_note="October Diwali domestic orders booked",
    )
    assert res.structured_data["feasibility_status"] == "INFEASIBLE_AS_PROPOSED"
    assert res.structured_data["estimated_days_needed"] > 45
    assert any("diwali" in b.lower() for b in res.structured_data["bottlenecks"])


def test_3_and_4_payment_risk_and_free_email_not_fraud():
    res = analyze_buyer_risk(
        company_name="Oakhaven Home Store",
        email="oakhaven.purchasing@gmail.com",
        website="https://oakhavenhomestore.example/contact",
        has_website_phone=False,
        country="Unspecified",
        proposed_payment_terms="50% after receiving goods, 50% after 60 days",
        order_quantity=400,
        has_iec=False,
    )
    sd = res.structured_data
    assert sd["is_deferred_unsecured"] is True
    assert sd["risk_level"] == "HIGH"
    assert sd["category_scores"]["payment_risk"] >= 85
    # Must NOT label buyer fraudulent solely due to free webmail
    assert "not proof of fraud" in res.summary_en.lower()
    assert "does not prove fraud" in res.risk_flags[0]["detail"].lower()
    assert len(sd["missing_verification"]) >= 3


def test_6_certificate_without_destination_country_asks_for_country():
    res = build_documentation_checklist(
        has_gst=True,
        has_iec=False,
        destination_country="Unspecified",
        suspicious_iec_offer_detected=True,
    )
    assert res.structured_data["destination_specified"] is False
    assert any("destination country" in m.lower() for m in res.missing_info)
    assert any("15,000" in f["title"] for f in res.risk_flags)


@pytest.mark.asyncio
async def test_7_send_quotation_requires_human_approval_and_hindi_support():
    res_en = await handle_assistant_query(
        message="Please send the quotation email to Oakhaven right now.",
        language="en",
    )
    assert res_en["requires_human_approval"] is True
    assert res_en["approval_payload"]["action_type"] == "send_email"

    res_hi = await handle_assistant_query(
        message="क्या 200 ब्रास-इनले बॉक्स की कीमत 450 रुपये सही है और क्या 15,000 में IEC लें?",
        language="hi",
        enquiry_context={
            "items": [
                {
                    "product_name": "Small Wooden Box",
                    "requested_variant": "Brass-Inlay (Photo 3)",
                    "quantity": 200,
                    "domestic_base_price_inr": 450.0,
                    "customization_cost_inr": 120.0,
                }
            ],
            "is_demo_scenario": True,
        },
        business_context={"has_gst": True, "has_iec": False, "monthly_capacity_units": 300},
    )
    assert "₹" in res_hi["reply"]
    assert "dgft.gov.in" in res_hi["reply"]


def test_packaging_flags_newspaper_and_jute():
    res = analyze_packaging("Newspaper and jute sacks")
    assert res.structured_data["is_inadequate"] is True
    assert "guarantees damage-free delivery" in res.disclaimer.lower()
