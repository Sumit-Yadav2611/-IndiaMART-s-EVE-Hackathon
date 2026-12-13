"""Eve-compatible modular multi-agent abstractions, confidence taxonomy, and HITL gates."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Dict, List, Optional


class ConfidenceLabel(str, Enum):
    CONFIRMED = "Confirmed"
    USER_PROVIDED = "User-Provided"
    CALCULATED = "Calculated"
    ESTIMATE = "Estimate"
    MISSING = "Missing Information"
    NEEDS_OFFICIAL_VERIFICATION = "Requires Official Verification"


@dataclass
class FactItem:
    label: str
    value: str
    confidence: ConfidenceLabel
    source: str = ""

    def to_dict(self) -> Dict[str, str]:
        return {
            "label": self.label,
            "value": self.value,
            "confidence": self.confidence.value,
            "source": self.source,
        }


@dataclass
class ToolDefinition:
    name: str
    description: str
    handler: Optional[Callable[..., Any]] = None


@dataclass
class AgentSkill:
    name: str
    description: str
    instructions: str


@dataclass
class AgentSpec:
    """Mirrors Eve-style agent capabilities (instructions, skills, tools, HITL gates) without inventing Eve SDK calls."""
    name: str
    role: str
    instructions: str
    skills: List[AgentSkill] = field(default_factory=list)
    tools: List[ToolDefinition] = field(default_factory=list)
    requires_human_approval_for: List[str] = field(default_factory=list)


@dataclass
class AgentResult:
    agent_name: str
    summary_en: str
    summary_hi: str
    risk_flags: List[Dict[str, Any]] = field(default_factory=list)
    facts: List[FactItem] = field(default_factory=list)
    recommendations: List[Dict[str, str]] = field(default_factory=list)
    missing_info: List[str] = field(default_factory=list)
    structured_data: Dict[str, Any] = field(default_factory=dict)
    requires_human_approval: bool = False
    approval_payload: Optional[Dict[str, Any]] = None
    disclaimer: str = (
        "Decision-support guidance only. Verify customs, legal, banking, and regulatory requirements with qualified professionals or official portals (DGFT/ICEGATE/CBIC)."
    )
    executed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_name": self.agent_name,
            "summary_en": self.summary_en,
            "summary_hi": self.summary_hi,
            "risk_flags": self.risk_flags,
            "facts": [f.to_dict() for f in self.facts],
            "recommendations": self.recommendations,
            "missing_info": self.missing_info,
            "structured_data": self.structured_data,
            "requires_human_approval": self.requires_human_approval,
            "approval_payload": self.approval_payload,
            "disclaimer": self.disclaimer,
            "executed_at": self.executed_at,
        }
