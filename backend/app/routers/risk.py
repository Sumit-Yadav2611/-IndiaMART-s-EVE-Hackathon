"""Buyer verification & payment risk endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.buyer_risk import analyze_buyer_risk
from app.database import get_db
from app.models import AuditLog, Business, BuyerVerificationRecord, ExportEnquiry
from app.schemas import BuyerRiskCheckRequest

router = APIRouter(prefix="/api", tags=["Buyer Risk"])


@router.post("/risk/check")
def check_buyer_risk(payload: BuyerRiskCheckRequest, db: Session = Depends(get_db)):
    business = db.query(Business).first()
    result = analyze_buyer_risk(
        company_name=payload.company_name,
        email=payload.email,
        website=payload.website,
        phone=payload.phone,
        has_website_phone=payload.has_website_phone,
        country=payload.country,
        proposed_payment_terms=payload.proposed_payment_terms,
        order_quantity=payload.order_quantity,
        estimated_order_value_inr=payload.estimated_order_value_inr,
        has_iec=business.has_iec if business else False,
    )

    if payload.enquiry_id:
        enq = db.query(ExportEnquiry).filter(ExportEnquiry.id == payload.enquiry_id).first()
        if enq and enq.buyer_id:
            sd = result.structured_data
            db.add(BuyerVerificationRecord(
                buyer_id=enq.buyer_id,
                enquiry_id=enq.id,
                risk_level=sd["risk_level"],
                risk_score=sd["risk_score"],
                scoring_criteria=sd["scoring_criteria"],
                category_scores=sd["category_scores"],
                warning_signs=sd["warning_signs"],
                missing_verification=sd["missing_verification"],
                recommended_actions=result.recommendations,
                safer_payment_alternatives=sd["safer_payment_alternatives"],
                verified_facts=sd["verified_facts"],
                assumptions=sd["assumptions"],
            ))
            db.add(AuditLog(
                enquiry_id=enq.id,
                actor="Buyer Risk Intelligence Agent",
                action="BUYER_RISK_CHECKED",
                details=f"Evaluated {payload.company_name}: {sd['risk_level']} ({sd['risk_score']}/100).",
            ))
            db.commit()

    return result.to_dict()
