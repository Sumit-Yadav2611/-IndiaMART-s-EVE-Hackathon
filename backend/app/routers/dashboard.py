"""Dashboard metrics grounded strictly in SQLite records."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.llm_client import llm_client
from app.database import get_db
from app.models import (
    ApprovalRequest,
    AuditLog,
    Business,
    BuyerVerificationRecord,
    ExportDocument,
    ExportEnquiry,
    ProductionPlan,
    ReadinessStage,
)
from app.services.readiness import compute_readiness_summary

router = APIRouter(prefix="/api", tags=["Dashboard"])


@router.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    business = db.query(Business).first()
    enquiries = db.query(ExportEnquiry).order_by(ExportEnquiry.id.desc()).all()
    primary_enquiry = enquiries[0] if enquiries else None

    stages = []
    docs = []
    latest_risk = None
    latest_prod = None
    if primary_enquiry:
        stages = (
            db.query(ReadinessStage)
            .filter(ReadinessStage.enquiry_id == primary_enquiry.id)
            .order_by(ReadinessStage.stage_number.asc())
            .all()
        )
        docs = db.query(ExportDocument).filter(ExportDocument.enquiry_id == primary_enquiry.id).all()
        latest_risk = (
            db.query(BuyerVerificationRecord)
            .filter(BuyerVerificationRecord.enquiry_id == primary_enquiry.id)
            .order_by(BuyerVerificationRecord.id.desc())
            .first()
        )
        latest_prod = (
            db.query(ProductionPlan)
            .filter(ProductionPlan.enquiry_id == primary_enquiry.id)
            .order_by(ProductionPlan.id.desc())
            .first()
        )

    readiness = compute_readiness_summary(stages)
    pending_approvals = db.query(ApprovalRequest).filter(ApprovalRequest.status == "PENDING").all()
    recent_logs = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(10).all()

    docs_completed = sum(1 for d in docs if d.status == "Completed")
    docs_blocked = sum(1 for d in docs if d.status == "Blocked")
    docs_needs_verif = sum(1 for d in docs if d.status == "Needs Verification")

    high_risk_alerts = []
    if business and not business.has_iec:
        high_risk_alerts.append({
            "severity": "CRITICAL",
            "title": "IEC Missing & ₹15,000 Website Warning",
            "detail": "Business has GST but no DGFT IEC. Official IEC fee is ₹500 on dgft.gov.in — avoid ₹15,000 '24-hour' websites.",
        })
    if primary_enquiry:
        for item in primary_enquiry.items:
            if item.price_mismatch_detected:
                high_risk_alerts.append({
                    "severity": "CRITICAL",
                    "title": f"Customization Mismatch: {item.product_name}",
                    "detail": item.mismatch_note or "Customization cost exceeds plain domestic price.",
                })
        if "60 days" in (primary_enquiry.proposed_payment_terms or "").lower() or "after receiving" in (primary_enquiry.proposed_payment_terms or "").lower():
            high_risk_alerts.append({
                "severity": "CRITICAL",
                "title": "Unsecured Deferred Payment Proposed",
                "detail": f"Buyer proposed: '{primary_enquiry.proposed_payment_terms}'. Do not ship without advance/LC.",
            })
        if latest_prod and latest_prod.feasibility_status != "FEASIBLE":
            high_risk_alerts.append({
                "severity": "HIGH",
                "title": "Production Capacity Mismatch",
                "detail": f"{latest_prod.total_order_units} pcs ordered vs ~{latest_prod.monthly_capacity_units}/month capacity with October Diwali commitments.",
            })

    return {
        "ai_mode": llm_client.mode,
        "business": {
            "id": business.id,
            "name": business.name,
            "location": business.location,
            "artisan_count": business.artisan_count,
            "monthly_capacity_units": business.monthly_capacity_units,
            "has_gst": business.has_gst,
            "has_iec": business.has_iec,
            "current_packaging": business.current_packaging,
            "operator_name": business.operator_name,
            "existing_commitments_summary": business.existing_commitments_summary,
        } if business else None,
        "readiness": readiness,
        "active_enquiries_count": len(enquiries),
        "enquiries_summary": [
            {
                "id": e.id,
                "title": e.title,
                "buyer_name": e.buyer.company_name if e.buyer else "Unknown",
                "status": e.status,
                "total_pieces": sum(i.quantity for i in e.items),
                "delivery_deadline_label": e.delivery_deadline_label,
                "is_demo_scenario": e.is_demo_scenario,
                "last_analyzed_at": e.last_analyzed_at.isoformat() if e.last_analyzed_at else None,
            }
            for e in enquiries
        ],
        "pending_approvals_count": len(pending_approvals),
        "pending_actions": [
            {
                "id": a.id,
                "title": a.title,
                "action_type": a.action_type,
                "created_at": a.created_at.isoformat(),
            }
            for a in pending_approvals
        ],
        "high_risk_alerts": high_risk_alerts,
        "documentation_progress": {
            "total": len(docs),
            "completed": docs_completed,
            "blocked": docs_blocked,
            "needs_verification": docs_needs_verif,
        },
        "production_readiness": {
            "status": latest_prod.feasibility_status if latest_prod else "Pending Capacity Check",
            "total_order_units": latest_prod.total_order_units if latest_prod else (sum(i.quantity for i in primary_enquiry.items) if primary_enquiry else 0),
            "monthly_capacity_units": business.monthly_capacity_units if business else 300,
            "estimated_days_needed": latest_prod.estimated_days_needed if latest_prod else None,
        },
        "buyer_risk_snapshot": {
            "risk_level": latest_risk.risk_level,
            "risk_score": latest_risk.risk_score,
        } if latest_risk else None,
        "recent_activity": [
            {
                "id": log.id,
                "actor": log.actor,
                "action": log.action,
                "details": log.details,
                "created_at": log.created_at.isoformat(),
            }
            for log in recent_logs
        ],
    }
