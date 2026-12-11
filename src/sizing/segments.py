"""Lending segment sizing (v2 Brief §12, ADR 0008/0011).

Responsibility: size three merchant lending segments from the merchants -> applications
-> completed -> approved funnel, compute disbursal and AI cost per approved loan, and
recommend the next segment. Inputs: config/assumptions.yaml lending_segments and the
flat AI check cost. Outputs: a sizing table, a sensitivity view and a recommendation.
"""
from __future__ import annotations

import pandas as pd

CR = 10_000_000.0  # one crore rupees


def segment_sizing(lending_segments: dict, ai_check_cost_inr: float) -> pd.DataFrame:
    rows = []
    for key, s in lending_segments.items():
        applications = s["merchants"] * s["eligible_share"]
        completed = applications * s["completion_rate"]
        approved = completed * s["approval_rate"]
        disbursal = approved * s["ticket_inr"]
        ai_cost = applications * ai_check_cost_inr
        rows.append({
            "segment": key,
            "name": s["name"],
            "merchants": s["merchants"],
            "applications": applications,
            "completed": completed,
            "approved_loans": approved,
            "disbursal_inr": disbursal,
            "disbursal_cr": disbursal / CR,
            "ai_cost_total_inr": ai_cost,
            "ai_cost_per_approved": ai_cost / approved,
            "disbursal_per_ai_inr": disbursal / ai_cost,
        })
    return pd.DataFrame(rows)


def sizing_sensitivity(lending_segments: dict, ai_check_cost_inr: float) -> pd.DataFrame:
    """How total approved loans move when eligibility and approval rate are scaled."""
    rows = []
    for elig in (0.8, 1.0, 1.2):
        for appr in (0.8, 1.0, 1.2):
            approved = sum(
                s["merchants"] * s["eligible_share"] * elig * s["completion_rate"] * s["approval_rate"] * appr
                for s in lending_segments.values()
            )
            disbursal_cr = sum(
                s["merchants"] * s["eligible_share"] * elig * s["completion_rate"] * s["approval_rate"] * appr * s["ticket_inr"]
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
