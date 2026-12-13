"""Documentation Center, 12-Stage Export Readiness Tracker, and Checklist PDF endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.agents.documentation import build_documentation_checklist
from app.database import get_db
from app.models import AuditLog, Business, ExportDocument, ExportEnquiry, ReadinessStage
from app.schemas import DocumentUpdateRequest, ReadinessStageUpdate
from app.services.pdf_generator import generate_checklist_pdf
from app.services.readiness import compute_readiness_summary

router = APIRouter(prefix="/api", tags=["Documents & Readiness"])


@router.get("/documents/{enquiry_id}")
def get_documents(enquiry_id: int, destination_country: str | None = None, db: Session = Depends(get_db)):
    enquiry = db.query(ExportEnquiry).filter(ExportEnquiry.id == enquiry_id).first()
    if not enquiry:
        raise HTTPException(status_code=404, detail="Enquiry not found")

    docs = db.query(ExportDocument).filter(ExportDocument.enquiry_id == enquiry_id).all()
    dest = destination_country or enquiry.destination_country
    business = enquiry.business
    guidance = build_documentation_checklist(
        has_gst=business.has_gst if business else True,
        has_iec=business.has_iec if business else False,
        destination_country=dest,
        suspicious_iec_offer_detected=enquiry.is_demo_scenario,
    )

    return {
        "enquiry_id": enquiry_id,
        "destination_country": dest,
        "documents": [
            {
                "id": d.id,
                "name": d.name,
                "category": d.category,
                "purpose": d.purpose,
                "requirement_level": d.requirement_level,
                "issuing_authority": d.issuing_authority,
                "when_needed": d.when_needed,
                "verification_source": d.verification_source,
                "status": d.status,
                "evidence_note": d.evidence_note,
                "uploaded_file_id": d.uploaded_file_id,
            }
            for d in docs
        ],
        "agent_guidance": guidance.to_dict(),
    }


@router.patch("/documents/item/{doc_id}")
def update_document_status(doc_id: int, payload: DocumentUpdateRequest, db: Session = Depends(get_db)):
    doc = db.query(ExportDocument).filter(ExportDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    if payload.status == "Completed" and not (payload.confirmed_by_user or payload.evidence_note.strip() or doc.uploaded_file_id):
        raise HTTPException(
            status_code=400,
            detail="Cannot mark document Completed without evidence note, uploaded proof, or explicit user confirmation.",
        )

    doc.status = payload.status
    if payload.evidence_note:
        doc.evidence_note = payload.evidence_note

    db.add(AuditLog(
        enquiry_id=doc.enquiry_id,
        actor="User",
        action="DOCUMENT_STATUS_UPDATED",
        details=f"Document '{doc.name}' updated to '{payload.status}'.",
    ))
    db.commit()
    return {"id": doc.id, "name": doc.name, "status": doc.status, "evidence_note": doc.evidence_note}


@router.get("/readiness/{enquiry_id}")
def get_readiness(enquiry_id: int, db: Session = Depends(get_db)):
    stages = (
        db.query(ReadinessStage)
        .filter(ReadinessStage.enquiry_id == enquiry_id)
        .order_by(ReadinessStage.stage_number.asc())
        .all()
    )
    if not stages:
        raise HTTPException(status_code=404, detail="Readiness stages not found")

    return {
        "enquiry_id": enquiry_id,
        "summary": compute_readiness_summary(stages),
        "stages": [
            {
                "id": s.id,
                "stage_number": s.stage_number,
                "title": s.title,
                "status": s.status,
                "required_action": s.required_action,
                "explanation": s.explanation,
                "responsible_person": s.responsible_person,
                "deadline": s.deadline,
                "evidence_confirmed": s.evidence_confirmed,
                "evidence_note": s.evidence_note,
            }
            for s in stages
        ],
    }


@router.patch("/readiness/stage/{stage_id}")
def update_readiness_stage(stage_id: int, payload: ReadinessStageUpdate, db: Session = Depends(get_db)):
    stage = db.query(ReadinessStage).filter(ReadinessStage.id == stage_id).first()
    if not stage:
        raise HTTPException(status_code=404, detail="Readiness stage not found")

    if payload.status == "Completed" and not payload.evidence_confirmed:
        raise HTTPException(
            status_code=400,
            detail="Cannot mark stage Completed without explicit evidence confirmation.",
        )

    stage.status = payload.status
    stage.evidence_confirmed = payload.evidence_confirmed
    if payload.evidence_note:
        stage.evidence_note = payload.evidence_note

    db.add(AuditLog(
        enquiry_id=stage.enquiry_id,
        actor="User",
        action="READINESS_STAGE_UPDATED",
        details=f"Stage {stage.stage_number} ({stage.title}) marked '{payload.status}'.",
    ))
    db.commit()
    return {"id": stage.id, "status": stage.status, "evidence_confirmed": stage.evidence_confirmed}


@router.get("/documents/{enquiry_id}/pdf")
def download_checklist_pdf(enquiry_id: int, db: Session = Depends(get_db)):
    enquiry = db.query(ExportEnquiry).filter(ExportEnquiry.id == enquiry_id).first()
    if not enquiry:
        raise HTTPException(status_code=404, detail="Enquiry not found")
    docs = db.query(ExportDocument).filter(ExportDocument.enquiry_id == enquiry_id).all()
    pdf_bytes = generate_checklist_pdf(
        enquiry.title,
        enquiry.destination_country,
        [
            {
                "name": d.name,
                "purpose": d.purpose,
                "requirement_level": d.requirement_level,
                "issuing_authority": d.issuing_authority,
                "status": d.status,
                "verification_source": d.verification_source,
            }
            for d in docs
        ],
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="exportsaathi-document-checklist.pdf"'},
    )
