"""Pydantic v2 schemas for API requests and responses."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class EnquiryItemIn(BaseModel):
    product_id: Optional[int] = None
    product_name: str = Field(..., min_length=1, max_length=160)
    requested_variant: str = Field(default="Standard", max_length=160)
    quantity: int = Field(..., gt=0, le=1_000_000)
    domestic_base_price_inr: float = Field(..., ge=0)
    customization_cost_inr: float = Field(default=0.0, ge=0)
    image_reference: Optional[str] = None


class BuyerIn(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=200)
    contact_name: Optional[str] = None
    email: str = Field(..., min_length=3, max_length=200)
    website: Optional[str] = None
    phone: Optional[str] = None
    country: str = Field(default="Unspecified", max_length=100)
    city: Optional[str] = None
    has_website_phone: bool = False


class EnquiryCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=220)
    source_channel: str = Field(default="Email", max_length=80)
    raw_email_text: str = Field(default="")
    destination_country: str = Field(default="Unspecified", max_length=100)
    requested_incoterm: str = Field(default="FOB", max_length=20)
    named_place: str = Field(default="Nhava Sheva (JNPT) - Pending confirmation", max_length=120)
    delivery_deadline_label: str = Field(default="Before mid-November", max_length=120)
    target_delivery_date: Optional[str] = None
    proposed_payment_terms: str = Field(default="")
    buyer: BuyerIn
    items: List[EnquiryItemIn] = Field(default_factory=list)


class CostCalculationRequest(BaseModel):
    enquiry_id: Optional[int] = None
    product_name: str = Field(..., min_length=1, max_length=160)
    quantity: int = Field(..., gt=0, le=1_000_000)
    incoterm: str = Field(default="FOB", max_length=20)
    named_place: str = Field(default="Nhava Sheva (JNPT)", max_length=120)
    domestic_base_cost_inr: float = Field(..., ge=0)
    customization_cost_inr: float = Field(default=0.0, ge=0)
    additional_production_cost_inr: float = Field(default=0.0, ge=0)
    packaging_cost_inr: Optional[float] = Field(default=None, ge=0)
    labour_cost_inr: float = Field(default=0.0, ge=0)
    inland_transport_inr: Optional[float] = Field(default=None, ge=0)
    documentation_inr: Optional[float] = Field(default=None, ge=0)
    port_handling_inr: Optional[float] = Field(default=None, ge=0)
    international_freight_inr: Optional[float] = Field(default=None, ge=0)
    insurance_inr: Optional[float] = Field(default=None, ge=0)
    banking_charges_inr: Optional[float] = Field(default=None, ge=0)
    contingency_pct: float = Field(default=5.0, ge=0, le=50)
    desired_margin_pct: float = Field(default=20.0, ge=0, lt=95)
    inr_per_usd: float = Field(default=84.0, gt=0, le=1000)
    exchange_rate_source: str = Field(default="Manual user entry")
    save_to_enquiry: bool = False

    @field_validator("incoterm")
    @classmethod
    def normalize_incoterm(cls, v: str) -> str:
        allowed = {"EXW", "FCA", "FOB", "CFR", "CIF", "DAP", "DDP"}
        upper = v.strip().upper()
        if upper not in allowed:
            raise ValueError(f"Incoterm must be one of {sorted(allowed)}")
        return upper


class BuyerRiskCheckRequest(BaseModel):
    enquiry_id: Optional[int] = None
    company_name: str
    contact_name: Optional[str] = None
    email: str
    website: Optional[str] = None
    phone: Optional[str] = None
    has_website_phone: bool = False
    country: str = "Unspecified"
    proposed_payment_terms: str = ""
    order_quantity: int = Field(default=400, gt=0)
    estimated_order_value_inr: Optional[float] = None
    language: str = "en"


class ProductionCheckRequest(BaseModel):
    enquiry_id: Optional[int] = None
    total_order_units: int = Field(..., gt=0)
    monthly_capacity_units: int = Field(default=300, gt=0)
    committed_units_current_month: int = Field(default=200, ge=0)
    packing_dispatch_buffer_days: int = Field(default=7, ge=0)
    available_days_until_deadline: int = Field(default=45, gt=0)
    existing_commitments_note: str = "October Diwali domestic orders booked"
    language: str = "en"


class DocumentUpdateRequest(BaseModel):
    status: str = Field(..., pattern="^(Not Started|In Progress|Needs Verification|Completed|Blocked)$")
    evidence_note: str = ""
    confirmed_by_user: bool = False


class ReadinessStageUpdate(BaseModel):
    status: str = Field(..., pattern="^(Not Started|In Progress|Needs Verification|Completed|Blocked)$")
    evidence_note: str = ""
    evidence_confirmed: bool = False


class AssistantChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    language: str = Field(default="en", pattern="^(en|hi)$")
    conversation_id: Optional[int] = None
    enquiry_id: Optional[int] = None
    destination_country: Optional[str] = None


class ApprovalCreateRequest(BaseModel):
    enquiry_id: Optional[int] = None
    action_type: str = Field(..., min_length=2, max_length=80)
    title: str = Field(..., min_length=2, max_length=200)
    action_description: str
    relevant_info: Dict[str, Any] = Field(default_factory=dict)
    risks: List[str] = Field(default_factory=list)
    expected_consequences: str = ""
    draft_content: str = ""
    draft_content_hi: str = ""


class ApprovalDecisionRequest(BaseModel):
    decision: str = Field(..., pattern="^(APPROVED|REJECTED)$")
    reviewer_note: str = ""


class EmailDraftRequest(BaseModel):
    enquiry_id: Optional[int] = None
    email_type: str = Field(default="initial_response", pattern="^(initial_response|price_quotation|payment_negotiation|delivery_negotiation|follow_up|document_request)$")
    language: str = Field(default="en", pattern="^(en|hi)$")
    custom_notes: str = ""
    proposed_payment_alternative: str = "50% advance with order confirmation, 50% prior to dispatch (or irrevocable LC at sight)"
    proposed_delivery_timeline: str = "6-8 weeks after order confirmation and advance payment (or split shipment)"
