"""Agent 7: Packaging and Logistics Agent."""

from __future__ import annotations

from typing import Any, Dict, List

from app.agents.base import AgentResult, AgentSkill, AgentSpec, ConfidenceLabel, FactItem


PACKAGING_SPEC = AgentSpec(
    name="Packaging and Logistics Agent",
    role="Assess domestic packaging risks (newspaper & jute sacks) and recommend multi-layer export packaging and ISPM-15 checks.",
    instructions=(
        "Clearly explain why newspaper and jute sacks fail international transit. "
        "Never claim any packaging method guarantees damage-free delivery; instruct users to confirm final carton/pallet specs with their logistics provider."
    ),
    skills=[
        AgentSkill(
            name="export-packaging-advisory",
            description="Handicraft moisture, impact, and ISPM-15 packaging assessment",
            instructions="Recommend inner wrap, cushioning, moisture control, master cartons, and wood-pallet compliance questions.",
        )
    ],
)


def analyze_packaging(
    current_method: str = "Newspaper and jute sacks",
    products_summary: str = "200 brass-inlay wooden boxes, 150 wooden trays, 50 carved wall panels",
    shipping_mode: str = "Unspecified (Sea or Air)",
) -> AgentResult:
    is_inadequate = any(w in current_method.lower() for w in ["newspaper", "jute", "sack", "gunny", "none"])

    identified_risks = [
        {
            "risk": "Moisture, Condensation & Mold ('Container Rain')",
            "detail": "Jute sacks and newspaper absorb humidity during sea voyages or port storage, risking wood warping, swelling, fungal spots, and brass-inlay tarnishing.",
        },
        {
            "risk": "Impact, Crushing & Corner Chipping",
            "detail": "Jute sacks offer zero rigid stacking strength; stacked export pallets/containers will crush wooden boxes and fracture delicate carved wall panels.",
        },
        {
            "risk": "Newspaper Ink Transfer & Abrasion",
            "detail": "Newspaper ink smudges onto oiled/polished sheesham wood and scratches brass inlay surfaces under transit vibration.",
        },
        {
            "risk": "Customs Inspection & Phytosanitary Rejection",
            "detail": "Loose jute/unmarked sacks complicate customs inspection and fail clean commercial packing-list carton numbering.",
        },
    ]

    recommended_layers = [
        {
            "layer": "1. Primary Surface Wrap",
            "material": "Acid-free tissue / butter paper + VCI anti-tarnish paper (for brass-inlay boxes)",
            "purpose": "Prevents ink stains, surface scratches, and brass oxidation.",
        },
        {
            "layer": "2. Cushioning & Corner Protection",
            "material": "EPE foam sheets, double-layer bubble wrap, and rigid L-shaped edge/corner protectors (especially for 50 carved wall panels)",
            "purpose": "Absorbs shock and protects carved edges from impact.",
        },
        {
            "layer": "3. Moisture Protection",
            "material": "Individual poly sleeves + food-safe/non-staining Silica Gel desiccant sachets + outer poly liner inside master carton",
            "purpose": "Reduces humidity damage during ocean or air transit.",
        },
        {
            "layer": "4. Inner & Master Export Cartons",
            "material": "3-ply/5-ply inner boxes inside heavy-duty 5-ply or 7-ply double-wall corrugated export cartons with H-taped seams & nylon strapping",
            "purpose": "Supports vertical stacking and clean carton numbering matching Packing List.",
        },
        {
            "layer": "5. Palletization / Crating (If Sea LCL/FCL)",
            "material": "Fumigated / Heat-Treated (ISPM-15 stamped) wooden pallets or plywood/engineered-wood crates",
            "purpose": "Enables forklift handling without dropping individual cartons.",
        },
    ]

    compliance_questions = [
        "If using solid-wood pallets or wooden crates, are they ISPM-15 heat-treated (HT) and stamped by an accredited agency?",
        "Are master cartons clearly labeled with Exporter/Buyer marks, Carton No. (e.g., 1 of 45), Gross/Net Weight, Dimensions, and 'FRAGILE / KEEP DRY' symbols?",
        "Has your freight forwarder confirmed maximum carton weight/dimension limits and whether sea LCL consolidation requires extra crating?",
    ]

    risk_flags = []
    if is_inadequate:
        risk_flags.append({
            "category": "Packaging",
            "severity": "CRITICAL",
            "title": f"Current packaging ('{current_method}') is unsuitable for international export",
            "detail": "Newspaper and jute sacks expose sheesham wood & brass inlay to moisture, crushing, ink staining, and rejection. Upgrade to multi-layer corrugated export cartons with moisture control.",
        })

    disclaimer = (
        "Important: No packaging method guarantees damage-free delivery. Actual box ply, cushioning density, "
        "desiccant quantity, palletization, and ISPM-15 specs must be confirmed with your freight forwarder / packaging supplier."
    )

    facts = [
        FactItem("Current Workshop Packaging", current_method, ConfidenceLabel.USER_PROVIDED),
        FactItem("Products Covered", products_summary, ConfidenceLabel.USER_PROVIDED),
        FactItem("Shipping Mode", shipping_mode, ConfidenceLabel.MISSING if "unspecified" in shipping_mode.lower() else ConfidenceLabel.USER_PROVIDED),
    ]

    summary_en = (
        f"Packaging Assessment: '{current_method}' is NOT safe for international shipping. "
        "Switch to multi-layer export packaging (anti-tarnish/acid-free wrap + EPE foam/corner guards + silica gel moisture barrier + 5/7-ply master cartons + ISPM-15 pallets if applicable). "
        "Confirm final specs and cost with your freight forwarder before quoting."
    )
    summary_hi = (
        f"पैकेजिंग सलाह: '{current_method}' (अखबार और जूट की बोरी) अंतरराष्ट्रीय शिपिंग के लिए सुरक्षित नहीं है — इससे नमी, फफूंदी, टूट-फूट और ब्रास खराब होने का खतरा रहता है। "
        "एक्सपोर्ट के लिए एसिड-फ्री पेपर, बबल/EPE फोम, सिलिका जेल (नमी रोकने के लिए) और मजबूत 5-प्लाई/7-प्लाई कार्टन बॉक्स का उपयोग करें। अंतिम पैकिंग मानक अपने लॉजिस्टिक्स पार्टनर से कन्फर्म करें।"
    )

    return AgentResult(
        agent_name=PACKAGING_SPEC.name,
        summary_en=summary_en,
        summary_hi=summary_hi,
        risk_flags=risk_flags,
        facts=facts,
        recommendations=[
            {"action": "Get sample export carton & foam quote for 200 boxes, 150 trays, 50 panels", "reason": "Adds exact packaging cost into your Export Cost Calculator."},
            {"action": "Confirm ISPM-15 treatment if using wooden pallets/crates", "reason": "Prevents destination port quarantine hold."},
        ],
        missing_info=["Carton dimensions/weights and whether shipping by Sea (LCL/FCL) or Air"],
        structured_data={
            "current_method": current_method,
            "is_inadequate": is_inadequate,
            "identified_risks": identified_risks,
            "recommended_layers": recommended_layers,
            "carton_pallet_plan": (
                "Pack brass-inlay boxes individually in inner sleeves inside partitioned 5-ply cartons (max ~15-18 kg/carton for safe handling); "
                "pack carved wall panels vertically with rigid foam edge guards in reinforced 7-ply cartons or engineered crates."
            ),
            "compliance_questions": compliance_questions,
            "disclaimer": disclaimer,
        },
        disclaimer=disclaimer,
    )
