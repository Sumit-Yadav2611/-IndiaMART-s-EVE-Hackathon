"""Transparent 12-stage Export Readiness Score calculator."""

from __future__ import annotations

from typing import Any, Dict, List

from app.models import ReadinessStage


STATUS_WEIGHTS = {
    "Completed": 1.0,
    "In Progress": 0.5,
    "Needs Verification": 0.25,
    "Blocked": 0.0,
    "Not Started": 0.0,
}


def compute_readiness_summary(stages: List[ReadinessStage]) -> Dict[str, Any]:
    if not stages:
        return {
            "score_pct": 0,
            "completed_count": 0,
            "in_progress_count": 0,
            "blocked_count": 0,
            "needs_verification_count": 0,
            "not_started_count": 0,
            "total_stages": 0,
            "criteria_note": "No readiness stages initialized yet.",
        }

    total = len(stages)
    earned = 0.0
    counts = {
        "Completed": 0,
        "In Progress": 0,
        "Needs Verification": 0,
        "Blocked": 0,
        "Not Started": 0,
    }
    for stage in stages:
        # Never count Completed without confirmed evidence
        effective_status = stage.status
        if effective_status == "Completed" and not stage.evidence_confirmed:
            effective_status = "Needs Verification"
        counts[effective_status] = counts.get(effective_status, 0) + 1
        earned += STATUS_WEIGHTS.get(effective_status, 0.0)

    score_pct = round((earned / total) * 100)
    return {
        "score_pct": score_pct,
        "completed_count": counts["Completed"],
        "in_progress_count": counts["In Progress"],
        "blocked_count": counts["Blocked"],
        "needs_verification_count": counts["Needs Verification"],
        "not_started_count": counts["Not Started"],
        "total_stages": total,
        "criteria_note": (
            "Transparent formula: Completed (with confirmed evidence) = 100%, In Progress = 50%, "
            "Needs Verification = 25%, Blocked / Not Started = 0%, averaged across all 12 export stages."
        ),
    }
