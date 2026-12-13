"""Agent 2: Buyer Risk Intelligence Agent."""

from __future__ import annotations

from typing import Any, Dict, List

from app.agents.base import AgentResult, AgentSkill, AgentSpec, ConfidenceLabel, FactItem


FREE_WEBMAIL_DOMAINS = {
    "gmail.com",
    "yahoo.com",
    "yahoo.co.in",
    "hotmail.com",
    "outlook.com",
    "live.com",
    "aol.com",
    "rediffmail.com",
    "icloud.com",
    "proton.me",
    "protonmail.com",
    "mail.com",
    "gmx.com",
}

BUYER_RISK_SPEC = AgentSpec(
    name="Buyer Risk Intelligence Agent",
    role="Analyze buyer identity, communication channels, payment terms, and order risks without falsely accusing fraud.",
    instructions=(
        "Separate Verified Facts, Warning Signs, and Assumptions. Never label a buyer fraudulent solely due to a free "
        "webmail address or missing phone number. Clearly identify unsecured deferred payment risks and recommend safer alternatives."
    ),
    skills=[
        AgentSkill(
            name="buyer-due-diligence",
            description="Transparent multi-category buyer & payment risk scoring",
            instructions="Score Identity, Communication, Payment, Order, Documentation, and Delivery risk with explicit criteria.",
        )
    ],
)

PAYMENT_METHODS_EXPLAINER = [
    {
        "method": "100% Advance Payment (TT / Wire Before Production or Dispatch)",
        "risk_for_exporter": "Lowest payment default risk",
        "buyer_concern": "Buyer bears trust risk for a new supplier; often negotiated for small trial orders.",
        "trade_off": "Best cash-flow safety for a first-time artisan business, though some international buyers hesitate on large amounts without video/sample verification.",
    },
    {
        "method": "Partial Advance + Balance Before Dispatch (e.g., 40–50% Advance, 50–60% Prior to Shipment / Against BL Copy)",
        "risk_for_exporter": "Low-to-Moderate (provided advance covers raw material & customization)",
        "buyer_concern": "Balanced trust: buyer sees production photos/inspection before paying balance.",
        "trade_off": "Very practical for first-time MSMEs; ensure balance is paid before releasing original Bill of Lading.",
    },
    {
        "method": "Irrevocable Letter of Credit (LC) at Sight (Confirmed by Indian Bank)",
        "risk_for_exporter": "Low-to-Moderate (subject to strict document compliance & bank fees)",
        "buyer_concern": "Requires buyer credit line & bank charges on both sides.",
        "trade_off": "Bank guarantees payment if exact LC documents match; any discrepancy can delay or block payment. Must review LC draft with your bank first.",
    },
    {
        "method": "Documentary Collection (D/P — Documents Against Payment / D/A — Documents Against Acceptance)",
        "risk_for_exporter": "Moderate to High (especially D/A)",
        "buyer_concern": "Buyer pays at bank to collect shipping documents (D/P) or accepts a time draft (D/A).",
        "trade_off": "Banks do NOT guarantee payment. If buyer refuses goods at port under D/P, exporter faces return freight/demurrage.",
    },
    {
        "method": "Open Account (Post-Delivery / Net 30 / Net 60 Days)",
        "risk_for_exporter": "CRITICAL / Highest Default Risk",
        "buyer_concern": "Best for buyer; buyer receives goods first and pays weeks later.",
        "trade_off": "Unsecured credit to an unverified overseas buyer. Not recommended for a first export without ECGC credit insurance or established track record. No payment method is 100% risk-free.",
    },
]


def analyze_buyer_risk(
    company_name: str,
    email: str,
    website: str | None = None,
    phone: str | None = None,
    has_website_phone: bool = False,
    country: str = "Unspecified",
    proposed_payment_terms: str = "",
    order_quantity: int = 400,
    estimated_order_value_inr: float | None = None,
    has_iec: bool = False,
) -> AgentResult:
    email_clean = (email or "").strip().lower()
    domain = email_clean.split("@")[-1] if "@" in email_clean else ""
    is_free_email = domain in FREE_WEBMAIL_DOMAINS
    lower_terms = (proposed_payment_terms or "").lower()

    verified_facts: List[str] = [
        f"Buyer name provided: {company_name}",
        f"Buyer email provided: {email}",
    ]
    if website:
        verified_facts.append(f"Website provided: {website}")
    if country and country.lower() != "unspecified":
        verified_facts.append(f"Destination country stated: {country}")

    warning_signs: List[Dict[str, str]] = []
    missing_verification: List[str] = []
    scoring_criteria: Dict[str, Any] = {}

    # 1. Identity & Communication Scoring
    identity_score = 15
    comm_score = 10

    if is_free_email:
        identity_score += 25
        comm_score += 30
        warning_signs.append({
            "category": "Communication / Identity",
            "severity": "MEDIUM",
            "title": f"Free webmail address used ({domain})",
            "detail": (
                "Buyer is using a free webmail address rather than a corporate domain email. "
                "NOTE: A free email address alone does NOT prove fraud — many genuine small retail shops use Gmail/Yahoo — "
                "but it prevents domain ownership verification and requires independent verification."
            ),
        })

    if not phone and not has_website_phone:
        identity_score += 25
        comm_score += 25
        warning_signs.append({
            "category": "Identity",
            "severity": "HIGH",
            "title": "No telephone number available on enquiry or website contact page",
            "detail": "Missing phone contact prevents live voice/video verification and business address confirmation.",
        })
        missing_verification.append("Verified direct phone number and live video/voice call confirmation")

    if not website:
        identity_score += 20
        missing_verification.append("Official business website or registered trade directory profile")
    elif website and domain and domain not in website.lower() and is_free_email:
        missing_verification.append("Confirmation via email sent from the official website domain (if available)")

    if not country or country.strip().lower() in {"unspecified", "unknown", ""}:
        identity_score += 15
        missing_verification.append("Registered business address, country, and company registration / tax / EORI / EIN number")

    # 2. Payment Risk Scoring
    payment_score = 15
    is_deferred = any(
        kw in lower_terms
        for kw in ["after receiving", "after delivery", "60 days", "net 60", "net 30", "open account", "credit"]
    )
    has_advance = "advance" in lower_terms or "lc" in lower_terms or "letter of credit" in lower_terms

    if is_deferred and not has_advance:
        payment_score = 92
        warning_signs.append({
            "category": "Payment",
            "severity": "CRITICAL",
            "title": "Unsecured deferred payment proposed (50% after receipt + 50% after 60 days)",
            "detail": (
                "Buyer proposes 0% advance and 100% post-delivery payment (50% on receipt, 50% at 60 days). "
                "Once goods leave Indian customs and are handed over, recovering payment across borders without an LC or ECGC cover is extremely difficult and costly."
            ),
        })
    elif is_deferred:
        payment_score = 70
        warning_signs.append({
            "category": "Payment",
            "severity": "HIGH",
            "title": "Deferred balance payment risk",
            "detail": "Part of the payment is deferred post-delivery; verify creditworthiness or use bank-backed LC / ECGC.",
        })
    elif not lower_terms.strip():
        payment_score = 55
        missing_verification.append("Written agreement on safe payment terms")

    # 3. Order, Documentation, Delivery risks
    order_score = 55 if order_quantity >= 300 else 30
    if order_quantity >= 300:
        warning_signs.append({
            "category": "Order",
            "severity": "MEDIUM",
            "title": f"Large initial order ({order_quantity} pcs) from an unverified first-time buyer",
            "detail": "High working-capital lock-up for a 12-artisan workshop without upfront commitment.",
        })

    doc_score = 75 if not has_iec else 30
    if not has_iec:
        warning_signs.append({
            "category": "Documentation",
            "severity": "HIGH",
            "title": "Exporter IEC registration not yet completed",
            "detail": "Export clearance through Indian Customs requires an active DGFT Importer Exporter Code (IEC).",
        })

    delivery_score = 70  # Refined by Production Feasibility Agent

    category_scores = {
        "identity_risk": min(identity_score, 100),
        "communication_risk": min(comm_score, 100),
        "payment_risk": min(payment_score, 100),
        "order_risk": min(order_score, 100),
        "documentation_risk": min(doc_score, 100),
        "delivery_risk": min(delivery_score, 100),
    }

    # Weighted transparent risk score (0-100)
    overall_score = round(
        category_scores["payment_risk"] * 0.35
        + category_scores["identity_risk"] * 0.20
        + category_scores["communication_risk"] * 0.15
        + category_scores["order_risk"] * 0.10
        + category_scores["documentation_risk"] * 0.10
        + category_scores["delivery_risk"] * 0.10
    )

    if overall_score >= 70 or category_scores["payment_risk"] >= 85:
        risk_level = "HIGH"
    elif overall_score >= 45:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    scoring_criteria = {
        "weights": {
            "payment_risk": "35%",
            "identity_risk": "20%",
            "communication_risk": "15%",
            "order_risk": "10%",
            "documentation_risk": "10%",
            "delivery_risk": "10%",
        },
        "thresholds": "0-44 LOW | 45-69 MEDIUM | 70-100 HIGH (or Payment Risk >= 85 triggers HIGH)",
        "important_note": "High risk score reflects unverified identity + unsecured payment structure, NOT proof of buyer fraud.",
    }

    missing_verification.extend([
        "Company registration / business license number and physical store/warehouse address",
        "At least two trade references or verifiable online store reviews / customs import history",
        "Bank reference or willingness to issue an Irrevocable Letter of Credit / advance payment",
    ])

    recommended_actions = [
        {
            "action": "Do NOT accept unsecured post-delivery / 60-day open account terms",
            "reason": "Protects Kamala Devi's working capital and prevents unrecoverable overseas receivables.",
        },
        {
            "action": "Request corporate registration, physical address, phone number, and a short video call",
            "reason": "Establishes real business identity before committing workshop capacity.",
        },
        {
            "action": "Propose safer payment structure (e.g., 50% advance + 50% prior to dispatch / against shipping docs, or confirmed LC)",
            "reason": "Covers raw material & artisan wages upfront. Note: no international payment method is 100% risk-free.",
        },
        {
            "action": "Consult your bank and check ECGC (Export Credit Guarantee Corporation of India) buyer credit check options",
            "reason": "Independent bank/ECGC verification confirms buyer creditworthiness if credit terms are ever requested.",
        },
    ]

    safer_alternatives = [
        "Option A (Recommended for first order): 50% advance upon order confirmation, 50% prior to dispatch after sharing inspection photos/videos.",
        "Option B: 40–50% advance + balance payable against scanned shipping documents (Bill of Lading) before original document release.",
        "Option C: Irrevocable Letter of Credit (LC) at sight from a reputable international bank, subject to your Indian bank's pre-review.",
        "Option D (Small trial first): Start with a smaller paid sample/trial batch on 100% advance before scaling to 400 pieces.",
    ]

    assumptions = [
        "Buyer details are evaluated strictly from user-entered data; no live third-party credit bureau or corporate registry check was executed.",
        "A free email address alone is treated as a verification prompt, not proof of fraud.",
    ]

    facts = [
        FactItem("Buyer Email", email, ConfidenceLabel.USER_PROVIDED),
        FactItem("Free Webmail Detected", "Yes" if is_free_email else "No", ConfidenceLabel.CONFIRMED),
        FactItem("Website Phone Listed", "Yes" if (phone or has_website_phone) else "No", ConfidenceLabel.USER_PROVIDED),
        FactItem("Proposed Terms", proposed_payment_terms or "Not specified", ConfidenceLabel.USER_PROVIDED),
        FactItem("Overall Risk Score", f"{overall_score}/100 ({risk_level})", ConfidenceLabel.CALCULATED),
    ]

    summary_en = (
        f"Buyer Risk Assessment for {company_name}: {risk_level} RISK ({overall_score}/100). "
        + (
            "CRITICAL: Proposed post-delivery (50% after receipt + 50% after 60 days) payment exposes your workshop to unsecured default risk. "
            if is_deferred
            else ""
        )
        + (
            f"Note that using a free email ({domain}) and missing a phone number on the website are warning signs requiring verification, "
            "NOT proof of fraud on their own."
            if (is_free_email or not (phone or has_website_phone))
            else "Continue standard identity and bank verification before dispatch."
        )
    )

    summary_hi = (
        f"{company_name} का खरीदार जोखिम मूल्यांकन: {risk_level} जोखिम ({overall_score}/100)। "
        + (
            "चेतावनी: माल मिलने के बाद 50% और 60 दिन बाद 50% भुगतान की शर्त पहले निर्यात के लिए बहुत जोखिम भरी है। बिना एडवांस या बैंक लेटर ऑफ क्रेडिट (LC) के उधार माल न भेजें। "
            if is_deferred
            else ""
        )
        + (
            f"मुफ़्त ईमेल ({domain}) और वेबसाइट पर फोन नंबर न होना केवल सावधानी के संकेत हैं — यह अपने आप में धोखाधड़ी का सबूत नहीं है, लेकिन ऑर्डर पक्का करने से पहले वीडियो कॉल और कंपनी दस्तावेज़ से जांच जरूरी है।"
            if (is_free_email or not (phone or has_website_phone))
            else "शिपमेंट से पहले बैंक और कंपनी की पुष्टि अवश्य करें।"
        )
    )

    return AgentResult(
        agent_name=BUYER_RISK_SPEC.name,
        summary_en=summary_en,
        summary_hi=summary_hi,
        risk_flags=warning_signs,
        facts=facts,
        recommendations=recommended_actions,
        missing_info=missing_verification,
        structured_data={
            "risk_level": risk_level,
            "risk_score": overall_score,
            "scoring_criteria": scoring_criteria,
            "category_scores": category_scores,
            "verified_facts": verified_facts,
            "warning_signs": warning_signs,
            "missing_verification": missing_verification,
            "safer_payment_alternatives": safer_alternatives,
            "payment_methods_comparison": PAYMENT_METHODS_EXPLAINER,
            "assumptions": assumptions,
            "is_free_webmail": is_free_email,
            "is_deferred_unsecured": is_deferred and not has_advance,
        },
    )
