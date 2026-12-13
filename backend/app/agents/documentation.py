"""Agent 5: Export Documentation Agent."""

from __future__ import annotations

from typing import Any, Dict, List

from app.agents.base import AgentResult, AgentSkill, AgentSpec, ConfidenceLabel, FactItem


DOCUMENTATION_SPEC = AgentSpec(
    name="Export Documentation Agent",
    role="Guide first-time exporters through IEC, GST, customs docs, official portals, scam warnings, and product/destination checks without fabricating rules.",
    instructions=(
        "Prefer official Indian portals (DGFT, ICEGATE, CBIC, EPCH). Never invent certificate rules. "
        "Flag the ₹15,000 '24-hour IEC' scam warning. If destination country is missing, ask for it explicitly. "
        "For wooden handicrafts (Sheesham wood), flag timber species, CITES/Vriksh, phytosanitary, and ISPM-15 verification needs."
    ),
    skills=[
        AgentSkill(
            name="indian-export-compliance",
            description="DGFT IEC, ICEGATE Shipping Bill, GST LUT, and Handicraft Timber Checks",
            instructions="Produce personalized checklist with issuing authority and official verification URLs.",
        )
    ],
)


def build_documentation_checklist(
    has_gst: bool = True,
    has_iec: bool = False,
    destination_country: str = "Unspecified",
    product_category: str = "Sheesham wood handicrafts (with brass inlay)",
    suspicious_iec_offer_detected: bool = True,
) -> AgentResult:
    dest_missing = not destination_country or destination_country.strip().lower() in {"unspecified", "unknown", ""}
    risk_flags: List[Dict[str, str]] = []
    missing_info: List[str] = []

    if not has_iec:
        risk_flags.append({
            "category": "Compliance / IEC",
            "severity": "CRITICAL",
            "title": "Importer Exporter Code (IEC) is missing — mandatory before exporting",
            "detail": (
                "Your business has GST registration but does NOT yet have an IEC. "
                "You must apply for an IEC online through the official DGFT portal (dgft.gov.in) using your PAN, bank details, and business address."
            ),
        })

    if suspicious_iec_offer_detected:
        risk_flags.append({
            "category": "Scam / Cybersecurity Alert",
            "severity": "CRITICAL",
            "title": "Suspicious ₹15,000 '24-Hour IEC & Export License' website detected!",
            "detail": (
                "Do NOT pay ₹15,000 to third-party websites promising instant export licenses. "
                "The official DGFT IEC government application fee is ₹500 on https://www.dgft.gov.in (verify current fee directly on DGFT). "
                "There is no generic '24-hour export license' bundle sold privately."
            ),
        })

    if dest_missing:
        missing_info.append("Destination country (required to verify import regulations, tariffs, and timber/fumigation rules)")
        risk_flags.append({
            "category": "Destination Compliance",
            "severity": "HIGH",
            "title": "Destination country not yet specified — cannot confirm country-specific certificates",
            "detail": (
                "I cannot confirm destination-country import or certificate requirements from an authoritative source without knowing the destination country. "
                "Please ask the buyer for their country and port/city before finalizing compliance."
            ),
        })

    if "wood" in product_category.lower() or "sheesham" in product_category.lower():
        risk_flags.append({
            "category": "Timber & Product Compliance",
            "severity": "HIGH",
            "title": "Wooden Handicrafts (Sheesham / Dalbergia sissoo): Official Timber & Phytosanitary Checks Required",
            "detail": (
                "Sheesham (Dalbergia sissoo) and wooden handicrafts may require verification of: "
                "(1) current CITES / DGFT timber export rules and VRIKSH / EPCH documentation where applicable, "
                "(2) Phytosanitary Certificate or heat/fumigation treatment depending on destination country, and "
                "(3) ISPM-15 compliance if shipping on solid-wood pallets or crates. Confirm exact rules via DGFT, EPCH, and Plant Quarantine (PQMS) / destination customs."
            ),
        })

    checklist: List[Dict[str, str]] = [
        {
            "name": "Importer Exporter Code (IEC)",
            "category": "Pre-Export Registration",
            "purpose": "Mandatory 10-digit code required by Indian Customs (ICEGATE) for any commercial export.",
            "requirement_level": "Mandatory (Before Export)",
            "issuing_authority": "DGFT (Directorate General of Foreign Trade)",
            "when_needed": "Before signing final export contract / filing Shipping Bill",
            "verification_source": "https://www.dgft.gov.in (Official portal; gov fee ₹500 — ignore ₹15,000 scam sites)",
            "status": "Completed" if has_iec else "Blocked",
        },
        {
            "name": "GST Registration & Letter of Undertaking (LUT) / Export Invoice",
            "category": "Tax & Pre-Export Registration",
            "purpose": "Enables zero-rated export without paying upfront IGST (via LUT on GST portal) or claiming refund.",
            "requirement_level": "Required for GST-registered exporters",
            "issuing_authority": "GSTN / CBIC",
            "when_needed": "Before issuing export tax invoice",
            "verification_source": "https://www.gst.gov.in & https://www.cbic.gov.in",
            "status": "In Progress" if has_gst else "Not Started",
        },
        {
            "name": "AD Code Registration at Port / ICD",
            "category": "Banking & Customs",
            "purpose": "Links your bank's Authorized Dealer (AD) Code with the port customs system on ICEGATE so Shipping Bills can be filed and export proceeds tracked.",
            "requirement_level": "Mandatory (At Dispatch Port)",
            "issuing_authority": "Your Bank + ICEGATE Customs",
            "when_needed": "Before first Shipping Bill at the chosen port/ICD",
            "verification_source": "https://www.icegate.gov.in & your commercial bank branch",
            "status": "Not Started",
        },
        {
            "name": "RCMC (Registration-Cum-Membership Certificate) — EPCH",
            "category": "Export Promotion Council",
            "purpose": "Identifies handicrafts exporters with the Export Promotion Council for Handicrafts (useful for export schemes/benefits).",
            "requirement_level": "Potentially Required / Recommended for Handicrafts",
            "issuing_authority": "EPCH (via DGFT e-RCMC)",
            "when_needed": "If availing export benefits or trade facilitation",
            "verification_source": "https://www.epch.in & https://www.dgft.gov.in",
            "status": "Not Started",
        },
        {
            "name": "Commercial Invoice & Packing List",
            "category": "Shipment Commercial Docs",
            "purpose": "States item description, brass-inlay variant, HS code, unit price, total value, Incoterm, net/gross weights, and carton count.",
            "requirement_level": "Mandatory (Every Shipment)",
            "issuing_authority": "Exporter (Your Business)",
            "when_needed": "At dispatch & customs clearance",
            "verification_source": "https://www.icegate.gov.in & CHA review",
            "status": "Not Started",
        },
        {
            "name": "Shipping Bill",
            "category": "Customs Clearance",
            "purpose": "Primary Indian customs export declaration filed electronically on ICEGATE (usually through your CHA).",
            "requirement_level": "Mandatory (Every Formal Export)",
            "issuing_authority": "Indian Customs (ICEGATE) via CHA",
            "when_needed": "Prior to loading / port gate-in",
            "verification_source": "https://www.icegate.gov.in",
            "status": "Not Started",
        },
        {
            "name": "Bill of Lading (Sea) / Airway Bill (Air)",
            "category": "Transport Document",
            "purpose": "Carrier receipt and title/transport contract for the international shipment.",
            "requirement_level": "Mandatory (Depending on Sea/Air mode)",
            "issuing_authority": "Shipping Line / Airline / Freight Forwarder",
            "when_needed": "Upon handover/loading on vessel or aircraft",
            "verification_source": "Freight Forwarder / Carrier",
            "status": "Not Started",
        },
        {
            "name": "Certificate of Origin (CoO — Non-Preferential / Preferential)",
            "category": "Origin Verification",
            "purpose": "Certifies goods were manufactured in India; needed if buyer or destination customs requests proof of origin.",
            "requirement_level": "Potentially Required (Verify with Buyer / Destination)",
            "issuing_authority": "DGFT Common Digital Platform (e-CoO) / Authorized Chambers",
            "when_needed": "Before shipment arrival at destination",
            "verification_source": "https://coo.dgft.gov.in",
            "status": "Needs Verification" if dest_missing else "Not Started",
        },
        {
            "name": "Timber Species / Phytosanitary / ISPM-15 Wood Packaging Verification",
            "category": "Product-Specific & Destination Compliance",
            "purpose": (
                "Investigates Sheesham (Dalbergia sissoo) export rules (CITES/Vriksh if applicable), "
                "phytosanitary checks, and ISPM-15 heat-treatment/fumigation for wooden pallets or crates."
            ),
            "requirement_level": "Requires Official Verification (Destination & Product Dependent)",
            "issuing_authority": "Plant Quarantine (PQMS) / EPCH / Wildlife Crime Control / Accredited Treatment Agencies",
            "when_needed": "Before production completion & packing",
            "verification_source": "https://pqms.cag.gov.in (or https://pqms.dacnet.nic.in), https://www.epch.in, & destination customs",
            "status": "Needs Verification",
        },
        {
            "name": "e-BRC / Bank Realization & Payment Documentation",
            "category": "Banking & FEMA Compliance",
            "purpose": "Proves foreign exchange export proceeds were received through banking channels under RBI/FEMA rules.",
            "requirement_level": "Mandatory (Post-Shipment)",
            "issuing_authority": "Exporter's Authorized Dealer (AD) Bank / DGFT",
            "when_needed": "Upon receipt of export payment",
            "verification_source": "Your AD Bank & https://www.dgft.gov.in",
            "status": "Not Started",
        },
    ]

    facts = [
        FactItem("GST Registered", "Yes" if has_gst else "No", ConfidenceLabel.USER_PROVIDED),
        FactItem("IEC Status", "Active" if has_iec else "Missing — Apply on dgft.gov.in", ConfidenceLabel.USER_PROVIDED),
        FactItem("Destination Country", destination_country if not dest_missing else "Missing", ConfidenceLabel.MISSING if dest_missing else ConfidenceLabel.USER_PROVIDED),
        FactItem("Sheesham Timber & Phytosanitary Check", "Requires official verification for destination & species", ConfidenceLabel.NEEDS_OFFICIAL_VERIFICATION),
    ]

    summary_en = (
        "Documentation & Compliance Plan: "
        + ("CRITICAL ALERT: Do NOT pay ₹15,000 for a '24-hour IEC'. Apply officially at dgft.gov.in (government fee ₹500). " if suspicious_iec_offer_detected else "")
        + ("Destination country is not yet specified — we cannot confirm destination-specific certificates until the buyer confirms their country. " if dest_missing else f"Target destination: {destination_country}. ")
        + "For Sheesham wood handicrafts, confirm timber species/CITES/Vriksh status and ISPM-15 packaging treatment via DGFT, EPCH, and a licensed CHA before shipping."
    )
    summary_hi = (
        "दस्तावेज़ और नियम जांच: "
        + ("सावधान! ₹15,000 में 24 घंटे में IEC देने वाली वेबसाइट फर्जी/अवैध दलाल हो सकती है। आधिकारिक IEC केवल dgft.gov.in पर ₹500 सरकारी फीस से बनता है। " if suspicious_iec_offer_detected else "")
        + ("खरीदार का देश अभी पता नहीं है, इसलिए हम वहां के सर्टिफिकेट नियमों की पुष्टि अभी नहीं कर सकते — पहले देश पूछें। " if dest_missing else f"लक्ष्य देश: {destination_country}। ")
        + "शीशम की लकड़ी के उत्पादों के लिए शिपिंग से पहले EPCH, DGFT और कस्टम ब्रोकर (CHA) से लकड़ी व फाइटोसैनिटरी/ISPM-15 नियमों की जांच जरूर करवाएं।"
    )

    return AgentResult(
        agent_name=DOCUMENTATION_SPEC.name,
        summary_en=summary_en,
        summary_hi=summary_hi,
        risk_flags=risk_flags,
        facts=facts,
        recommendations=[
            {"action": "Apply for IEC directly on https://www.dgft.gov.in (₹500 gov fee)", "reason": "Avoids the ₹15,000 middleman scam and satisfies customs prerequisite."},
            {"action": "File GST LUT and register Bank AD Code at your chosen ICD/Port", "reason": "Prevents IGST cash blockage and customs hold at dispatch."},
            {"action": "Ask buyer for destination country & confirm Sheesham/ISPM-15 rules with EPCH/CHA", "reason": "Never guess destination-country wood import certificates."},
        ],
        missing_info=missing_info,
        structured_data={"checklist": checklist, "destination_specified": not dest_missing},
    )
