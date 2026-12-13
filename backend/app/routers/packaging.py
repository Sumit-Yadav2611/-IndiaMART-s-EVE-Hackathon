"""Export Packaging & Logistics Assessment endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.agents.packaging import analyze_packaging
from app.database import get_db
from app.models import AuditLog, PackagingPlan

router = APIRouter(prefix="/api", tags=["Packaging"])


class PackagingRequest(BaseModel):
    enquiry_id: int | None = None
    current_method: str = "Newspaper and jute sacks"
    products_summary: str = "200 brass-inlay wooden boxes, 150 wooden trays, 50 carved wall panels"
    shipping_mode: str = "Unspecified (Sea or Air)"


@router.post("/packaging/assess")
def assess_packaging(payload: PackagingRequest, db: Session = Depends(get_db)):
    result = analyze_packaging(
        current_method=payload.current_method,
        products_summary=payload.products_summary,
        shipping_mode=payload.shipping_mode,
    )
    if payload.enquiry_id:
        sd = result.structured_data
        db.add(PackagingPlan(
            enquiry_id=payload.enquiry_id,
            current_method=sd["current_method"],
            identified_risks=sd["identified_risks"],
            recommended_layers=sd["recommended_layers"],
            carton_pallet_plan=sd["carton_pallet_plan"],
            compliance_questions=sd["compliance_questions"],
            disclaimer=sd["disclaimer"],
        ))
        db.add(AuditLog(
            enquiry_id=payload.enquiry_id,
            actor="Packaging and Logistics Agent",
            action="PACKAGING_ASSESSED",
            details=f"Assessed packaging method '{payload.current_method}'.",
        ))
        db.commit()

    return result.to_dict()
