"""Interactive Export Costing, Exchange Rate, Incoterms, and Quotation PDF endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.agents.trade_terms import explain_trade_terms
from app.database import get_db
from app.models import AuditLog, Business, CostBreakdown, ExportEnquiry, Quotation
from app.schemas import CostCalculationRequest
from app.services.costing import calculate_export_costing
from app.services.exchange_rate import fetch_usd_inr_rate
from app.services.pdf_generator import generate_quotation_pdf

router = APIRouter(prefix="/api", tags=["Costing & Trade Terms"])


@router.post("/costing/calculate")
def calculate_costing_endpoint(payload: CostCalculationRequest, db: Session = Depends(get_db)):
    result = calculate_export_costing(payload)

    if payload.save_to_enquiry and payload.enquiry_id:
        enquiry = db.query(ExportEnquiry).filter(ExportEnquiry.id == payload.enquiry_id).first()
        if enquiry:
            q = Quotation(
                enquiry_id=enquiry.id,
                incoterm=result["incoterm"],
                named_place=result["named_place"],
                currency="USD",
                exchange_rate_inr=result["inr_per_usd"],
                exchange_rate_source=result["exchange_rate_source"],
                total_inr_cost=result["totals"]["total_applicable_cost_inr"],
                total_inr_selling=result["totals"]["selling_price_inr"],
                total_usd_selling=result["totals"]["selling_price_usd"],
                desired_margin_pct=payload.desired_margin_pct,
                has_pending_inputs=result["has_pending_inputs"],
                pending_inputs=result["pending_inputs"],
                assumptions=result["assumptions"],
                status="Draft - Pending Inputs & Approval" if result["has_pending_inputs"] else "Draft - Ready for Approval",
            )
            db.add(q)
            db.flush()

            bd = result["breakdown"]
            db.add(CostBreakdown(
                quotation_id=q.id,
                product_name=result["product_name"],
                quantity=result["quantity"],
                base_manufacturing_inr=bd["base_manufacturing_inr"],
                customization_inr=bd["customization_inr"],
                additional_production_inr=bd["additional_production_inr"],
                packaging_inr=bd["packaging_inr"],
                inland_freight_inr=bd["inland_transport_inr"],
                documentation_inr=bd["documentation_inr"],
                port_handling_inr=bd["port_handling_inr"],
                international_freight_inr=bd["international_freight_inr"],
                insurance_inr=bd["insurance_inr"],
                banking_charges_inr=bd["banking_charges_inr"],
                contingency_pct=payload.contingency_pct,
                desired_margin_pct=payload.desired_margin_pct,
                exw_total_inr=result["incoterm_estimates"]["exw_inr"],
                fob_total_inr=result["incoterm_estimates"]["fob_inr"],
                cif_total_inr=result["incoterm_estimates"]["cif_inr"],
                selling_price_inr=result["totals"]["selling_price_inr"],
                selling_price_usd=result["totals"]["selling_price_usd"],
                unit_selling_usd=result["totals"]["per_unit_selling_usd"],
                profit_inr=result["totals"]["profit_inr"],
            ))
            db.add(AuditLog(
                enquiry_id=enquiry.id,
                actor="User",
                action="QUOTATION_CALCULATED",
                details=f"Saved {result['incoterm']} costing estimate for {result['product_name']} (${result['totals']['selling_price_usd']}).",
            ))
            db.commit()
            result["saved_quotation_id"] = q.id

    return result


@router.get("/costing/exchange-rate")
async def get_exchange_rate():
    return await fetch_usd_inr_rate()


@router.post("/costing/pdf")
def export_quotation_pdf(
    payload: CostCalculationRequest,
    proforma: bool = False,
    db: Session = Depends(get_db),
):
    result = calculate_export_costing(payload)
    business = db.query(Business).first()
    enquiry = db.query(ExportEnquiry).filter(ExportEnquiry.id == payload.enquiry_id).first() if payload.enquiry_id else None

    pdf_bytes = generate_quotation_pdf(
        business_name=business.name if business else "Kamala Devi Saharanpur Sheesham Crafts",
        business_location=business.location if business else "Saharanpur, UP, India",
        buyer_company=enquiry.buyer.company_name if (enquiry and enquiry.buyer) else "Prospective Buyer",
        buyer_email=enquiry.buyer.email if (enquiry and enquiry.buyer) else "Pending verification",
        calc_result=result,
        is_proforma=proforma,
        approved=False,
    )
    filename = "exportsaathi-proforma-draft.pdf" if proforma else "exportsaathi-quotation-draft.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/trade-terms")
def get_trade_terms(term: str | None = None):
    return explain_trade_terms(term=term).to_dict()
