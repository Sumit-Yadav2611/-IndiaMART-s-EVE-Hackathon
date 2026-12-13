"""Production Feasibility & Capacity Planner endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.production import analyze_production_feasibility
from app.database import get_db
from app.models import AuditLog, ProductionPlan
from app.schemas import ProductionCheckRequest

router = APIRouter(prefix="/api", tags=["Production"])


@router.post("/production/check")
def check_production(payload: ProductionCheckRequest, db: Session = Depends(get_db)):
    result = analyze_production_feasibility(
        total_order_units=payload.total_order_units,
        monthly_capacity_units=payload.monthly_capacity_units,
        committed_units_current_month=payload.committed_units_current_month,
        packing_dispatch_buffer_days=payload.packing_dispatch_buffer_days,
        available_days_until_deadline=payload.available_days_until_deadline,
        existing_commitments_note=payload.existing_commitments_note,
    )

    if payload.enquiry_id:
        sd = result.structured_data
        db.add(ProductionPlan(
            enquiry_id=payload.enquiry_id,
            total_order_units=sd["total_order_units"],
            monthly_capacity_units=sd["monthly_capacity_units"],
            committed_units_current_month=sd["committed_units_current_month"],
            packing_dispatch_buffer_days=sd["packing_dispatch_buffer_days"],
            estimated_days_needed=sd["estimated_days_needed"],
            available_days_until_deadline=sd["available_days_until_deadline"],
            feasibility_status=sd["feasibility_status"],
            bottlenecks=sd["bottlenecks"],
            alternatives=sd["alternatives"],
            missing_info=result.missing_info,
        ))
        db.add(AuditLog(
            enquiry_id=payload.enquiry_id,
            actor="Production Feasibility Agent",
            action="PRODUCTION_CHECKED",
            details=f"Checked {payload.total_order_units} pcs vs {payload.monthly_capacity_units}/mo capacity -> {sd['feasibility_status']}.",
        ))
        db.commit()

    return result.to_dict()
