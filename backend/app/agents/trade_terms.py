"""Agent 4: Trade Terms Expert (Incoterms 2020)."""

from __future__ import annotations

from typing import Any, Dict, List

from app.agents.base import AgentResult, AgentSkill, AgentSpec, ConfidenceLabel, FactItem


TRADE_TERMS_SPEC = AgentSpec(
    name="Trade Terms Expert",
    role="Explain Incoterms 2020 (EXW, FCA, FOB, CFR, CIF, DAP, DDP) clearly in English and Hindi with named-place rules.",
    instructions=(
        "Reference ICC Incoterms 2020, always require a specific Named Place or Port, and clarify that FOB/CFR/CIF "
        "apply only to sea and inland waterway transport — not air freight or containerized inland ICD handovers (where FCA/CPT/CIP fit better)."
    ),
    skills=[
        AgentSkill(
            name="incoterms-2020-advisory",
            description="Beginner-friendly Incoterms 2020 breakdown",
            instructions="Explain seller vs buyer responsibilities, cost split, risk transfer, and suitability.",
        )
    ],
)

INCOTERMS_2020: Dict[str, Dict[str, Any]] = {
    "EXW": {
        "code": "EXW",
        "full_name": "Ex Works",
        "edition": "Incoterms 2020 (ICC)",
        "transport_mode": "Any mode of transport",
        "named_place_example": "EXW Seller's Workshop, Saharanpur, India",
        "simple_meaning_en": "You make the packed goods ready at your Saharanpur workshop; the buyer arranges pickup, export customs, and all shipping.",
        "simple_meaning_hi": "आप अपने सहारनपुर वर्कशॉप पर माल पैक करके तैयार रखते हैं; वहां से उठाने, कस्टम और आगे भेजने की सारी जिम्मेदारी खरीदार की होती है।",
        "seller_responsibilities": ["Manufacture and export-pack the goods", "Provide commercial invoice and packing list", "Make goods available at workshop"],
        "buyer_responsibilities": ["Load goods onto pickup vehicle", "Handle Indian export customs clearance (or authorize agent)", "Pay all inland, port, sea/air freight, insurance, and import duties"],
        "cost_implication": "Lowest quoted price from seller; buyer pays all transport & customs.",
        "risk_transfer": "Transfers to buyer as soon as goods are placed at buyer's disposal at seller's premises.",
        "when_appropriate": "Useful when buyer has a strong logistics partner in India; note that for export customs compliance, Indian sellers often still need to assist with Shipping Bill, making FCA safer.",
    },
    "FCA": {
        "code": "FCA",
        "full_name": "Free Carrier",
        "edition": "Incoterms 2020 (ICC)",
        "transport_mode": "Any mode (Ideal for Air freight & Containerized ICD handover)",
        "named_place_example": "FCA ICD Dadri / Tughlakabad, India (or FCA IGI Airport Delhi)",
        "simple_meaning_en": "You clear export customs and hand over goods to the buyer's nominated carrier at an agreed inland depot (ICD) or airport.",
        "simple_meaning_hi": "आप एक्सपोर्ट कस्टम क्लियर करके दिल्ली/दादरी ICD या एयरपोर्ट पर खरीदार के ट्रांसपोर्टर को माल सौंप देते हैं।",
        "seller_responsibilities": ["Export packaging", "Indian export customs clearance", "Inland transport & handover to buyer's carrier at named place"],
        "buyer_responsibilities": ["Nominate main carrier", "Pay main sea/air freight, insurance, and destination import clearance"],
        "cost_implication": "Includes product + export packing + inland transport + Indian customs.",
        "risk_transfer": "Transfers as soon as goods are loaded onto buyer's carrier (or handed over at terminal) at the Named Place.",
        "when_appropriate": "Recommended by ICC for containerized sea shipments from inland cities like Saharanpur (via ICD) or air cargo, instead of misusing FOB.",
    },
    "FOB": {
        "code": "FOB",
        "full_name": "Free On Board",
        "edition": "Incoterms 2020 (ICC)",
        "transport_mode": "Sea and Inland Waterway ONLY (Not for Air freight)",
        "named_place_example": "FOB Nhava Sheva (JNPT) Port, India",
        "simple_meaning_en": "You clear export customs and pay to load the goods onto the ship at the named Indian sea port.",
        "simple_meaning_hi": "आप एक्सपोर्ट कस्टम क्लियर करके नामित भारतीय बंदरगाह (जैसे JNPT/मुंद्रा) पर जहाज़ में माल लोड होने तक का खर्च और जोखिम उठाते हैं।",
        "seller_responsibilities": ["Export packaging", "Inland transport to port", "Export customs clearance", "Port handling & loading onto vessel"],
        "buyer_responsibilities": ["Book sea vessel & pay ocean freight", "Cargo insurance (if desired)", "Destination port unloading & import customs"],
        "cost_implication": "Includes manufacturing + packing + inland freight + export customs + port THC.",
        "risk_transfer": "Transfers when goods are placed on board the vessel at the named port of shipment.",
        "when_appropriate": "Common for conventional sea shipments; however, for sealed containers handed over at an inland ICD before the ship, FCA is technically cleaner.",
    },
    "CFR": {
        "code": "CFR",
        "full_name": "Cost and Freight",
        "edition": "Incoterms 2020 (ICC)",
        "transport_mode": "Sea and Inland Waterway ONLY",
        "named_place_example": "CFR Felixstowe Port, UK (named port of destination)",
        "simple_meaning_en": "Same risk transfer as FOB (at Indian port loading), PLUS you pay the sea freight to the buyer's destination port (without insurance).",
        "simple_meaning_hi": "जोखिम भारत के बंदरगाह पर जहाज़ में चढ़ते ही खरीदार का हो जाता है, लेकिन समुद्री जहाज़ का किराया (बिना बीमा) आप चुकाते हैं।",
        "seller_responsibilities": ["Everything under FOB", "Contract & pay ocean freight to named destination port"],
        "buyer_responsibilities": ["Cargo insurance (risk is buyer's during ocean voyage!)", "Destination port charges & import duties"],
        "cost_implication": "FOB + International Sea Freight.",
        "risk_transfer": "Transfers at the INDIAN port of loading (not destination!), even though seller pays freight.",
        "when_appropriate": "Only when seller has reliable sea freight rates; buyer must understand they carry transit risk.",
    },
    "CIF": {
        "code": "CIF",
        "full_name": "Cost, Insurance and Freight",
        "edition": "Incoterms 2020 (ICC)",
        "transport_mode": "Sea and Inland Waterway ONLY (Use CIP for Air/Multimodal)",
        "named_place_example": "CIF Hamburg Port, Germany (named port of destination)",
        "simple_meaning_en": "You pay product, export clearance, sea freight, AND minimum cargo insurance up to the buyer's destination port.",
        "simple_meaning_hi": "आप भारतीय बंदरगाह तक का खर्च, समुद्री किराया और बुनियादी कार्गो बीमा (Insurance) सब शामिल करके कोटेशन देते हैं।",
        "seller_responsibilities": ["Everything under CFR", "Procure minimum marine insurance (Clause C unless agreed otherwise) in buyer's favor"],
        "buyer_responsibilities": ["Destination terminal unloading, customs clearance, import duties, local delivery"],
        "cost_implication": "FOB + Ocean Freight + Marine Insurance.",
        "risk_transfer": "Transfers on board vessel at Indian port of loading, though seller pays freight & insurance to destination port.",
        "when_appropriate": "Popular for sea buyers wanting landed-port pricing; NOT suitable for air shipments or for beginners without confirmed forwarder & insurance quotes.",
    },
    "DAP": {
        "code": "DAP",
        "full_name": "Delivered at Place",
        "edition": "Incoterms 2020 (ICC)",
        "transport_mode": "Any mode of transport",
        "named_place_example": "DAP Buyer's Warehouse, [City, Country]",
        "simple_meaning_en": "You arrange and bear risk all the way to the buyer's overseas address, ready for unloading (buyer still pays import duties).",
        "simple_meaning_hi": "आप खरीदार के देश के पते तक माल पहुंचाने का पूरा खर्च और रास्ते का जोखिम उठाते हैं, लेकिन आयात कर (Import Duty) खरीदार भरता है।",
        "seller_responsibilities": ["All transport, freight, export clearance up to named overseas destination (unloading excluded)"],
        "buyer_responsibilities": ["Unloading at destination", "Destination import customs clearance & duties/taxes"],
        "cost_implication": "Includes international freight + overseas inland delivery.",
        "risk_transfer": "Transfers only when goods arrive at the named overseas place ready for unloading.",
        "when_appropriate": "Generally NOT recommended for a first-time artisan exporter due to high overseas logistics & transit risk.",
    },
    "DDP": {
        "code": "DDP",
        "full_name": "Delivered Duty Paid",
        "edition": "Incoterms 2020 (ICC)",
        "transport_mode": "Any mode of transport",
        "named_place_example": "DDP Buyer's Store, [City, Country]",
        "simple_meaning_en": "Maximum seller responsibility: you pay everything including destination country import duties and customs clearance.",
        "simple_meaning_hi": "सबसे ज्यादा जिम्मेदारी विक्रेता की — माल भेजने से लेकर खरीदार के देश में कस्टम ड्यूटी और टैक्स भरकर दरवाजे तक पहुंचाने का पूरा जोखिम आपका।",
        "seller_responsibilities": ["Everything in DAP PLUS destination import clearance, import duties, VAT/GST in buyer's country"],
        "buyer_responsibilities": ["Unloading at destination"],
        "cost_implication": "Highest cost and unpredictable foreign tax/compliance exposure.",
        "risk_transfer": "Transfers at buyer's named overseas place after import clearance.",
        "when_appropriate": "STRONGLY discouraged for first-time exporters unless working with a specialized DDP logistics partner and verified foreign tax registration.",
    },
}


def explain_trade_terms(term: str | None = None, transport_mode: str = "unspecified") -> AgentResult:
    selected_key = (term or "").strip().upper()
    if selected_key and selected_key in INCOTERMS_2020:
        terms_to_return = [INCOTERMS_2020[selected_key]]
    else:
        terms_to_return = list(INCOTERMS_2020.values())

    risk_flags = []
    if selected_key in {"DAP", "DDP"}:
        risk_flags.append({
            "category": "Trade Terms",
            "severity": "HIGH",
            "title": f"{selected_key} carries heavy overseas risk for a first-time exporter",
            "detail": f"Under {selected_key}, seller bears transit risk into the buyer's country (and import duties under DDP). Beginners should prefer FCA or FOB with confirmed port/ICD.",
        })
    if selected_key in {"FOB", "CFR", "CIF"}:
        risk_flags.append({
            "category": "Trade Terms",
            "severity": "INFO",
            "title": f"{selected_key} is for Sea/Inland Waterway transport only (Incoterms 2020)",
            "detail": "If shipping by air or handing over containerized cargo at an inland ICD (e.g., ICD Dadri/Tughlakabad), FCA/CPT/CIP is more accurate than FOB/CIF.",
        })

    facts = [
        FactItem("Incoterms Edition", "ICC Incoterms 2020", ConfidenceLabel.CONFIRMED),
        FactItem("Rule Reminder", "Every Incoterm MUST specify a Named Place or Port", ConfidenceLabel.CONFIRMED),
    ]

    summary_en = (
        f"Incoterm 2020 guidance ({selected_key if selected_key in INCOTERMS_2020 else 'All 7 Rules'}). "
        "Remember: FOB and CIF apply only to sea/inland waterway shipments; for first-time inland manufacturers using containers or air freight, FCA or FOB (with named Indian ICD/port) keeps risk bounded inside India."
    )
    summary_hi = (
        "Incoterms 2020 के नियम यह तय करते हैं कि माल का खर्च और रास्ते का जोखिम किस बिंदु पर विक्रेता से खरीदार को ट्रांसफर होगा। "
        "पहली बार निर्यात करने वालों के लिए FCA (नजदीकी ICD/एयरपोर्ट) या FOB (नामित भारतीय बंदरगाह) अधिक सुरक्षित विकल्प हैं। हर नियम के साथ जगह/पोर्ट का नाम लिखना जरूरी है।"
    )

    return AgentResult(
        agent_name=TRADE_TERMS_SPEC.name,
        summary_en=summary_en,
        summary_hi=summary_hi,
        risk_flags=risk_flags,
        facts=facts,
        recommendations=[
            {"action": "Confirm shipment mode (Sea FCL/LCL vs Air) and Named Place before quoting", "reason": "FOB/CIF cannot legally apply to air cargo; FCA/CIP apply instead."},
            {"action": "Avoid DDP for your first international order", "reason": "Prevents foreign customs duty & tax surprises."},
        ],
        structured_data={"terms": terms_to_return, "selected_term": selected_key or "ALL"},
    )
