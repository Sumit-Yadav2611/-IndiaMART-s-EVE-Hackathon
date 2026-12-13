"""Unit tests for Export Costing math, Incoterms, Margin vs Markup, and non-fabrication."""

from app.schemas import CostCalculationRequest
from app.services.costing import calculate_export_costing


def test_brass_inlay_costing_and_pending_freight():
    # TEST 5: Missing freight/packaging/port inputs must NOT be fabricated
    req = CostCalculationRequest(
        product_name="Small Wooden Box (Brass-Inlay Photo 3)",
        quantity=200,
        incoterm="FOB",
        named_place="Nhava Sheva (JNPT)",
        domestic_base_cost_inr=450.0,
        customization_cost_inr=120.0,
        contingency_pct=5.0,
        desired_margin_pct=20.0,
        inr_per_usd=84.0,
    )
    res = calculate_export_costing(req)

    # Manufacturing = (450 + 120) * 200 = 114,000
    assert res["breakdown"]["base_manufacturing_inr"] == 90000.0
    assert res["breakdown"]["customization_inr"] == 24000.0
    assert res["breakdown"]["manufacturing_total_inr"] == 114000.0
    assert res["breakdown"]["international_freight_inr"] == 0.0
    assert res["has_pending_inputs"] is True
    assert res["status"] == "ESTIMATE_PENDING_INPUTS"
    pending_fields = {p["field"] for p in res["pending_inputs"]}
    assert "packaging_cost_inr" in pending_fields
    assert "port_handling_inr" in pending_fields


def test_fob_cif_and_margin_vs_markup_math():
    req = CostCalculationRequest(
        product_name="Wooden Tray",
        quantity=100,
        incoterm="CIF",
        named_place="Felixstowe Port, UK",
        domestic_base_cost_inr=750.0,
        customization_cost_inr=0.0,
        packaging_cost_inr=5000.0,
        inland_transport_inr=4000.0,
        documentation_inr=3000.0,
        port_handling_inr=3000.0,
        international_freight_inr=20000.0,
        insurance_inr=2000.0,
        banking_charges_inr=1000.0,
        contingency_pct=0.0,
        desired_margin_pct=20.0,
        inr_per_usd=80.0,
    )
    res = calculate_export_costing(req)

    # Mfg = 75,000; EXW = 80,000; FOB = 90,000; CIF = 112,000; + 1,000 banking = 113,000
    assert res["incoterm_estimates"]["exw_inr"] == 80000.0
    assert res["incoterm_estimates"]["fob_inr"] == 90000.0
    assert res["incoterm_estimates"]["cif_inr"] == 112000.0
    assert res["totals"]["total_applicable_cost_inr"] == 113000.0

    # Selling Price = 113,000 / (1 - 0.20) = 141,250 INR -> 1765.625 -> 1765.62 or 1765.63 USD
    assert res["totals"]["selling_price_inr"] == 141250.0
    assert res["totals"]["profit_inr"] == 28250.0
    assert res["totals"]["profit_margin_pct"] == 20.0
    assert res["totals"]["equivalent_markup_pct"] == 25.0
    assert res["totals"]["selling_price_usd"] == round(141250.0 / 80.0, 2)
    assert res["has_pending_inputs"] is False
