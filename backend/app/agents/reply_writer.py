"""Agent 8: Business Reply Writer Agent (with mandatory Human-in-the-Loop approval gate)."""

from __future__ import annotations

from typing import Any, Dict

from app.agents.base import AgentResult, AgentSkill, AgentSpec, ConfidenceLabel, FactItem


REPLY_WRITER_SPEC = AgentSpec(
    name="Business Reply Writer Agent",
    role="Draft polite, professional English business emails with plain-language Hindi explanations, always requiring explicit human approval.",
    instructions=(
        "Never send any email automatically. Always require explicit human approval before sending, quoting binding prices, "
        "or confirming payment/delivery terms. Keep tone polite, confident, and protective of the exporter's safety."
    ),
    skills=[
        AgentSkill(
            name="b2b-export-correspondence",
            description="Professional English email drafting + Hindi owner summary",
            instructions="Draft structured, non-committal verification/negotiation emails until costs & IEC are confirmed.",
        )
    ],
    requires_human_approval_for=["send_email", "send_quotation", "commit_delivery", "approve_payment_terms"],
)


def draft_business_email(
    email_type: str = "initial_response",
    buyer_company: str = "Oakhaven Home Store",
    buyer_contact: str = "Purchasing Team",
    business_name: str = "Saharanpur Sheesham Crafts (Kamala Devi)",
    proposed_payment_alternative: str = "50% advance upon order confirmation and 50% prior to dispatch against inspection photos / shipping documents (or an Irrevocable Letter of Credit at sight)",
    proposed_delivery_timeline: str = "6–8 weeks after advance confirmation (or a split shipment starting late November / December)",
    custom_notes: str = "",
) -> AgentResult:
    templates: Dict[str, Dict[str, str]] = {
        "initial_response": {
            "subject": f"Re: Export Enquiry for Handcrafted Sheesham Wood Products — {business_name}",
            "body": f"""Dear {buyer_contact or 'Team'} ({buyer_company}),

Thank you for your interest in our handcrafted Saharanpur Sheesham wood collection and for sharing your product selections.

Before we prepare a formal export quotation and production schedule, could you please confirm a few essential details so we can quote accurately?

1. Product Specification Confirmation:
   - Small Boxes (200 pcs): Please confirm you require the Brass-Inlay variant shown in Photo 3 (note that brass-inlay craftsmanship carries an additional material and artisan cost compared to our plain wooden box).
   - Wooden Trays (150 pcs) & Carved Wall Panels (50 pcs): Please confirm preferred dimensions/finishes if any.

2. Destination & Shipping Terms:
   - Please share your destination country, city, and preferred port/airport of discharge, along with whether you prefer Air or Sea freight and your preferred Incoterm (e.g., FCA Delhi/ICD or FOB Indian Port).

3. Buyer Verification Details:
   - As part of our standard export onboarding, please share your registered company address, business registration/tax ID, and a direct telephone number so we may arrange a brief introductory call.

4. Timeline & Payment Discussion:
   - Due to existing seasonal commitments in October, we want to ensure realistic scheduling (such as a split shipment or a 6–8 week production window) and mutually secure payment terms (e.g., 50% advance and 50% prior to dispatch, or an Irrevocable LC at sight).

Once we receive your destination port and confirm freight/packaging rates with our logistics partner, we will share a detailed formal quotation for your review.

Warm regards,
Pooja / Kamala Devi
{business_name}
Saharanpur, Uttar Pradesh, India""",
            "hi_explanation": (
                "यह ईमेल बहुत विनम्र और पेशेवर तरीके से खरीदार से 4 जरूरी बातें पूछता है: "
                "(1) ब्रास-इनले बॉक्स (Photo 3) की पुष्टि, (2) देश और पोर्ट का नाम, (3) कंपनी का पता, रजिस्ट्रेशन और फोन नंबर, "
                "और (4) सुरक्षित एडवांस भुगतान व व्यावहारिक डिलीवरी समय पर चर्चा। इसमें अभी कोई पक्की कीमत या नवंबर डिलीवरी का वादा नहीं किया गया है।"
            ),
        },
        "price_quotation": {
            "subject": f"Preliminary Costing & Specification Clarification — {business_name}",
            "body": f"""Dear {buyer_contact or 'Team'} ({buyer_company}),

Thank you for your enquiry for:
- 200 pcs Handcrafted Sheesham Small Boxes (Brass-Inlay variant, Photo 3)
- 150 pcs Handcrafted Sheesham Trays
- 50 pcs Handcrafted Carved Wall Panels

Please note that the brass-inlay variant selected from Photo 3 involves specialized hand-inlay artisan work in addition to our plain box specification. We are currently finalizing export-grade moisture-barrier packaging and obtaining official freight forwarder rates to your destination port.

To finalize your formal USD quotation (FCA / FOB / CIF), kindly confirm:
- Your destination country and port/airport
- Preferred Incoterm (Incoterm 2020) and shipping mode (Sea / Air)

We look forward to sharing our itemized formal quotation once logistics inputs are confirmed.

Warm regards,
{business_name}""",
            "hi_explanation": "यह ईमेल खरीदार को बताता है कि फोटो 3 वाले ब्रास-इनले बॉक्स की अलग कारीगरी लागत जुड़ती है और पोर्ट/देश की पुष्टि के बाद आधिकारिक USD कोटेशन भेजा जाएगा।",
        },
        "payment_negotiation": {
            "subject": f"Payment Terms Proposal for First Export Order — {business_name}",
            "body": f"""Dear {buyer_contact or 'Team'} ({buyer_company}),

We appreciate your proposed order of 400 handcrafted Sheesham wood pieces.

As an artisan workshop fulfilling our first direct export partnership with {buyer_company}, we are unable to offer unsecured post-delivery / 60-day open-account payment terms. To ensure transparency and security for both parties, we propose one of the following standard international options:

Option 1: {proposed_payment_alternative}
Option 2: Starting with a smaller paid trial order on 100% advance so you can inspect our export packaging and craftsmanship first.

We are happy to share live production photos, video inspection calls, and pre-dispatch packing verification prior to balance settlement. Please let us know which option works best for your procurement team.

Warm regards,
{business_name}""",
            "hi_explanation": "यह ईमेल स्पष्ट रूप से बताता है कि हम माल पहुंचने के 60 दिन बाद वाले उधार भुगतान (Open Account) को स्वीकार नहीं कर सकते, और इसके बजाय 50% एडवांस + 50% डिस्पैच से पहले या LC का सुरक्षित प्रस्ताव देता है।",
        },
        "delivery_negotiation": {
            "subject": f"Production Schedule & Delivery Options — {business_name}",
            "body": f"""Dear {buyer_contact or 'Team'} ({buyer_company}),

Thank you for your target timeline of mid-November. Because our 12-artisan workshop in Saharanpur already has scheduled festive orders in October, rushing 400 handcrafted pieces—including 200 brass-inlay boxes and 50 carved wall panels—would risk finish quality.

To deliver export-grade craftsmanship reliably, we propose:
- {proposed_delivery_timeline}
- Alternatively, a split shipment (Batch 1 priority pieces in late November, Batch 2 in December).

Please let us know if this schedule aligns with your store inventory planning.

Warm regards,
{business_name}""",
            "hi_explanation": "यह ईमेल दिवाली ऑर्डर के कारण नवंबर मध्य की डेडलाइन पर झूठा वादा किए बिना 6–8 सप्ताह या दो किश्तों (Split Shipment) में डिलीवरी का व्यावहारिक विकल्प देता है।",
        },
        "document_request": {
            "subject": f"Verification & Destination Details Needed — {business_name}",
            "body": f"""Dear {buyer_contact or 'Team'} ({buyer_company}),

To complete our export compliance and customs documentation checklist for your order, please share:
1. Destination country and final delivery address / port of discharge
2. Registered company name, business registration / EORI / EIN / tax ID
3. Direct business phone number and an official company domain contact (if available)
4. Any specific destination import labeling or timber/certificate requirements from your local customs broker

Thank you for helping us ensure smooth customs clearance on both ends.

Warm regards,
{business_name}""",
            "hi_explanation": "यह ईमेल खरीदार से देश, पोर्ट, कंपनी रजिस्ट्रेशन नंबर और फोन नंबर मांगता है ताकि कस्टम नियम और खरीदार की सत्यता जांची जा सके।",
        },
        "follow_up": {
            "subject": f"Following Up on Your Handcrafted Wood Enquiry — {business_name}",
            "body": f"""Dear {buyer_contact or 'Team'} ({buyer_company}),

We hope you are doing well. We are following up on our earlier message regarding your enquiry for handcrafted Sheesham wood boxes, trays, and wall panels.

Whenever convenient, please share your destination port, confirmation on the brass-inlay variant, and preferred verification details so we can finalize the formal quotation for your review.

Warm regards,
{business_name}""",
            "hi_explanation": "यह एक विनम्र फॉलो-अप ईमेल है जो खरीदार से पिछली जानकारी की पुष्टि मांगता है।",
        },
    }

    chosen = templates.get(email_type, templates["initial_response"])
    body = chosen["body"]
    if custom_notes.strip():
        body += f"\n\nAdditional Note:\n{custom_notes.strip()}"

    full_draft = f"Subject: {chosen['subject']}\n\n{body}"

    approval_payload = {
        "action_type": "send_email",
        "title": f"Approve Draft Email ({email_type.replace('_', ' ').title()}) to {buyer_company}",
        "action_description": (
            f"Prepare and authorize sending an email reply to {buyer_company}. "
            "ExportSaathi AI never dispatches emails automatically — nothing is sent until you explicitly approve."
        ),
        "relevant_info": {
            "recipient_company": buyer_company,
            "email_type": email_type,
            "subject": chosen["subject"],
        },
        "risks": [
            "Ensure all quantities, customization notes, and non-binding disclaimers match your workshop's real capacity.",
            "Do not attach binding pricing until freight, packaging, and IEC status are confirmed.",
        ],
        "expected_consequences": "Marks draft as approved by user for manual copy/send or authorized dispatch.",
        "draft_content": full_draft,
        "draft_content_hi": chosen["hi_explanation"],
    }

    return AgentResult(
        agent_name=REPLY_WRITER_SPEC.name,
        summary_en=f"Prepared '{email_type.replace('_', ' ')}' draft for {buyer_company}. Waiting for explicit human approval before any external action.",
        summary_hi=f"{buyer_company} के लिए ईमेल ड्राफ्ट तैयार है। आपकी स्पष्ट अनुमति (Approve) के बिना कोई भी ईमेल भेजा नहीं जाएगा।",
        facts=[
            FactItem("Email Type", email_type, ConfidenceLabel.USER_PROVIDED),
            FactItem("Auto-Send Status", "Blocked — Requires Human Approval", ConfidenceLabel.CONFIRMED),
        ],
        recommendations=[
            {"action": "Review draft carefully and click Approve or Reject in the Approval Queue", "reason": "Mandatory Human-in-the-Loop safety control."},
        ],
        structured_data={
            "email_type": email_type,
            "subject": chosen["subject"],
            "body": body,
            "full_draft": full_draft,
            "hindi_explanation": chosen["hi_explanation"],
        },
        requires_human_approval=True,
        approval_payload=approval_payload,
    )
