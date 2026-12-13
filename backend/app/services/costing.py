"""Deterministic, transparent Export Costing Engine (EXW, FCA, FOB, CFR, CIF, DAP, DDP)."""

from __future__ import annotations

from typing import Any, Dict, List

from app.schemas import CostCalculationRequest


INCOTERM_COMPONENTS = {
    "EXW": ["manufacturing", "packaging"],
    "FCA": ["manufacturing", "packaging", "inland_transport", "documentation"],
    "FOB": ["manufacturing", "packaging", "inland_transport", "documentation", "port_handling"],
    "CFR": ["manufacturing", "packaging", "inland_transport", "documentation", "port_handling", "international_freight"],
    "CIF": ["manufacturing", "packaging", "inland_transport", "documentation", "port_handling", "international_freight", "insurance"],
    "DAP": ["manufacturing", "packaging", "inland_transport", "documentation", "port_handling", "international_freight", "insurance"],
    "DDP": ["manufacturing", "packaging", "inland_transport", "documentation", "port_handling", "international_freight", "insurance"],
}


def calculate_export_costing(req: CostCalculationRequest) -> Dict[str, Any]:
    """Calculate export costing without fabricating missing logistics/bank/insurance inputs."""
    qty = req.quantity
    incoterm = req.incoterm.upper()
    required_for_incoterm = INCOTERM_COMPONENTS.get(incoterm, INCOTERM_COMPONENTS["FOB"])

    base_mfg_inr = round(req.domestic_base_cost_inr * qty, 2)
    customization_inr = round(req.customization_cost_inr * qty, 2)
    additional_prod_inr = round((req.additional_production_cost_inr + req.labour_cost_inr) * qty, 2)
    manufacturing_total = round(base_mfg_inr + customization_inr + additional_prod_inr, 2)

    optional_inputs = {
        "packaging": ("packaging_cost_inr", req.packaging_cost_inr, "Export-grade corrugated cartons, cushioning, moisture barrier & palletization"),
        "inland_transport": ("inland_transport_inr", req.inland_transport_inr, f"Domestic haulage to {req.named_place}"),
        "documentation": ("documentation_inr", req.documentation_inr, "Shipping bill, CHA clearance, Certificate of Origin, phytosanitary/fumigation if applicable"),
        "port_handling": ("port_handling_inr", req.port_handling_inr, "Terminal handling charges (THC), loading on board at port"),
        "international_freight": ("international_freight_inr", req.international_freight_inr, "Sea or air freight quote from freight forwarder"),
        "insurance": ("insurance_inr", req.insurance_inr, "Marine / cargo insurance premium"),
        "banking_charges": ("banking_charges_inr", req.banking_charges_inr, "Bank remittance / LC / FX conversion fees"),
    }

    pending_inputs: List[Dict[str, str]] = []
    values: Dict[str, float] = {"manufacturing": manufacturing_total}

    for key, (field_name, val, desc) in optional_inputs.items():
        if val is None:
            values[key] = 0.0
            if key in required_for_incoterm or key == "banking_charges":
                pending_inputs.append({
                    "field": field_name,
                    "label": key.replace("_", " ").title(),
                    "description": desc,
                    "status": "PENDING_USER_OR_FORWARDER_QUOTE",
                    "required_for_selected_incoterm": "Yes" if key in required_for_incoterm else "Optional / Finance",
                })
        else:
            values[key] = round(float(val), 2)

    if incoterm in {"DAP", "DDP"}:
        pending_inputs.append({
            "field": "destination_clearance_and_duties",
            "label": "Destination Haulage & Import Duties" if incoterm == "DDP" else "Destination Unloading / Local Haulage",
            "description": f"{incoterm} includes destination-side costs not yet quoted by an overseas customs broker.",
            "status": "PENDING_DESTINATION_QUOTE",
            "required_for_selected_incoterm": "Yes",
        })

    # Cumulative milestones (never double-counted)
    exw_base = round(values["manufacturing"] + values["packaging"], 2)
    fca_base = round(exw_base + values["inland_transport"] + values["documentation"], 2)
    fob_base = round(fca_base + values["port_handling"], 2)
    cfr_base = round(fob_base + values["international_freight"], 2)
    cif_base = round(cfr_base + values["insurance"], 2)

    milestone_map = {
        "EXW": exw_base,
        "FCA": fca_base,
        "FOB": fob_base,
        "CFR": cfr_base,
        "CIF": cif_base,
        "DAP": cif_base,
        "DDP": cif_base,
    }
    selected_base_cost = milestone_map[incoterm]

    contingency_inr = round(selected_base_cost * (req.contingency_pct / 100.0), 2)
    banking_inr = values["banking_charges"]
    total_applicable_cost_inr = round(selected_base_cost + contingency_inr + banking_inr, 2)

    margin_fraction = req.desired_margin_pct / 100.0
    selling_price_inr = round(total_applicable_cost_inr / (1.0 - margin_fraction), 2)
    profit_inr = round(selling_price_inr - total_applicable_cost_inr, 2)
    actual_margin_pct = round((profit_inr / selling_price_inr) * 100.0, 2) if selling_price_inr > 0 else 0.0
    markup_pct = round((profit_inr / total_applicable_cost_inr) * 100.0, 2) if total_applicable_cost_inr > 0 else 0.0

    selling_price_usd = round(selling_price_inr / req.inr_per_usd, 2)
    exw_usd = round(exw_base / req.inr_per_usd, 2)
    fob_usd = round(fob_base / req.inr_per_usd, 2)
    cif_usd = round(cif_base / req.inr_per_usd, 2)

    per_unit_cost_inr = round(total_applicable_cost_inr / qty, 2)
    per_unit_selling_inr = round(selling_price_inr / qty, 2)
    per_unit_selling_usd = round(selling_price_usd / qty, 2)

    has_pending = len(pending_inputs) > 0

    formulas = [
        {
            "name": "Manufacturing Cost",
            "formula": "Base Manufacturing + Customization + Additional Production/Labour",
            "calculation": f"₹{base_mfg_inr:,.2f} + ₹{customization_inr:,.2f} + ₹{additional_prod_inr:,.2f} = ₹{manufacturing_total:,.2f}",
        },
        {
            "name": "EXW Cost",
            "formula": "Manufacturing Cost + Export Packaging",
            "calculation": f"₹{manufacturing_total:,.2f} + ₹{values['packaging']:,.2f} = ₹{exw_base:,.2f}",
        },
        {
            "name": "FOB Cost",
            "formula": "EXW + Inland Transport + Documentation + Port Handling",
            "calculation": f"₹{exw_base:,.2f} + ₹{values['inland_transport']:,.2f} + ₹{values['documentation']:,.2f} + ₹{values['port_handling']:,.2f} = ₹{fob_base:,.2f}",
        },
        {
            "name": "CIF Cost",
            "formula": "FOB + International Freight + Insurance",
            "calculation": f"₹{fob_base:,.2f} + ₹{values['international_freight']:,.2f} + ₹{values['insurance']:,.2f} = ₹{cif_base:,.2f}",
        },
        {
            "name": f"Total Applicable Cost ({incoterm})",
            "formula": f"{incoterm} Base + Contingency ({req.contingency_pct}%) + Banking Charges",
            "calculation": f"₹{selected_base_cost:,.2f} + ₹{contingency_inr:,.2f} + ₹{banking_inr:,.2f} = ₹{total_applicable_cost_inr:,.2f}",
        },
        {
            "name": "Selling Price (Profit Margin Formula)",
            "formula": "Total Applicable Cost / (1 - Desired Profit Margin)",
            "calculation": f"₹{total_applicable_cost_inr:,.2f} / (1 - {margin_fraction:.4f}) = ₹{selling_price_inr:,.2f}",
        },
        {
            "name": "USD Quotation",
            "formula": "INR Selling Price / INR per USD",
            "calculation": f"₹{selling_price_inr:,.2f} / {req.inr_per_usd:.2f} = ${selling_price_usd:,.2f} (${per_unit_selling_usd:,.2f}/unit)",
        },
    ]

    assumptions = [
        f"Exchange rate used: ₹{req.inr_per_usd:.2f}/USD ({req.exchange_rate_source}).",
        f"Incoterm selected: {incoterm} — Named Place: {req.named_place}.",
        f"Desired profit margin is {req.desired_margin_pct:.1f}% on selling price (equivalent to {markup_pct:.2f}% markup on cost).",
        "Profit Margin = (Selling Price - Cost) / Selling Price; Markup = (Selling Price - Cost) / Cost.",
    ]
    if has_pending:
        assumptions.append(
            f"IMPORTANT: {len(pending_inputs)} cost input(s) are still pending actual quotes (counted as ₹0 in totals above). Do NOT send this as a binding final quotation until forwarder/bank inputs are entered."
        )

    return {
        "product_name": req.product_name,
        "quantity": qty,
        "incoterm": incoterm,
        "named_place": req.named_place,
        "inr_per_usd": req.inr_per_usd,
        "exchange_rate_source": req.exchange_rate_source,
        "status": "ESTIMATE_PENDING_INPUTS" if has_pending else "CALCULATED_FROM_USER_INPUTS",
        "has_pending_inputs": has_pending,
        "pending_inputs": pending_inputs,
        "breakdown": {
            "base_manufacturing_inr": base_mfg_inr,
            "customization_inr": customization_inr,
            "additional_production_inr": additional_prod_inr,
            "manufacturing_total_inr": manufacturing_total,
            "packaging_inr": values["packaging"],
            "inland_transport_inr": values["inland_transport"],
            "documentation_inr": values["documentation"],
            "port_handling_inr": values["port_handling"],
            "international_freight_inr": values["international_freight"],
            "insurance_inr": values["insurance"],
            "contingency_inr": contingency_inr,
            "banking_charges_inr": banking_inr,
        },
        "incoterm_estimates": {
            "exw_inr": exw_base,
            "exw_usd": exw_usd,
            "fca_inr": fca_base,
            "fob_inr": fob_base,
            "fob_usd": fob_usd,
            "cfr_inr": cfr_base,
            "cif_inr": cif_base,
            "cif_usd": cif_usd,
        },
        "totals": {
            "selected_base_cost_inr": selected_base_cost,
            "total_applicable_cost_inr": total_applicable_cost_inr,
            "selling_price_inr": selling_price_inr,
            "selling_price_usd": selling_price_usd,
            "profit_inr": profit_inr,
            "profit_margin_pct": actual_margin_pct,
            "equivalent_markup_pct": markup_pct,
            "per_unit_cost_inr": per_unit_cost_inr,
            "per_unit_selling_inr": per_unit_selling_inr,
            "per_unit_selling_usd": per_unit_selling_usd,
        },
        "formulas": formulas,
        "margin_vs_markup_explanation": {
            "en": (
                f"Profit Margin ({actual_margin_pct:.1f}%) is profit as a percentage of Selling Price "
                f"(₹{profit_inr:,.2f} / ₹{selling_price_inr:,.2f}). Markup ({markup_pct:.1f}%) is profit as a percentage of Cost "
                f"(₹{profit_inr:,.2f} / ₹{total_applicable_cost_inr:,.2f}). Using Cost × 1.20 gives a 16.67% margin, NOT 20%!"
            ),
            "hi": (
                f"प्रॉफिट मार्जिन ({actual_margin_pct:.1f}%) बिक्री मूल्य (Selling Price) का हिस्सा होता है, जबकि मार्कअप ({markup_pct:.1f}%) लागत (Cost) पर जोड़ा जाता है। "
                f"20% मार्जिन पाने के लिए लागत को (1 - 0.20 = 0.80) से भाग देना होता है, सिर्फ 1.20 से गुणा करने पर केवल 16.67% मार्जिन मिलता है।"
            ),
        },
        "assumptions": assumptions,
    }
