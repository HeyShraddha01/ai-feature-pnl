"""Cost-to-outcome join (ADR 0001, superseded by ADR 0010).

Responsibility: turn per-journey AI cost into "spend per result" by joining cost and
outcome on journey_id. Inputs: ai_events and outcomes DataFrames. Outputs: a per-journey
DataFrame with cost, turns, intent and outcome. ADR 0010.
"""
from __future__ import annotations

import pandas as pd


def monthly_average_cost_per_resolved(ai_events: pd.DataFrame, outcomes: pd.DataFrame) -> float:
    """The simple monthly join (ADR 0001 v1): total cost / total resolutions."""
    total_cost = float(ai_events.cost_inr.sum())
    resolved = int(outcomes.still_resolved_7d.sum())
    return total_cost / resolved


def join_cost_to_outcome(ai_events: pd.DataFrame, outcomes: pd.DataFrame) -> pd.DataFrame:
    """Join each journey's cost to its outcome on journey_id (ADR 0010)."""
    cost = (
        ai_events.groupby("journey_id")
        .agg(
            cost_inr=("cost_inr", "sum"),
            turns=("turn_number", "max"),
            intent=("intent", lambda s: s.mode().iloc[0] if len(s) else None),
        )
        .reset_index()
    )
    return cost.merge(outcomes, on="journey_id", how="inner")


def cost_per_resolved_by_intent(ai_events: pd.DataFrame, outcomes: pd.DataFrame) -> pd.DataFrame:
    """Per-intent cost per resolved outcome; the number the monthly average hides."""
    joined = join_cost_to_outcome(ai_events, outcomes)
    resolved = joined[joined.still_resolved_7d]
    g = resolved.groupby("intent").agg(
        total_cost_inr=("cost_inr", "sum"),
        resolved=("still_resolved_7d", "sum"),
    )
    g["cost_per_resolved"] = g.total_cost_inr / g.resolved
    return g.sort_values("cost_per_resolved", ascending=False)
