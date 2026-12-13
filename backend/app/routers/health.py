"""Health and system status endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.llm_client import llm_client
from app.config import settings
from app.database import get_db
from app.models import Business, ExportEnquiry

router = APIRouter(prefix="/api", tags=["System"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    enquiry_count = db.query(ExportEnquiry).count()
    business_count = db.query(Business).count()
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "ai_mode": llm_client.mode,
        "database": "sqlite_connected",
        "businesses": business_count,
        "enquiries": enquiry_count,
        "eve_runtime": {
            "available": False,
            "mode": "modular_eve_compatible_architecture",
            "note": "Eve CLI/SDK is not installed in this local environment; ExportSaathi uses modular AgentSpec, Skill, ToolDefinition, AgentExecution trace, and HumanApprovalGate patterns ready for Eve integration.",
        },
    }
