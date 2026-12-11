"""Lending segment sizing (Brief §12, ADR 0008/0011).

Responsibility: size three merchant lending segments from the eligible → start → approve
funnel, compute disbursal and AI cost per approved loan, and recommend the next segment.
Inputs: config/assumptions.yaml lending_segments. Outputs: a sizing table, a sensitivity
view and a recommendation.
"""
from __future__ import annotations

import pandas as pd

CR = 10_000_000.0  # one crore rupees


def segment_sizing(lending_segments: dict) -> pd.DataFrame:
    rows = []
    for key, s in lending_segments.items():
        started = s["eligible"] * s["start_rate"]
        approved = started * s["approval_rate"]
        disbursal = approved * s["ticket_inr"]
        ai_cost = started * s["ai_check_cost_inr"]
        rows.append({
            "segment": key,
            "name": s["name"],
            "eligible_merchants": s["eligible"],
            "applications_started": started,
            "approved_loans": approved,
            "disbursal_inr": disbursal,
            "disbursal_cr": disbursal / CR,
            "ai_cost_total_inr": ai_cost,
            "ai_cost_per_approved": ai_cost / approved,
            "disbursal_per_ai_inr": disbursal / ai_cost,
        })
    return pd.DataFrame(rows)


def sizing_sensitivity(lending_segments: dict) -> pd.DataFrame:
    """How total approved loans move when eligibility and approval rate are scaled."""
    rows = []
    for elig in (0.8, 1.0, 1.2):
        for appr in (0.8, 1.0, 1.2):
            approved = sum(
                s["eligible"] * elig * s["start_rate"] * s["approval_rate"] * appr
                for s in lending_segments.values()
            )
            disbursal_cr = sum(
                s["eligible"] * elig * s["start_rate"] * s["approval_rate"] * appr * s["ticket_inr"]
                for s in lending_segments.values()
            ) / CR
            rows.append({"eligibility_x": elig, "approval_x": appr,
                         "approved_loans": approved, "disbursal_cr": round(disbursal_cr, 1)})
    return pd.DataFrame(rows)


def recommendation(sizing: pd.DataFrame) -> str:
    biggest = sizing.loc[sizing.disbursal_cr.idxmax()]
    efficient = sizing.loc[sizing.disbursal_per_ai_inr.idxmax()]
    return (
        f"Biggest segment by disbursal: {biggest['name']} (₹{biggest['disbursal_cr']:.0f} cr, "
        f"{biggest['approved_loans']:.0f} loans). "
        f"Most capital-efficient: {efficient['name']} (₹{efficient['disbursal_per_ai_inr']:.0f} "
        f"disbursal per ₹1 of AI check cost vs ₹{biggest['disbursal_per_ai_inr']:.0f} for the biggest). "
        "The two are different questions — 'biggest' is not 'best next'. "
        "Risk sign-off (eligibility and approval criteria) is owned by the lending and bank risk "
        "teams, not product."
    )
