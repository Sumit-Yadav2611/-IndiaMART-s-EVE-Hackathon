"""Conversational AI Export Assistant with bilingual Hindi/English support & conversation export."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.orchestrator import handle_assistant_query
from app.database import get_db
from app.models import (
    AgentExecution,
    ApprovalRequest,
    AuditLog,
    Business,
    Conversation,
    ExportEnquiry,
    Message,
)
from app.schemas import AssistantChatRequest

router = APIRouter(prefix="/api", tags=["AI Assistant"])


@router.get("/assistant/conversations")
def list_conversations(db: Session = Depends(get_db)):
    convos = db.query(Conversation).order_by(Conversation.id.desc()).all()
    return [
        {
            "id": c.id,
            "enquiry_id": c.enquiry_id,
            "title": c.title,
            "language": c.language,
            "created_at": c.created_at.isoformat(),
            "messages": [
                {
                    "id": m.id,
                    "role": m.role,
                    "content": m.content,
                    "structured_payload": m.structured_payload,
                    "created_at": m.created_at.isoformat(),
                }
                for m in c.messages
            ],
        }
        for c in convos
    ]


@router.post("/assistant/chat")
async def chat_with_assistant(payload: AssistantChatRequest, db: Session = Depends(get_db)):
    business = db.query(Business).first()
    enquiry = None
    if payload.enquiry_id:
        enquiry = db.query(ExportEnquiry).filter(ExportEnquiry.id == payload.enquiry_id).first()
    if not enquiry:
        enquiry = db.query(ExportEnquiry).order_by(ExportEnquiry.id.desc()).first()

    if payload.conversation_id:
        convo = db.query(Conversation).filter(Conversation.id == payload.conversation_id).first()
        if not convo:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        convo = db.query(Conversation).order_by(Conversation.id.desc()).first()
        if not convo:
            convo = Conversation(
                enquiry_id=enquiry.id if enquiry else None,
                title="First Export Consultation",
                language=payload.language,
            )
            db.add(convo)
            db.flush()

    convo.language = payload.language
    db.add(Message(conversation_id=convo.id, role="user", content=payload.message))
    db.flush()

    enquiry_ctx = None
    if enquiry:
        enquiry_ctx = {
            "id": enquiry.id,
            "title": enquiry.title,
            "destination_country": enquiry.destination_country,
            "requested_incoterm": enquiry.requested_incoterm,
            "named_place": enquiry.named_place,
            "proposed_payment_terms": enquiry.proposed_payment_terms,
            "is_demo_scenario": enquiry.is_demo_scenario,
            "buyer": {
                "company_name": enquiry.buyer.company_name,
                "contact_name": enquiry.buyer.contact_name,
                "email": enquiry.buyer.email,
                "website": enquiry.buyer.website,
                "phone": enquiry.buyer.phone,
                "has_website_phone": enquiry.buyer.has_website_phone,
            } if enquiry.buyer else {},
            "items": [
                {
                    "product_name": it.product_name,
                    "requested_variant": it.requested_variant,
                    "quantity": it.quantity,
                    "domestic_base_price_inr": it.domestic_base_price_inr,
                    "customization_cost_inr": it.customization_cost_inr,
                    "mismatch_note": it.mismatch_note,
                }
                for it in enquiry.items
            ],
        }

    business_ctx = {
        "name": business.name,
        "monthly_capacity_units": business.monthly_capacity_units,
        "existing_commitments_summary": business.existing_commitments_summary,
        "has_gst": business.has_gst,
        "has_iec": business.has_iec,
        "current_packaging": business.current_packaging,
    } if business else {}

    result = await handle_assistant_query(
        message=payload.message,
        language=payload.language,
        enquiry_context=enquiry_ctx,
        business_context=business_ctx,
        destination_country=payload.destination_country,
    )

    approval_id = None
    if result["requires_human_approval"] and result["approval_payload"]:
        ap = result["approval_payload"]
        approval = ApprovalRequest(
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
        db.add(approval)
        db.flush()
        approval_id = approval.id
        result["approval_request_id"] = approval_id

    assistant_msg = Message(
        conversation_id=convo.id,
        role="assistant",
        content=result["reply"],
        structured_payload=result,
    )
    db.add(assistant_msg)

    for agent_name in result["routed_agents"]:
        db.add(AgentExecution(
            enquiry_id=enquiry.id if enquiry else None,
            conversation_id=convo.id,
            agent_name=agent_name,
            status="completed",
            provider_mode=result["provider_used"],
            input_summary=payload.message[:200],
            output_summary=result["reply"][:300],
            duration_ms=result["duration_ms"],
        ))

    db.add(AuditLog(
        enquiry_id=enquiry.id if enquiry else None,
        actor="Export Orchestrator",
        action="ASSISTANT_QUERY_HANDLED",
        details=f"Routed to {len(result['routed_agents'])} specialist agent(s) in {payload.language.upper()}.",
    ))

    db.commit()
    return {
        "conversation_id": convo.id,
        "message_id": assistant_msg.id,
        **result,
    }


@router.get("/assistant/conversations/{conversation_id}/export")
def export_conversation(conversation_id: int, db: Session = Depends(get_db)):
    convo = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {
        "conversation_id": convo.id,
        "title": convo.title,
        "language": convo.language,
        "messages": [
            {
                "role": m.role,
                "content": m.content,
                "created_at": m.created_at.isoformat(),
            }
            for m in convo.messages
        ],
    }
