"""Agent 6: Production Feasibility Agent."""

from __future__ import annotations

import math
from typing import Any, Dict, List

from app.agents.base import AgentResult, AgentSkill, AgentSpec, ConfidenceLabel, FactItem


PRODUCTION_SPEC = AgentSpec(
    name="Production Feasibility Agent",
    role="Compare total order quantity against monthly artisan capacity, existing domestic Diwali bookings, and export packing buffer.",
    instructions=(
        "Never promise a delivery deadline before checking available capacity and existing orders. "
        "Include export packing, finishing, and dispatch preparation time."
    ),
    skills=[
        AgentSkill(
            name="workshop-capacity-planning",
            description="Artisan capacity & timeline feasibility analyzer",
            instructions="Detect capacity mismatches and propose realistic split-shipment or extended-timeline options.",
        )
    ],
)


def analyze_production_feasibility(
    total_order_units: int = 400,
    monthly_capacity_units: int = 300,
    committed_units_current_month: int = 200,
    packing_dispatch_buffer_days: int = 7,
    available_days_until_deadline: int = 45,
    existing_commitments_note: str = "October already has domestic Diwali orders booked",
) -> AgentResult:
    daily_capacity = monthly_capacity_units / 30.0
    free_capacity_month_1 = max(monthly_capacity_units - committed_units_current_month, 0)

    if total_order_units <= free_capacity_month_1:
        pure_production_days = math.ceil(total_order_units / max(daily_capacity, 0.1))
    else:
        remaining_after_month_1 = total_order_units - free_capacity_month_1
        month_1_days = 30
        additional_days = math.ceil(remaining_after_month_1 / max(daily_capacity, 0.1))
        pure_production_days = month_1_days + additional_days

    # Even without existing orders, 400 / (300/30) = 40 days + buffer
    unconstrained_days = math.ceil(total_order_units / max(daily_capacity, 0.1)) + packing_dispatch_buffer_days
    estimated_total_days = pure_production_days + packing_dispatch_buffer_days

    gap_days = estimated_total_days - available_days_until_deadline

    if estimated_total_days > available_days_until_deadline:
        feasibility_status = "INFEASIBLE_AS_PROPOSED"
    elif estimated_total_days >= available_days_until_deadline - 5:
        feasibility_status = "TIGHT_RISK"
    else:
        feasibility_status = "FEASIBLE"

    risk_flags: List[Dict[str, str]] = []
    bottlenecks: List[str] = []

    if total_order_units > monthly_capacity_units:
        bottlenecks.append(
            f"Order volume ({total_order_units} pcs) exceeds full monthly workshop capacity (~{monthly_capacity_units} pcs/month across 12 artisans)."
        )
    if committed_units_current_month > 0:
        bottlenecks.append(
            f"Existing commitments ({existing_commitments_note}: ~{committed_units_current_month} units) reduce October export capacity to ~{free_capacity_month_1} units."
        )
    bottlenecks.append(
        f"Brass-inlay box work (200 pcs) and export-grade 5-ply/7-ply packaging + customs prep require an extra ~{packing_dispatch_buffer_days} days buffer."
    )

    if feasibility_status != "FEASIBLE":
        risk_flags.append({
            "category": "Production & Delivery",
            "severity": "CRITICAL" if feasibility_status == "INFEASIBLE_AS_PROPOSED" else "HIGH",
            "title": f"Delivery deadline mismatch: Needs ~{estimated_total_days} days vs ~{available_days_until_deadline} days available",
            "detail": (
                f"With {monthly_capacity_units} pcs/month capacity and {existing_commitments_note}, completing {total_order_units} pcs "
                f"(plus {packing_dispatch_buffer_days} days export packing & dispatch prep) takes ~{estimated_total_days} days "
                f"(even with zero other orders it takes ~{unconstrained_days} days). Do NOT commit to 'before mid-November' without renegotiation."
            ),
        })

    alternatives = [
        {
            "option": "Split Shipment (Recommended)",
            "detail": "Dispatch Batch 1 (e.g., 150–200 ready/priority pieces) in mid-to-late November and Batch 2 (remaining pieces) in December.",
        },
        {
            "option": "Realistic Single-Batch Timeline",
            "detail": f"Propose ex-workshop completion in ~{math.ceil(estimated_total_days / 7)}–{math.ceil(estimated_total_days / 7) + 1} weeks after advance payment & final spec confirmation.",
        },
        {
            "option": "Verify Brass-Inlay Artisan Allocation",
            "detail": "Confirm exact daily output of brass-inlay specialists among the 12 artisans before locking dates.",
        },
    ]

    missing_info = [
        "Exact remaining Diwali order piece count & completion date in October",
        "Daily artisan output specifically for brass-inlay boxes vs carved wall panels",
        "Whether buyer accepts air/sea split shipment and exact target port arrival date",
    ]

    facts = [
        FactItem("Total Order Quantity", f"{total_order_units} pieces", ConfidenceLabel.USER_PROVIDED),
        FactItem("Workshop Monthly Capacity", f"~{monthly_capacity_units} pieces/month (12 artisans)", ConfidenceLabel.USER_PROVIDED),
        FactItem("Estimated Timeline (With Existing Commitments)", f"~{estimated_total_days} days (incl. {packing_dispatch_buffer_days}d packing buffer)", ConfidenceLabel.CALCULATED),
        FactItem("Unconstrained Best-Case Timeline", f"~{unconstrained_days} days (if zero Diwali orders)", ConfidenceLabel.CALCULATED),
    ]

    summary_en = (
        f"Production Feasibility: {feasibility_status}. Fulfilling {total_order_units} pieces with ~{monthly_capacity_units}/month capacity "
        f"and existing October Diwali bookings requires ~{estimated_total_days} days (gap of ~{max(gap_days, 0)} days beyond mid-November). "
        "Do NOT promise mid-November delivery; propose a realistic December timeline or split shipment."
    )
    summary_hi = (
        f"उत्पादन क्षमता जांच: {total_order_units} पीस का ऑर्डर मौजूदा क्षमता (~{monthly_capacity_units}/माह) और अक्टूबर के दिवाली ऑर्डर के साथ "
        f"लगभग {estimated_total_days} दिन लेगा (नवंबर मध्य से पहले पूरा करना संभव नहीं है)। कृपया खरीदार को दो किश्तों (Split Shipment) या दिसंबर डिलीवरी का प्रस्ताव दें।"
    )

    return AgentResult(
        agent_name=PRODUCTION_SPEC.name,
        summary_en=summary_en,
        summary_hi=summary_hi,
        risk_flags=risk_flags,
        facts=facts,
        recommendations=[
            {"action": "Do not commit to before mid-November delivery", "reason": "Avoids late-shipment penalties, quality compromises, or buyer disputes."},
            {"action": "Offer a split shipment or 7–8 week timeline from advance receipt", "reason": "Protects Diwali domestic commitments while keeping the export order alive."},
        ],
        missing_info=missing_info,
        structured_data={
            "feasibility_status": feasibility_status,
            "total_order_units": total_order_units,
            "monthly_capacity_units": monthly_capacity_units,
            "committed_units_current_month": committed_units_current_month,
            "free_capacity_month_1": free_capacity_month_1,
            "packing_dispatch_buffer_days": packing_dispatch_buffer_days,
            "estimated_days_needed": estimated_total_days,
            "unconstrained_days_needed": unconstrained_days,
            "available_days_until_deadline": available_days_until_deadline,
            "bottlenecks": bottlenecks,
            "alternatives": alternatives,
            "suggested_buyer_communication": (
                "We are currently completing scheduled domestic festive commitments in October. "
                "To maintain artisan finish quality on the brass-inlay boxes and carved wall panels, "
                "we propose either (a) a split shipment with Batch 1 dispatching in late November and Batch 2 in December, "
                "or (b) full dispatch within 7–8 weeks of advance confirmation."
            ),
        },
    )
