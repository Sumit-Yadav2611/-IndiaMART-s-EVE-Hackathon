"""Idempotent database seeder for the Kamala Devi / Oakhaven Home Store First Export demo scenario."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.agents.documentation import build_documentation_checklist
from app.models import (
    AuditLog,
    Business,
    Buyer,
    Conversation,
    EnquiryItem,
    ExportDocument,
    ExportEnquiry,
    Message,
    PaymentTerm,
    Product,
    ProductSpecification,
    ReadinessStage,
    User,
)


READINESS_TEMPLATE = [
    (1, "Business Information", "In Progress", "Confirm workshop legal name, PAN, bank account, and artisan capacity.", "Verify legal name and PAN match bank and GST records.", "Kamala Devi / Pooja", "Week 1", False),
    (2, "IEC Verification", "Blocked", "Apply for Importer Exporter Code (IEC) officially on dgft.gov.in (₹500 fee). Avoid ₹15,000 scam sites.", "Mandatory 10-digit code required before filing any Shipping Bill on ICEGATE.", "Pooja", "Immediate", False),
    (3, "Product Classification", "Needs Verification", "Confirm exact variant specs (Photo 3 Brass-Inlay Box vs Plain Box) and Chapter 44 HS Codes with CHA.", "HS code determines export rules, duty drawbacks, and destination tariffs.", "Pooja + CHA", "Week 1", False),
    (4, "Destination-Country Requirements", "Needs Verification", "Ask Oakhaven Home Store for destination country/port and verify Sheesham timber / phytosanitary rules.", "Cannot verify destination import restrictions without knowing the country.", "Pooja + Buyer", "Before Quoting", False),
    (5, "Buyer Verification", "Needs Verification", "Request buyer's registered address, tax/registration ID, phone number, and video call.", "Free email & missing phone number require independent due diligence.", "Pooja", "Before Order Confirmation", False),
    (6, "Cost Calculation", "In Progress", "Obtain export packaging, inland transport, CHA, port THC, and freight/insurance quotes; fix +₹120 brass inlay cost.", "Never send a binding USD quotation with unconfirmed logistics costs.", "Pooja", "Before Quoting", False),
    (7, "Payment Agreement", "Blocked", "Reject 50% post-delivery + 50% at 60 days; negotiate 50% advance + 50% pre-dispatch or confirmed LC.", "Protects workshop working capital from unsecured default risk.", "Kamala Devi & Pooja", "Before Production", False),
    (8, "Production Planning", "Needs Verification", "Resolve 400-pc vs 300-pc/month capacity gap & October Diwali orders; propose split shipment or December date.", "Prevents impossible mid-November delivery commitments.", "Kamala Devi", "Before Order Confirmation", False),
    (9, "Export Packaging", "Not Started", "Replace newspaper & jute sacks with anti-tarnish wrap, EPE foam, silica gel, 5/7-ply cartons, and ISPM-15 check.", "Prevents moisture, mold, tarnish, and transit breakage.", "Workshop + Forwarder", "Before Dispatch", False),
    (10, "Customs Documentation", "Not Started", "Register Bank AD Code, file GST LUT, prepare Commercial Invoice, Packing List, e-CoO, and Shipping Bill.", "Required for customs Let Export Order (LEO) on ICEGATE.", "Pooja + CHA", "Dispatch Week", False),
    (11, "Shipment", "Not Started", "Hand over cargo to nominated forwarder/ICD, collect Bill of Lading / Airway Bill, share tracking.", "Ensure balance payment terms are satisfied before releasing original BL.", "Pooja + Forwarder", "Dispatch Date", False),
    (12, "Payment Reconciliation", "Not Started", "Receive forex through AD Bank and obtain e-BRC on DGFT for RBI/FEMA closure.", "Mandatory closure for Indian export proceeds.", "Pooja + AD Bank", "Post-Shipment", False),
]


def seed_demo_data(db: Session, force_reset: bool = False) -> int:
    """Seed the Kamala Devi hackathon scenario if empty (or reset if force_reset=True). Returns demo enquiry id."""
    if force_reset:
        # Clean all domain tables safely in dependency order
        for model in [
            AuditLog, Message, Conversation, ReadinessStage, ExportDocument,
            PaymentTerm, EnquiryItem, ExportEnquiry, ProductSpecification,
            Product, Buyer, Business, User
        ]:
            db.query(model).delete()
        db.commit()

    existing_enquiry = db.query(ExportEnquiry).filter(ExportEnquiry.is_demo_scenario.is_(True)).first()
    if existing_enquiry:
        return existing_enquiry.id

    user = User(
        name="Kamala Devi",
        role="owner",
        email="kamaladevi.crafts@example.local",
        preferred_language="hi",
    )
    db.add(user)
    db.flush()

    business = Business(
        owner_id=user.id,
        name="Kamala Devi Saharanpur Sheesham Crafts",
        location="Saharanpur, Uttar Pradesh, India",
        craft_category="Handcrafted Sheesham Wood Products (Boxes, Trays, Carved Wall Panels)",
        artisan_count=12,
        monthly_capacity_units=300,
        existing_commitments_summary="October already has domestic Diwali orders booked (~200 units committed).",
        has_gst=True,
        gst_number="09AABCK1234F1Z5 (Demo)",
        has_iec=False,
        iec_number=None,
        current_packaging="Newspaper and jute sacks",
        operator_name="Pooja",
        notes="Pooja found a suspicious website advertising IEC and export licensing in 24 hours for ₹15,000.",
    )
    db.add(business)
    db.flush()

    box = Product(
        business_id=business.id,
        name="Small Wooden Box",
        sku="SH-BOX-01",
        category="Wooden Handicrafts",
        material="Sheesham Wood",
        domestic_base_price_inr=450.0,
        hs_code_note="Verify exact Chapter 44 HS Code (e.g., 4420 series) with CHA / DGFT",
        description="Handcrafted Sheesham small box. Domestic ₹450 applies to PLAIN version only.",
    )
    tray = Product(
        business_id=business.id,
        name="Wooden Tray",
        sku="SH-TRY-02",
        category="Wooden Handicrafts",
        material="Sheesham Wood",
        domestic_base_price_inr=750.0,
        hs_code_note="Verify exact Chapter 44 HS Code with CHA / DGFT",
        description="Handcrafted Sheesham serving tray.",
    )
    panel = Product(
        business_id=business.id,
        name="Carved Wall Panel",
        sku="SH-PAN-03",
        category="Wooden Handicrafts",
        material="Sheesham Wood",
        domestic_base_price_inr=2800.0,
        hs_code_note="Verify exact Chapter 44 HS Code with CHA / DGFT",
        description="Intricately carved Sheesham decorative wall panel.",
    )
    db.add_all([box, tray, panel])
    db.flush()

    db.add_all([
        ProductSpecification(
            product_id=box.id,
            variant_name="Plain Small Box",
            customization_cost_inr=0.0,
            finish_details="Natural wax / lacquer polish",
            notes="Base domestic price ₹450",
        ),
        ProductSpecification(
            product_id=box.id,
            variant_name="Brass-Inlay Small Box (Photo 3)",
            customization_cost_inr=120.0,
            finish_details="Hand-cut brass inlay motif on lid",
            notes="Adds ~₹120 per piece over the ₹450 plain box domestic price.",
        ),
    ])

    buyer = Buyer(
        company_name="Oakhaven Home Store",
        contact_name="Purchasing Team",
        email="oakhaven.purchasing@gmail.com",
        website="https://oakhavenhomestore.example/contact",
        phone=None,
        country="Unspecified",
        has_website_phone=False,
        is_free_webmail=True,
        notes="Uses free Gmail address; website contact page has no phone number; destination country not yet confirmed.",
    )
    db.add(buyer)
    db.flush()

    raw_email = (
        "From: oakhaven.purchasing@gmail.com\n"
        "Subject: Wholesale Order Enquiry - Handcrafted Wooden Items\n\n"
        "Hello,\n"
        "We are Oakhaven Home Store and would like to order the following items from your catalog:\n"
        "- 200 Small Boxes (the brass-inlay design shown in Photo 3)\n"
        "- 150 Wooden Trays\n"
        "- 50 Carved Wall Panels\n\n"
        "We need delivery before mid-November for our holiday season.\n"
        "Our proposed payment terms are 50% after receiving the goods and 50% after 60 days.\n"
        "Please send your best export quotation.\n\n"
        "Regards,\nOakhaven Home Store\nWebsite: oakhavenhomestore.example/contact"
    )

    enquiry = ExportEnquiry(
        business_id=business.id,
        buyer_id=buyer.id,
        title="Oakhaven Home Store — First Export Enquiry (400 pcs)",
        source_channel="Email",
        raw_email_text=raw_email,
        destination_country="Unspecified",
        requested_incoterm="FOB",
        named_place="Indian Port (Pending confirmation with buyer & forwarder)",
        delivery_deadline_label="Before mid-November",
        proposed_payment_terms="50% after receiving goods, 50% after 60 days",
        status="Needs Analysis",
        is_demo_scenario=True,
    )
    db.add(enquiry)
    db.flush()

    db.add_all([
        EnquiryItem(
            enquiry_id=enquiry.id,
            product_id=box.id,
            product_name="Small Wooden Box",
            requested_variant="Brass-Inlay (Photo 3)",
            quantity=200,
            domestic_base_price_inr=450.0,
            customization_cost_inr=120.0,
            price_mismatch_detected=True,
            mismatch_note="Buyer selected Brass-Inlay Box (Photo 3), which adds ~₹120/pc over the ₹450 plain box domestic price.",
            image_reference="Photo 3",
        ),
        EnquiryItem(
            enquiry_id=enquiry.id,
            product_id=tray.id,
            product_name="Wooden Tray",
            requested_variant="Standard Sheesham Tray",
            quantity=150,
            domestic_base_price_inr=750.0,
            customization_cost_inr=0.0,
            price_mismatch_detected=False,
        ),
        EnquiryItem(
            enquiry_id=enquiry.id,
            product_id=panel.id,
            product_name="Carved Wall Panel",
            requested_variant="Hand-Carved Sheesham Panel",
            quantity=50,
            domestic_base_price_inr=2800.0,
            customization_cost_inr=0.0,
            price_mismatch_detected=False,
        ),
    ])

    db.add(PaymentTerm(
        enquiry_id=enquiry.id,
        proposed_terms="50% after receiving goods, 50% after 60 days",
        risk_level="CRITICAL",
        is_deferred_unsecured=True,
        analysis_notes="Unsecured post-delivery deferred payment exposes first-time exporter to severe non-payment risk.",
        recommended_terms="50% advance with order confirmation + 50% prior to dispatch (or Irrevocable LC at sight).",
        approved_by_human=False,
    ))

    # Seed documentation checklist
    doc_res = build_documentation_checklist(
        has_gst=True,
        has_iec=False,
        destination_country="Unspecified",
        suspicious_iec_offer_detected=True,
    )
    for d in doc_res.structured_data["checklist"]:
        db.add(ExportDocument(
            enquiry_id=enquiry.id,
            name=d["name"],
            category=d["category"],
            purpose=d["purpose"],
            requirement_level=d["requirement_level"],
            issuing_authority=d["issuing_authority"],
            when_needed=d["when_needed"],
            verification_source=d["verification_source"],
            status=d["status"],
        ))

    # Seed 12 readiness stages
    for num, title, status, req_act, expl, resp, deadline, ev in READINESS_TEMPLATE:
        db.add(ReadinessStage(
            enquiry_id=enquiry.id,
            stage_number=num,
            title=title,
            status=status,
            required_action=req_act,
            explanation=expl,
            responsible_person=resp,
            deadline=deadline,
            evidence_confirmed=ev,
        ))

    # Seed initial conversation
    convo = Conversation(
        enquiry_id=enquiry.id,
        title="Oakhaven Home Store — First Export Guidance",
        language="en",
    )
    db.add(convo)
    db.flush()

    db.add(Message(
        conversation_id=convo.id,
        role="assistant",
        content=(
            "Namaste Kamala Devi & Pooja! Welcome to ExportSaathi AI. I have loaded the **Oakhaven Home Store** enquiry "
            "(200 brass-inlay boxes, 150 trays, 50 wall panels). Click **Analyze First Export Enquiry** or ask me in "
            "English or Hindi about the ₹120 brass-inlay mismatch, buyer verification, 60-day payment risk, October Diwali capacity, "
            "the ₹15,000 IEC warning, or export packaging."
        ),
        structured_payload=None,
    ))

    db.add(AuditLog(
        enquiry_id=enquiry.id,
        actor="System",
        action="DEMO_SCENARIO_SEEDED",
        details="Initialized Kamala Devi (Saharanpur) & Oakhaven Home Store first-export scenario.",
    ))

    db.commit()
    return enquiry.id
