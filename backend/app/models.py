"""Relational SQLAlchemy ORM models for ExportSaathi AI."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[str] = mapped_column(String(60), default="owner")  # owner | operator | advisor
    email: Mapped[Optional[str]] = mapped_column(String(200), unique=True, nullable=True)
    preferred_language: Mapped[str] = mapped_column(String(10), default="en")  # en | hi
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    businesses: Mapped[List["Business"]] = relationship(back_populates="owner", cascade="all, delete-orphan")


class Business(Base):
    __tablename__ = "businesses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    location: Mapped[str] = mapped_column(String(200), nullable=False)
    craft_category: Mapped[str] = mapped_column(String(120), default="Handcrafted Sheesham Wood Products")
    artisan_count: Mapped[int] = mapped_column(Integer, default=12)
    monthly_capacity_units: Mapped[int] = mapped_column(Integer, default=300)
    existing_commitments_summary: Mapped[str] = mapped_column(Text, default="")
    has_gst: Mapped[bool] = mapped_column(Boolean, default=True)
    gst_number: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    has_iec: Mapped[bool] = mapped_column(Boolean, default=False)
    iec_number: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    current_packaging: Mapped[str] = mapped_column(String(255), default="Newspaper and jute sacks")
    operator_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    owner: Mapped["User"] = relationship(back_populates="businesses")
    products: Mapped[List["Product"]] = relationship(back_populates="business", cascade="all, delete-orphan")
    enquiries: Mapped[List["ExportEnquiry"]] = relationship(back_populates="business", cascade="all, delete-orphan")


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id: Mapped[int] = mapped_column(ForeignKey("businesses.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    sku: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    category: Mapped[str] = mapped_column(String(100), default="Wooden Handicrafts")
    material: Mapped[str] = mapped_column(String(120), default="Sheesham Wood")
    domestic_base_price_inr: Mapped[float] = mapped_column(Float, nullable=False)
    hs_code_note: Mapped[str] = mapped_column(String(200), default="Verify exact HS code under Chapter 44 with customs broker / DGFT")
    image_path: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    description: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    business: Mapped["Business"] = relationship(back_populates="products")
    specifications: Mapped[List["ProductSpecification"]] = relationship(back_populates="product", cascade="all, delete-orphan")


class ProductSpecification(Base):
    __tablename__ = "product_specifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"))
    variant_name: Mapped[str] = mapped_column(String(160), nullable=False)
    customization_cost_inr: Mapped[float] = mapped_column(Float, default=0.0)
    dimensions_cm: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    weight_grams: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    finish_details: Mapped[str] = mapped_column(String(200), default="")
    notes: Mapped[str] = mapped_column(Text, default="")

    product: Mapped["Product"] = relationship(back_populates="specifications")


class Buyer(Base):
    __tablename__ = "buyers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    company_name: Mapped[str] = mapped_column(String(200), nullable=False)
    contact_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    email: Mapped[str] = mapped_column(String(200), nullable=False)
    website: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    country: Mapped[str] = mapped_column(String(100), default="Unspecified")
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    is_free_webmail: Mapped[bool] = mapped_column(Boolean, default=False)
    has_website_phone: Mapped[bool] = mapped_column(Boolean, default=False)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    verifications: Mapped[List["BuyerVerificationRecord"]] = relationship(back_populates="buyer", cascade="all, delete-orphan")
    enquiries: Mapped[List["ExportEnquiry"]] = relationship(back_populates="buyer")


class BuyerVerificationRecord(Base):
    __tablename__ = "buyer_verification_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    buyer_id: Mapped[int] = mapped_column(ForeignKey("buyers.id", ondelete="CASCADE"))
    enquiry_id: Mapped[Optional[int]] = mapped_column(ForeignKey("export_enquiries.id", ondelete="SET NULL"), nullable=True)
    risk_level: Mapped[str] = mapped_column(String(30), default="HIGH")  # LOW | MEDIUM | HIGH | CRITICAL
    risk_score: Mapped[int] = mapped_column(Integer, default=75)  # 0 (safe) to 100 (high risk)
    scoring_criteria: Mapped[dict] = mapped_column(JSON, default=dict)
    category_scores: Mapped[dict] = mapped_column(JSON, default=dict)  # identity, communication, payment, order, documentation, delivery
    warning_signs: Mapped[list] = mapped_column(JSON, default=list)
    missing_verification: Mapped[list] = mapped_column(JSON, default=list)
    recommended_actions: Mapped[list] = mapped_column(JSON, default=list)
    safer_payment_alternatives: Mapped[list] = mapped_column(JSON, default=list)
    verified_facts: Mapped[list] = mapped_column(JSON, default=list)
    assumptions: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    buyer: Mapped["Buyer"] = relationship(back_populates="verifications")


class ExportEnquiry(Base):
    __tablename__ = "export_enquiries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id: Mapped[int] = mapped_column(ForeignKey("businesses.id", ondelete="CASCADE"))
    buyer_id: Mapped[int] = mapped_column(ForeignKey("buyers.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    source_channel: Mapped[str] = mapped_column(String(80), default="Email")
    raw_email_text: Mapped[str] = mapped_column(Text, default="")
    destination_country: Mapped[str] = mapped_column(String(100), default="Unspecified")
    requested_incoterm: Mapped[str] = mapped_column(String(20), default="FOB")
    named_place: Mapped[str] = mapped_column(String(120), default="Nhava Sheva (JNPT) / Mundra (Pending confirmation)")
    delivery_deadline_label: Mapped[str] = mapped_column(String(120), default="Before mid-November")
    target_delivery_date: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    proposed_payment_terms: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(40), default="Needs Analysis")
    is_demo_scenario: Mapped[bool] = mapped_column(Boolean, default=False)
    last_analyzed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    analysis_summary: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    business: Mapped["Business"] = relationship(back_populates="enquiries")
    buyer: Mapped["Buyer"] = relationship(back_populates="enquiries")
    items: Mapped[List["EnquiryItem"]] = relationship(back_populates="enquiry", cascade="all, delete-orphan")
    quotations: Mapped[List["Quotation"]] = relationship(back_populates="enquiry", cascade="all, delete-orphan")
    payment_terms: Mapped[List["PaymentTerm"]] = relationship(back_populates="enquiry", cascade="all, delete-orphan")
    documents: Mapped[List["ExportDocument"]] = relationship(back_populates="enquiry", cascade="all, delete-orphan")
    production_plans: Mapped[List["ProductionPlan"]] = relationship(back_populates="enquiry", cascade="all, delete-orphan")
    packaging_plans: Mapped[List["PackagingPlan"]] = relationship(back_populates="enquiry", cascade="all, delete-orphan")
    readiness_stages: Mapped[List["ReadinessStage"]] = relationship(back_populates="enquiry", cascade="all, delete-orphan")


class EnquiryItem(Base):
    __tablename__ = "enquiry_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[int] = mapped_column(ForeignKey("export_enquiries.id", ondelete="CASCADE"))
    product_id: Mapped[Optional[int]] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"), nullable=True)
    product_name: Mapped[str] = mapped_column(String(160), nullable=False)
    requested_variant: Mapped[str] = mapped_column(String(160), default="Standard")
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    domestic_base_price_inr: Mapped[float] = mapped_column(Float, nullable=False)
    customization_cost_inr: Mapped[float] = mapped_column(Float, default=0.0)
    price_mismatch_detected: Mapped[bool] = mapped_column(Boolean, default=False)
    mismatch_note: Mapped[str] = mapped_column(Text, default="")
    image_reference: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)

    enquiry: Mapped["ExportEnquiry"] = relationship(back_populates="items")


class Quotation(Base):
    __tablename__ = "quotations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[int] = mapped_column(ForeignKey("export_enquiries.id", ondelete="CASCADE"))
    incoterm: Mapped[str] = mapped_column(String(20), default="FOB")
    named_place: Mapped[str] = mapped_column(String(120), default="")
    currency: Mapped[str] = mapped_column(String(10), default="USD")
    exchange_rate_inr: Mapped[float] = mapped_column(Float, default=84.0)
    exchange_rate_source: Mapped[str] = mapped_column(String(120), default="Manual user entry")
    total_inr_cost: Mapped[float] = mapped_column(Float, default=0.0)
    total_inr_selling: Mapped[float] = mapped_column(Float, default=0.0)
    total_usd_selling: Mapped[float] = mapped_column(Float, default=0.0)
    desired_margin_pct: Mapped[float] = mapped_column(Float, default=20.0)
    has_pending_inputs: Mapped[bool] = mapped_column(Boolean, default=True)
    pending_inputs: Mapped[list] = mapped_column(JSON, default=list)
    assumptions: Mapped[list] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(40), default="Draft - Needs Approval")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    enquiry: Mapped["ExportEnquiry"] = relationship(back_populates="quotations")
    cost_breakdowns: Mapped[List["CostBreakdown"]] = relationship(back_populates="quotation", cascade="all, delete-orphan")


class CostBreakdown(Base):
    __tablename__ = "cost_breakdowns"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    quotation_id: Mapped[int] = mapped_column(ForeignKey("quotations.id", ondelete="CASCADE"))
    product_name: Mapped[str] = mapped_column(String(160), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    base_manufacturing_inr: Mapped[float] = mapped_column(Float, default=0.0)
    customization_inr: Mapped[float] = mapped_column(Float, default=0.0)
    additional_production_inr: Mapped[float] = mapped_column(Float, default=0.0)
    packaging_inr: Mapped[float] = mapped_column(Float, default=0.0)
    inland_freight_inr: Mapped[float] = mapped_column(Float, default=0.0)
    documentation_inr: Mapped[float] = mapped_column(Float, default=0.0)
    port_handling_inr: Mapped[float] = mapped_column(Float, default=0.0)
    international_freight_inr: Mapped[float] = mapped_column(Float, default=0.0)
    insurance_inr: Mapped[float] = mapped_column(Float, default=0.0)
    banking_charges_inr: Mapped[float] = mapped_column(Float, default=0.0)
    contingency_pct: Mapped[float] = mapped_column(Float, default=5.0)
    desired_margin_pct: Mapped[float] = mapped_column(Float, default=20.0)
    exw_total_inr: Mapped[float] = mapped_column(Float, default=0.0)
    fob_total_inr: Mapped[float] = mapped_column(Float, default=0.0)
    cif_total_inr: Mapped[float] = mapped_column(Float, default=0.0)
    selling_price_inr: Mapped[float] = mapped_column(Float, default=0.0)
    selling_price_usd: Mapped[float] = mapped_column(Float, default=0.0)
    unit_selling_usd: Mapped[float] = mapped_column(Float, default=0.0)
    profit_inr: Mapped[float] = mapped_column(Float, default=0.0)

    quotation: Mapped["Quotation"] = relationship(back_populates="cost_breakdowns")


class PaymentTerm(Base):
    __tablename__ = "payment_terms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[int] = mapped_column(ForeignKey("export_enquiries.id", ondelete="CASCADE"))
    proposed_terms: Mapped[str] = mapped_column(Text, nullable=False)
    risk_level: Mapped[str] = mapped_column(String(30), default="CRITICAL")
    is_deferred_unsecured: Mapped[bool] = mapped_column(Boolean, default=True)
    analysis_notes: Mapped[str] = mapped_column(Text, default="")
    recommended_terms: Mapped[str] = mapped_column(Text, default="")
    approved_by_human: Mapped[bool] = mapped_column(Boolean, default=False)

    enquiry: Mapped["ExportEnquiry"] = relationship(back_populates="payment_terms")


class ExportDocument(Base):
    __tablename__ = "export_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[int] = mapped_column(ForeignKey("export_enquiries.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(80), default="Customs & Compliance")
    purpose: Mapped[str] = mapped_column(Text, default="")
    requirement_level: Mapped[str] = mapped_column(String(60), default="Potentially Required")
    issuing_authority: Mapped[str] = mapped_column(String(200), default="")
    when_needed: Mapped[str] = mapped_column(String(160), default="")
    verification_source: Mapped[str] = mapped_column(String(255), default="")
    status: Mapped[str] = mapped_column(String(40), default="Not Started")
    evidence_note: Mapped[str] = mapped_column(Text, default="")
    uploaded_file_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    enquiry: Mapped["ExportEnquiry"] = relationship(back_populates="documents")


class ProductionPlan(Base):
    __tablename__ = "production_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[int] = mapped_column(ForeignKey("export_enquiries.id", ondelete="CASCADE"))
    total_order_units: Mapped[int] = mapped_column(Integer, default=0)
    monthly_capacity_units: Mapped[int] = mapped_column(Integer, default=300)
    committed_units_current_month: Mapped[int] = mapped_column(Integer, default=200)
    packing_dispatch_buffer_days: Mapped[int] = mapped_column(Integer, default=7)
    estimated_days_needed: Mapped[int] = mapped_column(Integer, default=0)
    available_days_until_deadline: Mapped[int] = mapped_column(Integer, default=0)
    feasibility_status: Mapped[str] = mapped_column(String(40), default="INFEASIBLE_AS_PROPOSED")
    bottlenecks: Mapped[list] = mapped_column(JSON, default=list)
    alternatives: Mapped[list] = mapped_column(JSON, default=list)
    missing_info: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    enquiry: Mapped["ExportEnquiry"] = relationship(back_populates="production_plans")


class PackagingPlan(Base):
    __tablename__ = "packaging_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[int] = mapped_column(ForeignKey("export_enquiries.id", ondelete="CASCADE"))
    current_method: Mapped[str] = mapped_column(String(200), default="Newspaper and jute sacks")
    identified_risks: Mapped[list] = mapped_column(JSON, default=list)
    recommended_layers: Mapped[list] = mapped_column(JSON, default=list)
    carton_pallet_plan: Mapped[str] = mapped_column(Text, default="")
    compliance_questions: Mapped[list] = mapped_column(JSON, default=list)
    disclaimer: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    enquiry: Mapped["ExportEnquiry"] = relationship(back_populates="packaging_plans")


class ReadinessStage(Base):
    __tablename__ = "readiness_stages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[int] = mapped_column(ForeignKey("export_enquiries.id", ondelete="CASCADE"))
    stage_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="Not Started")
    required_action: Mapped[str] = mapped_column(Text, default="")
    explanation: Mapped[str] = mapped_column(Text, default="")
    responsible_person: Mapped[str] = mapped_column(String(120), default="Pooja / Kamala Devi")
    deadline: Mapped[str] = mapped_column(String(80), default="TBD")
    evidence_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    evidence_note: Mapped[str] = mapped_column(Text, default="")

    enquiry: Mapped["ExportEnquiry"] = relationship(back_populates="readiness_stages")


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[Optional[int]] = mapped_column(ForeignKey("export_enquiries.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(200), default="First Export Consultation")
    language: Mapped[str] = mapped_column(String(10), default="en")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    messages: Mapped[List["Message"]] = relationship(back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id", ondelete="CASCADE"))
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # user | assistant | system
    content: Mapped[str] = mapped_column(Text, nullable=False)
    structured_payload: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    conversation: Mapped["Conversation"] = relationship(back_populates="messages")


class AgentExecution(Base):
    __tablename__ = "agent_executions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[Optional[int]] = mapped_column(ForeignKey("export_enquiries.id", ondelete="SET NULL"), nullable=True)
    conversation_id: Mapped[Optional[int]] = mapped_column(ForeignKey("conversations.id", ondelete="SET NULL"), nullable=True)
    agent_name: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="completed")
    provider_mode: Mapped[str] = mapped_column(String(30), default="demo")
    input_summary: Mapped[str] = mapped_column(Text, default="")
    output_summary: Mapped[str] = mapped_column(Text, default="")
    trace_data: Mapped[dict] = mapped_column(JSON, default=dict)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ApprovalRequest(Base):
    __tablename__ = "approval_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[Optional[int]] = mapped_column(ForeignKey("export_enquiries.id", ondelete="SET NULL"), nullable=True)
    action_type: Mapped[str] = mapped_column(String(80), nullable=False)  # send_email | approve_quotation | commit_delivery | approve_payment_terms
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    action_description: Mapped[str] = mapped_column(Text, nullable=False)
    relevant_info: Mapped[dict] = mapped_column(JSON, default=dict)
    risks: Mapped[list] = mapped_column(JSON, default=list)
    expected_consequences: Mapped[str] = mapped_column(Text, default="")
    draft_content: Mapped[str] = mapped_column(Text, default="")
    draft_content_hi: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(30), default="PENDING")  # PENDING | APPROVED | REJECTED
    reviewer_note: Mapped[str] = mapped_column(Text, default="")
    decided_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    actor: Mapped[str] = mapped_column(String(120), default="System")
    action: Mapped[str] = mapped_column(String(120), nullable=False)
    details: Mapped[str] = mapped_column(Text, default="")
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class UploadedFile(Base):
    __tablename__ = "uploaded_files"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    enquiry_id: Mapped[Optional[int]] = mapped_column(ForeignKey("export_enquiries.id", ondelete="SET NULL"), nullable=True)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(120), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, default=0)
    document_type: Mapped[str] = mapped_column(String(80), default="buyer_enquiry")
    extracted_data: Mapped[dict] = mapped_column(JSON, default=dict)
    validation_findings: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
