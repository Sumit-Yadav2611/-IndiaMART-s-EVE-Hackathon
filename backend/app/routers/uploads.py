"""Secure File Upload and Document Intelligence Extraction endpoints."""

from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import AuditLog, Product, UploadedFile
from app.services.document_parser import ALLOWED_EXTENSIONS, parse_and_validate_upload

router = APIRouter(prefix="/api", tags=["Uploads & Document Intelligence"])


@router.get("/uploads")
def list_uploads(db: Session = Depends(get_db)):
    rows = db.query(UploadedFile).order_by(UploadedFile.id.desc()).all()
    return [
        {
            "id": r.id,
            "enquiry_id": r.enquiry_id,
            "original_filename": r.original_filename,
            "content_type": r.content_type,
            "size_bytes": r.size_bytes,
            "document_type": r.document_type,
            "extracted_data": r.extracted_data,
            "validation_findings": r.validation_findings,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.post("/uploads", status_code=201)
async def upload_and_inspect_document(
    file: UploadFile = File(...),
    document_type: str = Form("buyer_enquiry"),
    enquiry_id: int | None = Form(None),
    db: Session = Depends(get_db),
):
    safe_name = Path(file.filename or "upload.txt").name
    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File extension '{ext}' not permitted. Allowed: {sorted(ALLOWED_EXTENSIONS)}",
        )

    content = await file.read()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds {settings.max_upload_size_mb} MB limit.",
        )

    stored_name = f"{uuid.uuid4().hex}_{safe_name}"
    dest_path = Path(settings.upload_dir) / stored_name
    dest_path.write_bytes(content)

    products = db.query(Product).all()
    catalog = [{"name": p.name, "domestic_base_price_inr": p.domestic_base_price_inr} for p in products]

    analysis = parse_and_validate_upload(
        file_bytes=content,
        filename=safe_name,
        document_type=document_type,
        known_catalog=catalog,
    )

    rec = UploadedFile(
        enquiry_id=enquiry_id,
        original_filename=safe_name,
        stored_filename=stored_name,
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(content),
        document_type=document_type,
        extracted_data=analysis["extracted_data"],
        validation_findings=analysis["validation_findings"],
    )
    db.add(rec)
    db.add(AuditLog(
        enquiry_id=enquiry_id,
        actor="Document Intelligence",
        action="FILE_UPLOADED_AND_VALIDATED",
        details=f"Uploaded '{safe_name}' ({document_type}); {len(analysis['validation_findings'])} validation finding(s).",
    ))
    db.commit()
    db.refresh(rec)

    return {
        "id": rec.id,
        "original_filename": rec.original_filename,
        "document_type": rec.document_type,
        "size_bytes": rec.size_bytes,
        "extracted_data": rec.extracted_data,
        "validation_findings": rec.validation_findings,
        "original_file_preserved": True,
    }
