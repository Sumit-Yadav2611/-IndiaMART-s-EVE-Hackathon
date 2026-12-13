"""Human-in-the-Loop Approvals, Email Draft Queue, and Agent Execution Trace endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.reply_writer import draft_business_email
from app.database import get_db
from app.models import AgentExecution, ApprovalRequest, AuditLog, Business, ExportEnquiry
from app.schemas import ApprovalCreateRequest, ApprovalDecisionRequest, EmailDraftRequest

router = APIRouter(prefix="/api", tags=["Approvals & Trace"])


def _serialize_approval(a: ApprovalRequest) -> dict:
    return {
        "id": a.id,
        "enquiry_id": a.enquiry_id,
        "action_type": a.action_type,
        "title": a.title,
        "action_description": a.action_description,
        "relevant_info": a.relevant_info,
        "risks": a.risks,
        "expected_consequences": a.expected_consequences,
        "draft_content": a.draft_content,
        "draft_content_hi": a.draft_content_hi,
        "status": a.status,
        "reviewer_note": a.reviewer_note,
        "decided_at": a.decided_at.isoformat() if a.decided_at else None,
        "created_at": a.created_at.isoformat(),
    }


@router.get("/approvals")
def list_approvals(db: Session = Depends(get_db)):
    rows = db.query(ApprovalRequest).order_by(ApprovalRequest.id.desc()).all()
    return [_serialize_approval(r) for r in rows]


@router.post("/approvals", status_code=201)
def create_approval(payload: ApprovalCreateRequest, db: Session = Depends(get_db)):
    req = ApprovalRequest(
        enquiry_id=payload.enquiry_id,
        action_type=payload.action_type,
        title=payload.title,
        action_description=payload.action_description,
        relevant_info=payload.relevant_info,
        risks=payload.risks,
        expected_consequences=payload.expected_consequences,
        draft_content=payload.draft_content,
        draft_content_hi=payload.draft_content_hi,
        status="PENDING",
    )
    db.add(req)
    db.add(AuditLog(
        enquiry_id=payload.enquiry_id,
        actor="System",
        action="APPROVAL_REQUESTED",
        details=f"Queued '{payload.title}' for explicit human review.",
    ))
    db.commit()
    db.refresh(req)
    return _serialize_approval(req)


@router.post("/approvals/draft-email")
def generate_email_draft_for_approval(payload: EmailDraftRequest, db: Session = Depends(get_db)):
    business = db.query(Business).first()
    enquiry = (
        db.query(ExportEnquiry).filter(ExportEnquiry.id == payload.enquiry_id).first()
        if payload.enquiry_id
        else db.query(ExportEnquiry).order_by(ExportEnquiry.id.desc()).first()
    )
    buyer_company = enquiry.buyer.company_name if (enquiry and enquiry.buyer) else "Oakhaven Home Store"
    buyer_contact = enquiry.buyer.contact_name if (enquiry and enquiry.buyer and enquiry.buyer.contact_name) else "Purchasing Team"
    business_name = business.name if business else "Kamala Devi Saharanpur Sheesham Crafts"

    res = draft_business_email(
        email_type=payload.email_type,
        buyer_company=buyer_company,
        buyer_contact=buyer_contact,
        business_name=business_name,
        proposed_payment_alternative=payload.proposed_payment_alternative,
        proposed_delivery_timeline=payload.proposed_delivery_timeline,
        custom_notes=payload.custom_notes,
    )
    ap = res.approval_payload
    req = ApprovalRequest(
        enquiry_id=enquiry.id if enquiry else None,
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
    db.add(req)
    db.add(AuditLog(
        enquiry_id=enquiry.id if enquiry else None,
        actor="Business Reply Writer Agent",
        action="EMAIL_DRAFT_QUEUED",
        details=f"Drafted '{payload.email_type}' email for {buyer_company}; awaiting human approval.",
    ))
    db.commit()
    db.refresh(req)
    return {
        "approval_request": _serialize_approval(req),
        "agent_result": res.to_dict(),
    }


@router.post("/approvals/{approval_id}/decide")
def decide_approval(approval_id: int, payload: ApprovalDecisionRequest, db: Session = Depends(get_db)):
    req = db.query(ApprovalRequest).filter(ApprovalRequest.id == approval_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Approval request not found")

    req.status = payload.decision
    req.reviewer_note = payload.reviewer_note
    req.decided_at = datetime.now(timezone.utc)

    db.add(AuditLog(
        enquiry_id=req.enquiry_id,
        actor="Human Reviewer (Kamala Devi / Pooja)",
        action=f"APPROVAL_{payload.decision}",
        details=f"{payload.decision} '{req.title}'. Note: {payload.reviewer_note or 'None'}",
    ))
    db.commit()
    db.refresh(req)
    return _serialize_approval(req)


@router.get("/agent-executions")
def list_agent_executions(limit: int = 40, db: Session = Depends(get_db)):
    rows = db.query(AgentExecution).order_by(AgentExecution.id.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "enquiry_id": r.enquiry_id,
            "agent_name": r.agent_name,
            "status": r.status,
            "provider_mode": r.provider_mode,
            "input_summary": r.input_summary,
            "output_summary": r.output_summary,
            "duration_ms": r.duration_ms,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
