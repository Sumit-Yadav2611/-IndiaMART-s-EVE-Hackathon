"""Enquiry management and 12-step First Export Enquiry Analysis workflow."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.buyer_risk import FREE_WEBMAIL_DOMAINS
from app.agents.orchestrator import run_full_enquiry_analysis
from app.database import get_db
from app.models import (
    AgentExecution,
    ApprovalRequest,
    AuditLog,
    Business,
    Buyer,
    BuyerVerificationRecord,
    EnquiryItem,
    ExportEnquiry,
    PackagingPlan,
    PaymentTerm,
    ProductionPlan,
)
from app.schemas import EnquiryCreate
from app.seed import READINESS_TEMPLATE, seed_demo_data
from app.models import ExportDocument, ReadinessStage
from app.agents.documentation import build_documentation_checklist

router = APIRouter(prefix="/api", tags=["Enquiries"])


def _serialize_enquiry(e: ExportEnquiry) -> dict:
    return {
        "id": e.id,
        "business_id": e.business_id,
        "title": e.title,
        "source_channel": e.source_channel,
        "raw_email_text": e.raw_email_text,
        "destination_country": e.destination_country,
        "requested_incoterm": e.requested_incoterm,
        "named_place": e.named_place,
        "delivery_deadline_label": e.delivery_deadline_label,
        "target_delivery_date": e.target_delivery_date,
        "proposed_payment_terms": e.proposed_payment_terms,
        "status": e.status,
        "is_demo_scenario": e.is_demo_scenario,
        "last_analyzed_at": e.last_analyzed_at.isoformat() if e.last_analyzed_at else None,
        "analysis_summary": e.analysis_summary,
        "created_at": e.created_at.isoformat(),
        "buyer": {
            "id": e.buyer.id,
            "company_name": e.buyer.company_name,
            "contact_name": e.buyer.contact_name,
            "email": e.buyer.email,
            "website": e.buyer.website,
            "phone": e.buyer.phone,
            "country": e.buyer.country,
            "is_free_webmail": e.buyer.is_free_webmail,
            "has_website_phone": e.buyer.has_website_phone,
        } if e.buyer else None,
        "items": [
            {
                "id": item.id,
                "product_name": item.product_name,
                "requested_variant": item.requested_variant,
                "quantity": item.quantity,
                "domestic_base_price_inr": item.domestic_base_price_inr,
                "customization_cost_inr": item.customization_cost_inr,
                "price_mismatch_detected": item.price_mismatch_detected,
                "mismatch_note": item.mismatch_note,
                "image_reference": item.image_reference,
            }
            for item in e.items
        ],
    }


@router.get("/enquiries")
def list_enquiries(db: Session = Depends(get_db)):
    rows = db.query(ExportEnquiry).order_by(ExportEnquiry.id.desc()).all()
    return [_serialize_enquiry(e) for e in rows]


@router.get("/enquiries/{enquiry_id}")
def get_enquiry(enquiry_id: int, db: Session = Depends(get_db)):
    e = db.query(ExportEnquiry).filter(ExportEnquiry.id == enquiry_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="Enquiry not found")
    return _serialize_enquiry(e)


@router.post("/enquiries", status_code=201)
def create_enquiry(payload: EnquiryCreate, db: Session = Depends(get_db)):
    business = db.query(Business).first()
    if not business:
        raise HTTPException(status_code=400, detail="No business profile configured")

    email_domain = payload.buyer.email.strip().lower().split("@")[-1] if "@" in payload.buyer.email else ""
    buyer = Buyer(
        company_name=payload.buyer.company_name,
        contact_name=payload.buyer.contact_name,
        email=payload.buyer.email,
        website=payload.buyer.website,
        phone=payload.buyer.phone,
        country=payload.buyer.country or payload.destination_country,
        city=payload.buyer.city,
        is_free_webmail=email_domain in FREE_WEBMAIL_DOMAINS,
        has_website_phone=payload.buyer.has_website_phone or bool(payload.buyer.phone),
    )
    db.add(buyer)
    db.flush()

    enquiry = ExportEnquiry(
        business_id=business.id,
        buyer_id=buyer.id,
        title=payload.title,
        source_channel=payload.source_channel,
        raw_email_text=payload.raw_email_text,
        destination_country=payload.destination_country,
        requested_incoterm=payload.requested_incoterm.upper(),
        named_place=payload.named_place,
        delivery_deadline_label=payload.delivery_deadline_label,
        target_delivery_date=payload.target_delivery_date,
        proposed_payment_terms=payload.proposed_payment_terms,
        status="Needs Analysis",
        is_demo_scenario=False,
    )
    db.add(enquiry)
    db.flush()

    for it in payload.items:
        has_brass_mismatch = "brass" in it.requested_variant.lower() and it.customization_cost_inr == 0 and it.domestic_base_price_inr <= 460
        db.add(EnquiryItem(
            enquiry_id=enquiry.id,
            product_id=it.product_id,
            product_name=it.product_name,
            requested_variant=it.requested_variant,
            quantity=it.quantity,
            domestic_base_price_inr=it.domestic_base_price_inr,
            customization_cost_inr=it.customization_cost_inr,
            price_mismatch_detected=has_brass_mismatch or it.customization_cost_inr > 0,
            mismatch_note="Customization cost must be added on top of plain domestic price." if (has_brass_mismatch or it.customization_cost_inr > 0) else "",
            image_reference=it.image_reference,
        ))

    if payload.proposed_payment_terms:
        lower = payload.proposed_payment_terms.lower()
        is_def = any(k in lower for k in ["60 days", "after receiving", "after delivery", "open account", "net 60"])
        db.add(PaymentTerm(
            enquiry_id=enquiry.id,
            proposed_terms=payload.proposed_payment_terms,
            risk_level="CRITICAL" if is_def else "MEDIUM",
            is_deferred_unsecured=is_def,
            analysis_notes="Initial payment term check pending full buyer verification.",
        ))

    doc_res = build_documentation_checklist(
        has_gst=business.has_gst,
        has_iec=business.has_iec,
        destination_country=payload.destination_country,
        suspicious_iec_offer_detected=False,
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

    db.add(AuditLog(
        enquiry_id=enquiry.id,
        actor=business.operator_name or "User",
        action="ENQUIRY_CREATED",
        details=f"Created export enquiry '{enquiry.title}' for {buyer.company_name}.",
    ))

    db.commit()
    db.refresh(enquiry)
    return _serialize_enquiry(enquiry)


@router.post("/enquiries/{enquiry_id}/analyze")
def analyze_enquiry(enquiry_id: int, db: Session = Depends(get_db)):
    enquiry = db.query(ExportEnquiry).filter(ExportEnquiry.id == enquiry_id).first()
    if not enquiry:
        raise HTTPException(status_code=404, detail="Enquiry not found")

    business = enquiry.business
    buyer = enquiry.buyer

    enquiry_dict = {
        "id": enquiry.id,
        "title": enquiry.title,
        "destination_country": enquiry.destination_country,
        "requested_incoterm": enquiry.requested_incoterm,
        "named_place": enquiry.named_place,
        "delivery_deadline_label": enquiry.delivery_deadline_label,
        "proposed_payment_terms": enquiry.proposed_payment_terms,
        "is_demo_scenario": enquiry.is_demo_scenario,
    }
    business_dict = {
        "name": business.name,
        "monthly_capacity_units": business.monthly_capacity_units,
        "existing_commitments_summary": business.existing_commitments_summary,
        "has_gst": business.has_gst,
        "has_iec": business.has_iec,
        "current_packaging": business.current_packaging,
        "notes": business.notes,
    }
    buyer_dict = {
        "company_name": buyer.company_name,
        "contact_name": buyer.contact_name,
        "email": buyer.email,
        "website": buyer.website,
        "phone": buyer.phone,
        "has_website_phone": buyer.has_website_phone,
        "country": buyer.country,
    }
    items_list = [
        {
            "product_name": it.product_name,
            "requested_variant": it.requested_variant,
            "quantity": it.quantity,
            "domestic_base_price_inr": it.domestic_base_price_inr,
            "customization_cost_inr": it.customization_cost_inr,
            "mismatch_note": it.mismatch_note,
        }
        for it in enquiry.items
    ]

    analysis = run_full_enquiry_analysis(enquiry_dict, business_dict, buyer_dict, items_list)

    # Persist BuyerVerificationRecord
    risk_data = analysis["specialist_results"]["buyer_risk"]["structured_data"]
    db.add(BuyerVerificationRecord(
        buyer_id=buyer.id,
        enquiry_id=enquiry.id,
        risk_level=risk_data["risk_level"],
        risk_score=risk_data["risk_score"],
        scoring_criteria=risk_data["scoring_criteria"],
        category_scores=risk_data["category_scores"],
        warning_signs=risk_data["warning_signs"],
        missing_verification=risk_data["missing_verification"],
        recommended_actions=analysis["specialist_results"]["buyer_risk"]["recommendations"],
        safer_payment_alternatives=risk_data["safer_payment_alternatives"],
        verified_facts=risk_data["verified_facts"],
        assumptions=risk_data["assumptions"],
    ))

    # Persist ProductionPlan
    prod_data = analysis["specialist_results"]["production"]["structured_data"]
    db.add(ProductionPlan(
        enquiry_id=enquiry.id,
        total_order_units=prod_data["total_order_units"],
        monthly_capacity_units=prod_data["monthly_capacity_units"],
        committed_units_current_month=prod_data["committed_units_current_month"],
        packing_dispatch_buffer_days=prod_data["packing_dispatch_buffer_days"],
        estimated_days_needed=prod_data["estimated_days_needed"],
        available_days_until_deadline=prod_data["available_days_until_deadline"],
        feasibility_status=prod_data["feasibility_status"],
        bottlenecks=prod_data["bottlenecks"],
        alternatives=prod_data["alternatives"],
        missing_info=analysis["specialist_results"]["production"]["missing_info"],
    ))

    # Persist PackagingPlan
    pack_data = analysis["specialist_results"]["packaging"]["structured_data"]
    db.add(PackagingPlan(
        enquiry_id=enquiry.id,
        current_method=pack_data["current_method"],
        identified_risks=pack_data["identified_risks"],
        recommended_layers=pack_data["recommended_layers"],
        carton_pallet_plan=pack_data["carton_pallet_plan"],
        compliance_questions=pack_data["compliance_questions"],
        disclaimer=pack_data["disclaimer"],
    ))

    # Persist AgentExecutions trace
    for step_trace in analysis["agent_trace"]:
        db.add(AgentExecution(
            enquiry_id=enquiry.id,
            agent_name=step_trace["agent_name"],
            status="completed",
            provider_mode=analysis["provider_mode"],
            input_summary=step_trace["title"],
            output_summary=step_trace["summary_en"],
            trace_data=step_trace,
            duration_ms=step_trace["duration_ms"],
        ))

    # Create Human-in-the-Loop ApprovalRequest if no identical pending one exists
    ap = analysis["approval_payload"]
    existing_pending = (
        db.query(ApprovalRequest)
        .filter(
            ApprovalRequest.enquiry_id == enquiry.id,
            ApprovalRequest.action_type == ap["action_type"],
            ApprovalRequest.status == "PENDING",
        )
        .first()
    )
    if not existing_pending:
        approval = ApprovalRequest(
            enquiry_id=enquiry.id,
            action_type=ap["action_type"],
            title=ap["title"],
            action_description=ap["action_description"],
            relevant_info=ap["relevant_info"],
            risks=ap["risks"],
            expected_consequences=ap["expected_consequences"],
            draft_content=ap["draft_content"],
            draft_content_hi=ap["draft_content_hi"],
            status="PENDING",
        )
        db.add(approval)
        db.flush()
        analysis["approval_request_id"] = approval.id
    else:
        analysis["approval_request_id"] = existing_pending.id

    enquiry.status = "Risks Flagged — Awaiting User Review"
    enquiry.last_analyzed_at = datetime.now(timezone.utc)
    enquiry.analysis_summary = {
        "total_risks": len(analysis["all_risks"]),
        "conflicts_count": len(analysis["conflicts_detected"]),
        "buyer_risk_level": risk_data["risk_level"],
        "production_status": prod_data["feasibility_status"],
    }

    db.add(AuditLog(
        enquiry_id=enquiry.id,
        actor="Export Orchestrator",
        action="FULL_ENQUIRY_ANALYZED",
        details=f"Executed 12-step multi-agent analysis; surfaced {len(analysis['all_risks'])} risk flags and queued HITL approval.",
    ))

    db.commit()
    return analysis


@router.post("/demo/reset")
def reset_demo_scenario(db: Session = Depends(get_db)):
    enquiry_id = seed_demo_data(db, force_reset=True)
    return {"status": "reset_complete", "demo_enquiry_id": enquiry_id}
