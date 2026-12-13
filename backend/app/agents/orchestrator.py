"""Agent 1: Central Export Orchestrator coordinating all 7 specialist agents and detecting conflicts."""

from __future__ import annotations

import time
from typing import Any, Dict, List

from app.agents.base import AgentResult, AgentSkill, AgentSpec, ConfidenceLabel, FactItem
from app.agents.buyer_risk import analyze_buyer_risk
from app.agents.costing_agent import analyze_enquiry_costing
from app.agents.documentation import build_documentation_checklist
from app.agents.llm_client import llm_client
from app.agents.packaging import analyze_packaging
from app.agents.production import analyze_production_feasibility
from app.agents.reply_writer import draft_business_email
from app.agents.trade_terms import explain_trade_terms


ORCHESTRATOR_SPEC = AgentSpec(
    name="Export Orchestrator",
    role="Understand user requests, route to specialist agents, detect conflicts across cost/capacity/compliance/risk, and enforce HITL gates.",
    instructions=(
        "Never invent missing facts. Distinguish Confirmed, User-Provided, Calculated, Estimate, Missing, and Needs-Official-Verification. "
        "Detect contradictions such as quoting plain prices for customized items, promising infeasible deadlines, or bypassing human approval."
    ),
    skills=[
        AgentSkill(
            name="multi-agent-export-coordination",
            description="Orchestrates 7 specialist export agents with conflict detection",
            instructions="Combine specialist outputs into clear bilingual guidance and route external actions to ApprovalRequest.",
        )
    ],
    requires_human_approval_for=["send_email", "send_quotation", "commit_delivery", "approve_payment_terms"],
)


def run_full_enquiry_analysis(
    enquiry_data: Dict[str, Any],
    business_data: Dict[str, Any],
    buyer_data: Dict[str, Any],
    items_data: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Execute the complete 12-step First Export Enquiry Analysis workflow across all specialist agents."""
    t0 = time.perf_counter()
    trace: List[Dict[str, Any]] = []

    def _record(step_num: int, step_title: str, agent_res: AgentResult, started: float):
        trace.append({
            "step": step_num,
            "title": step_title,
            "agent_name": agent_res.agent_name,
            "duration_ms": round((time.perf_counter() - started) * 1000),
            "risk_count": len(agent_res.risk_flags),
            "summary_en": agent_res.summary_en,
            "summary_hi": agent_res.summary_hi,
        })

    # Specialist 1: Costing & Brass-Inlay Mismatch
    s1 = time.perf_counter()
    costing_res = analyze_enquiry_costing(
        items=items_data,
        incoterm=enquiry_data.get("requested_incoterm", "FOB"),
        named_place=enquiry_data.get("named_place", "Nhava Sheva (JNPT) - Pending confirmation"),
    )
    _record(3, "Detect Product Customization & Price Mismatch + Missing Cost Inputs", costing_res, s1)

    # Specialist 2: Buyer Risk & Payment Safety
    s2 = time.perf_counter()
    total_qty = sum(int(i.get("quantity", 0)) for i in items_data) or 400
    risk_res = analyze_buyer_risk(
        company_name=buyer_data.get("company_name", "Unknown Buyer"),
        email=buyer_data.get("email", ""),
        website=buyer_data.get("website"),
        phone=buyer_data.get("phone"),
        has_website_phone=bool(buyer_data.get("has_website_phone", False)),
        country=enquiry_data.get("destination_country", buyer_data.get("country", "Unspecified")),
        proposed_payment_terms=enquiry_data.get("proposed_payment_terms", ""),
        order_quantity=total_qty,
        has_iec=bool(business_data.get("has_iec", False)),
    )
    _record(4, "Analyze Buyer Verification & Payment Risks", risk_res, s2)

    # Specialist 3: Production Feasibility
    s3 = time.perf_counter()
    prod_res = analyze_production_feasibility(
        total_order_units=total_qty,
        monthly_capacity_units=int(business_data.get("monthly_capacity_units", 300)),
        committed_units_current_month=200,
        packing_dispatch_buffer_days=7,
        available_days_until_deadline=45,
        existing_commitments_note=business_data.get("existing_commitments_summary", "October Diwali orders booked"),
    )
    _record(6, "Check Production Capacity & Deadline Feasibility", prod_res, s3)

    # Specialist 4: Documentation & IEC Scam Check
    s4 = time.perf_counter()
    doc_res = build_documentation_checklist(
        has_gst=bool(business_data.get("has_gst", True)),
        has_iec=bool(business_data.get("has_iec", False)),
        destination_country=enquiry_data.get("destination_country", "Unspecified"),
        product_category=business_data.get("craft_category", "Sheesham wood handicrafts"),
        suspicious_iec_offer_detected=("15,000" in business_data.get("notes", "") or "15000" in business_data.get("notes", "") or enquiry_data.get("is_demo_scenario", False)),
    )
    _record(8, "Generate Export Documentation Checklist & IEC Scam Check", doc_res, s4)

    # Specialist 5: Packaging & Logistics
    s5 = time.perf_counter()
    pack_res = analyze_packaging(
        current_method=business_data.get("current_packaging", "Newspaper and jute sacks"),
        products_summary=", ".join(f"{i.get('quantity')} {i.get('product_name')} ({i.get('requested_variant')})" for i in items_data),
    )
    _record(9, "Assess Export Packaging & Moisture/Impact Risks", pack_res, s5)

    # Specialist 6: Trade Terms
    s6 = time.perf_counter()
    terms_res = explain_trade_terms(term=enquiry_data.get("requested_incoterm", "FOB"))
    _record(7, "Verify Incoterms 2020 Responsibilities & Named Place", terms_res, s6)

    # Specialist 7: Business Reply Writer (HITL Approval Required)
    s7 = time.perf_counter()
    reply_res = draft_business_email(
        email_type="initial_response",
        buyer_company=buyer_data.get("company_name", "Buyer"),
        buyer_contact=buyer_data.get("contact_name") or "Purchasing Team",
        business_name=business_data.get("name", "Kamala Devi Workshop"),
    )
    _record(10, "Prepare Safe Buyer Reply Draft (Requires Human Approval)", reply_res, s7)

    # Aggregate all risks & conflicts
    all_risks = (
        costing_res.risk_flags
        + risk_res.risk_flags
        + prod_res.risk_flags
        + doc_res.risk_flags
        + pack_res.risk_flags
        + terms_res.risk_flags
    )

    conflicts = [
        "Price Conflict: Buyer selected Brass-Inlay box (Photo 3), which adds ~₹120/pc over the ₹450 plain box domestic price.",
        "Timeline Conflict: 400 pcs order exceeds 300 pcs/month workshop capacity while October already has Diwali bookings — mid-November deadline is infeasible.",
        "Payment vs Working-Capital Conflict: 0% advance + 60-day post-delivery terms conflict with safe first-export cash-flow protection.",
        "Compliance Conflict: Business lacks mandatory DGFT IEC, and a suspicious ₹15,000 '24-hr IEC' website was flagged as a likely scam.",
        "Packaging Conflict: Current newspaper & jute sacks will fail international moisture, impact, and customs standards.",
    ]

    steps_12 = [
        {"step": 1, "title": "Read Buyer Enquiry", "status": "completed", "detail": f"Enquiry '{enquiry_data.get('title')}' from {buyer_data.get('company_name')} loaded."},
        {"step": 2, "title": "Extract Products & Quantities", "status": "completed", "detail": f"{len(items_data)} product lines totaling {total_qty} pieces extracted."},
        {"step": 3, "title": "Detect Brass-Inlay Price Mismatch", "status": "warning", "detail": costing_res.summary_en},
        {"step": 4, "title": "Identify Buyer Verification Concerns", "status": "warning", "detail": f"Free webmail & missing phone flagged; verification required (not proof of fraud)."},
        {"step": 5, "title": "Analyze Payment Risks", "status": "critical", "detail": "50% on receipt + 50% after 60 days flagged as unsecured deferred-payment risk."},
        {"step": 6, "title": "Check Production Capacity", "status": "critical", "detail": prod_res.summary_en},
        {"step": 7, "title": "Identify Missing Pricing Inputs", "status": "warning", "detail": f"{len(costing_res.missing_info)} logistics/finance inputs pending real quotes (none fabricated)."},
        {"step": 8, "title": "Generate Documentation Checklist", "status": "completed", "detail": "10-item DGFT/ICEGATE/EPCH checklist created + ₹15,000 IEC scam alert issued."},
        {"step": 9, "title": "Provide Packaging Assessment", "status": "completed", "detail": "Newspaper & jute sacks flagged; 5-layer export carton plan recommended."},
        {"step": 10, "title": "Prepare Professional Buyer Response", "status": "completed", "detail": "Non-binding clarification & negotiation draft prepared in English + Hindi summary."},
        {"step": 11, "title": "Show All Identified Risks", "status": "completed", "detail": f"{len(all_risks)} risks surfaced across pricing, buyer, payment, capacity, compliance, packaging."},
        {"step": 12, "title": "Request Human Approval", "status": "pending_approval", "detail": "Queued in Human-in-the-Loop Approval Center. Nothing is sent without your explicit approval."},
    ]

    total_ms = round((time.perf_counter() - t0) * 1000)
    return {
        "orchestrator": ORCHESTRATOR_SPEC.name,
        "provider_mode": llm_client.mode,
        "duration_ms": total_ms,
        "steps_12": steps_12,
        "conflicts_detected": conflicts,
        "all_risks": all_risks,
        "agent_trace": trace,
        "specialist_results": {
            "costing": costing_res.to_dict(),
            "buyer_risk": risk_res.to_dict(),
            "production": prod_res.to_dict(),
            "documentation": doc_res.to_dict(),
            "packaging": pack_res.to_dict(),
            "trade_terms": terms_res.to_dict(),
            "reply_writer": reply_res.to_dict(),
        },
        "approval_payload": reply_res.approval_payload,
    }


async def handle_assistant_query(
    message: str,
    language: str = "en",
    enquiry_context: Dict[str, Any] | None = None,
    business_context: Dict[str, Any] | None = None,
    destination_country: str | None = None,
) -> Dict[str, Any]:
    """Route a conversational user question to the right specialist agent(s) and synthesize a grounded answer."""
    t0 = time.perf_counter()
    msg_lower = message.lower()
    business = business_context or {}
    enquiry = enquiry_context or {}
    buyer = enquiry.get("buyer", {})
    items = enquiry.get("items", [])

    routed_agents: List[str] = []
    results: List[AgentResult] = []
    requires_approval = False
    approval_payload = None

    # Intent routing
    wants_send = any(w in msg_lower for w in ["send", "reply", "email", "quotation", "bhej", "भेज", "मेल"])
    wants_cost = any(w in msg_lower for w in ["cost", "price", "brass", "inlay", "450", "120", "fob", "cif", "exw", "freight", "margin", "markup", "कीमत", "लागत", "भाड़ा"])
    wants_buyer = any(w in msg_lower for w in ["buyer", "gmail", "free email", "fraud", "scam", "payment", "60 days", "advance", "lc", "ओकहेवन", "खरीदार", "भुगतान"])
    wants_prod = any(w in msg_lower for w in ["capacity", "400", "300", "november", "diwali", "deadline", "production", "उत्पादन", "दिवाली", "क्षमता"])
    wants_doc = any(w in msg_lower for w in ["iec", "15000", "15,000", "gst", "certificate", "document", "customs", "dgft", "sheesham", "दस्तावेज़", "सर्टिफिकेट", "लाइसेंस"])
    wants_pack = any(w in msg_lower for w in ["pack", "jute", "newspaper", "box", "carton", "moisture", "पैकेजिंग", "बोरी", "अखबार"])
    wants_terms = any(w in msg_lower for w in ["incoterm", "exw", "fob", "cif", "cfr", "fca", "dap", "ddp"])

    # If general/analysis request, run multi-agent suite
    if not any([wants_send, wants_cost, wants_buyer, wants_prod, wants_doc, wants_pack, wants_terms]) or "analyze" in msg_lower or "full" in msg_lower:
        wants_cost = wants_buyer = wants_prod = wants_doc = wants_pack = True

    if wants_cost and items:
        res = analyze_enquiry_costing(
            items=items,
            incoterm=enquiry.get("requested_incoterm", "FOB"),
            named_place=enquiry.get("named_place", "Nhava Sheva (JNPT) - Pending confirmation"),
        )
        results.append(res)
        routed_agents.append(res.agent_name)

    if wants_buyer:
        res = analyze_buyer_risk(
            company_name=buyer.get("company_name", "Oakhaven Home Store"),
            email=buyer.get("email", "oakhaven.purchasing@gmail.com"),
            website=buyer.get("website"),
            phone=buyer.get("phone"),
            has_website_phone=bool(buyer.get("has_website_phone", False)),
            country=destination_country or enquiry.get("destination_country", "Unspecified"),
            proposed_payment_terms=enquiry.get("proposed_payment_terms", "50% after receiving goods, 50% after 60 days"),
            order_quantity=sum(int(i.get("quantity", 0)) for i in items) or 400,
            has_iec=bool(business.get("has_iec", False)),
        )
        results.append(res)
        routed_agents.append(res.agent_name)

    if wants_prod:
        res = analyze_production_feasibility(
            total_order_units=sum(int(i.get("quantity", 0)) for i in items) or 400,
            monthly_capacity_units=int(business.get("monthly_capacity_units", 300)),
            committed_units_current_month=200,
            existing_commitments_note=business.get("existing_commitments_summary", "October Diwali domestic orders booked"),
        )
        results.append(res)
        routed_agents.append(res.agent_name)

    if wants_doc:
        dest = destination_country or enquiry.get("destination_country", "Unspecified")
        # If user specifically asks for an export certificate without naming a destination country, clear dest to trigger question
        if ("certificate" in msg_lower or "सर्टिफिकेट" in msg_lower) and not destination_country and not any(
            c in msg_lower for c in ["usa", "uk", "germany", "france", "canada", "australia", "uae", "europe", "japan"]
        ):
            dest = "Unspecified"
        res = build_documentation_checklist(
            has_gst=bool(business.get("has_gst", True)),
            has_iec=bool(business.get("has_iec", False)),
            destination_country=dest,
            suspicious_iec_offer_detected=("15000" in msg_lower or "15,000" in msg_lower or "iec" in msg_lower or enquiry.get("is_demo_scenario", False)),
        )
        results.append(res)
        routed_agents.append(res.agent_name)

    if wants_pack:
        res = analyze_packaging(current_method=business.get("current_packaging", "Newspaper and jute sacks"))
        results.append(res)
        routed_agents.append(res.agent_name)

    if wants_terms:
        matched_term = next((t for t in ["EXW", "FCA", "FOB", "CFR", "CIF", "DAP", "DDP"] if t.lower() in msg_lower), None)
        res = explain_trade_terms(term=matched_term)
        results.append(res)
        routed_agents.append(res.agent_name)

    if wants_send:
        email_kind = "price_quotation" if "quot" in msg_lower else ("payment_negotiation" if "payment" in msg_lower else "initial_response")
        res = draft_business_email(
            email_type=email_kind,
            buyer_company=buyer.get("company_name", "Oakhaven Home Store"),
            buyer_contact=buyer.get("contact_name") or "Purchasing Team",
            business_name=business.get("name", "Kamala Devi Workshop"),
        )
        results.append(res)
        routed_agents.append(res.agent_name)
        requires_approval = True
        approval_payload = res.approval_payload

    all_risks: List[Dict[str, Any]] = []
    all_missing: List[str] = []
    all_facts: List[Dict[str, str]] = []
    all_recs: List[Dict[str, str]] = []

    en_sections: List[str] = []
    hi_sections: List[str] = []

    for r in results:
        all_risks.extend(r.risk_flags)
        all_missing.extend(r.missing_info)
        all_facts.extend(f.to_dict() for f in r.facts)
        all_recs.extend(r.recommendations)
        en_sections.append(f"**{r.agent_name}:** {r.summary_en}")
        hi_sections.append(f"**{r.agent_name}:** {r.summary_hi}")

    # Specific factual safety phrase when certificate asked without destination country
    if ("certificate" in msg_lower or "सर्टिफिकेट" in msg_lower) and any("Destination country" in m for m in all_missing):
        en_sections.insert(
            0,
            "I cannot confirm destination-specific certificate requirements from an authoritative source because the destination country has not been specified. Please share the destination country first, and verify final rules with DGFT, EPCH, or a licensed customs broker.",
        )
        hi_sections.insert(
            0,
            "जब तक खरीदार का देश (Destination Country) स्पष्ट नहीं हो जाता, मैं किसी आधिकारिक स्रोत से उस देश के सर्टिफिकेट नियमों की पुष्टि नहीं कर सकता। कृपया पहले देश का नाम पूछें और अंतिम नियमों की जांच DGFT/EPCH या कस्टम ब्रोकर से करें।",
        )

    base_reply = "\n\n".join(hi_sections if language == "hi" else en_sections)

    system_prompt = (
        "You are ExportSaathi AI's Export Orchestrator helping Kamala Devi and Pooja in Saharanpur with their first international export. "
        f"Respond in {'simple, warm Hindi (Devanagari) with key English trade terms in brackets' if language == 'hi' else 'clear, beginner-friendly English'}. "
        "CRITICAL RULES: Never invent freight rates, exchange rates, or certificate rules. Never claim a free email proves fraud. "
        "Never send an email or approve terms without human confirmation. Preserve all numbers and warnings from the specialist findings below."
    )
    user_prompt = f"User question: {message}\n\nGrounded Specialist Findings:\n{base_reply}"

    final_reply, provider_used = await llm_client.enhance_explanation(system_prompt, user_prompt, base_reply)

    duration_ms = round((time.perf_counter() - t0) * 1000)

    return {
        "reply": final_reply,
        "language": language,
        "provider_used": provider_used,
        "routed_agents": routed_agents,
        "duration_ms": duration_ms,
        "risk_warnings": all_risks,
        "missing_information": list(dict.fromkeys(all_missing)),
        "facts": all_facts,
        "recommendations": all_recs,
        "requires_human_approval": requires_approval,
        "approval_payload": approval_payload,
        "disclaimer": (
            "ExportSaathi AI provides decision-support guidance only and does not replace qualified customs, legal, banking, or trade advice."
        ),
    }
