"""Narrative — Screen 1 text as functions of computed metrics (Part B).

Every sentence the dashboard shows above the fold is generated from the numbers, never
hard-coded. `verdict` is pure so tests can assert the sentence changes when an input
changes. The numbers come from `compute_screen1`.
"""
from __future__ import annotations

import pandas as pd

from src.metrics.engagement import dau_mau
from src.metrics.funnel import funnel_table
from src.metrics.pnl import pnl_table
from src.metrics.retention import d30_retention
from src.metrics.scorecard import kpi_scorecard
from src.metrics.slo import slo_statuses
from src.sizing.segments import segment_sizing

INTENT_LABEL = {
    "status_lookup": "status lookups",
    "failure_explanation": "failure explanations",
    "dispute_money_lost": "money-lost disputes",
    "unclear_repeat": "repeated/unclear intents",
}


def verdict(recovered_count: int, break_even_propensity: float, top_intent_label: str) -> str:
    """One-sentence conclusion, generated from computed numbers."""
    return (
        f"The AI help feature recovers **{recovered_count:,} failed payments a month** "
        f"and pays for itself only when at least **{break_even_propensity:.0%}** of resolved "
        f"users would otherwise have called support; most avoidable cost sits in "
        f"**{top_intent_label}**."
    )


def loop_share(ai_events: pd.DataFrame) -> float:
    """Share of conversations that repeat the same intent at least twice in a row."""
    a = ai_events.sort_values(["journey_id", "turn_number"])
    a = a.assign(prev=a.groupby("journey_id").intent.shift(1))
    repeats = a[a.intent == a.prev].groupby("journey_id").size()
    n_loops = int((repeats >= 2).sum())
    return n_loops / max(a.journey_id.nunique(), 1)


def compute_screen1(d: dict, a: dict, slos: dict) -> dict:
    """Compute every number Screen 1 needs (and the verdict), in one pass."""
    outcomes = d["outcomes"]
    ai = d["ai_events"]
    payments = d["payments"]
    sc = a["support_costs"]
    fixed = a["economics"]["fixed_tooling_cost"]

    conv = len(outcomes)
    resolved = int(outcomes.still_resolved_7d.sum())
    recovered = int(outcomes.recovered_24h.sum())
    recovery_pct = float(outcomes.recovered_24h.mean())
    ai_cost = float(ai.cost_inr.sum())
    cost_per_resolved = ai_cost / resolved
    escalation_rate = float((outcomes.outcome == "escalated").mean())
    avg_cost = ai_cost / conv
    res_rate = resolved / conv

    # Break-even contact propensity (ADR 0013): p* = (cost + overhead + fixed) / value.
    break_even_propensity = (avg_cost + escalation_rate * sc["escalation_overhead_cost"]
                             + fixed / conv) / (res_rate * sc["human_cost_per_contact"])

    # Incremental margin (ADR 0013).
    pnl = pnl_table(ai, outcomes, d["support_costs"], fixed)
    margin = float(pnl["net_margin"])

    # Retention (assumed effect).
    ret = d30_retention(payments, outcomes).set_index("grp")
    ret_help = float(ret.loc["help", "retention_pct"])
    ret_non_help = float(ret.loc["non_help", "retention_pct"])

    # Top cost intent + loop share + concentration.
    cost_by_intent = ai.groupby("intent").cost_inr.sum()
    top_intent = str(cost_by_intent.idxmax())
    top_intent_share = float(cost_by_intent.max() / cost_by_intent.sum())
    loops = loop_share(ai)
    simple = ai[ai.intent == "status_lookup"]
    wrong_tier = float((simple.model_tier == "top").mean()) if len(simple) else 0.0

    # SLO health on the base (no-policy) data.
    status = slo_statuses({
        "cost_per_resolved": cost_per_resolved,
        "resolution_rate_7d": res_rate,
        "recovery_24h": recovery_pct,
        "repeat_contact_rate": float(outcomes.repeat_contact_7d.sum())
                               / max(int((outcomes.outcome == "resolved").sum()), 1),
        "share_capped": 0.0,
    }, slos)

    funnel = funnel_table(payments, outcomes, d["users"])
    dau = dau_mau(d["app_events"])

    return {
        "recovered_count": recovered,
        "recovery_pct": recovery_pct,
        "recovery_target": 0.30,
        "ret_help": ret_help,
        "ret_non_help": ret_non_help,
        "ret_lift": ret_help - ret_non_help,
        "cost_per_resolved": cost_per_resolved,
        "cost_target": 25.0,
        "margin": margin,
        "break_even_propensity": break_even_propensity,
        "top_intent": top_intent,
        "top_intent_label": INTENT_LABEL.get(top_intent, top_intent),
        "top_intent_share": top_intent_share,
        "loop_share": loops,
        "wrong_tier": wrong_tier,
        "dau_mau": float(dau["dau_mau_ratio"]),
        "slo_status": status,
        "funnel": funnel,
        "verdict": verdict(recovered, break_even_propensity,
                           INTENT_LABEL.get(top_intent, top_intent)),
    }


def scorecard(d: dict) -> pd.DataFrame:
    return kpi_scorecard(d["payments"], d["app_events"], d["ai_events"],
                         d["outcomes"], d["support_costs"])


def lending(a: dict) -> pd.DataFrame:
    return segment_sizing(a["lending_segments"], a["lending_ai_check_cost_inr"])


__all__ = ["verdict", "loop_share", "compute_screen1", "scorecard", "lending"]
