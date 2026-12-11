"""The monthly-average P&L hides which intents lose money (ADR 0001 → ADR 0010).

This test is the "simple first, then improved" demonstration for ADR 0001: the monthly
join (total cost / total resolutions ≈ ₹21.8) cannot tell the PM that dispute
conversations cost many times more per resolution than status lookups. The per-journey
join (ADR 0010) reveals it from the same data.
"""
from __future__ import annotations

import pandas as pd

from src.metrics.join import (
    cost_per_resolved_by_intent,
    monthly_average_cost_per_resolved,
)


def _read(directory, name):
    return pd.read_parquet(directory / f"{name}.parquet")


def test_monthly_average_matches_worked_example(generated_data):
    ai = _read(generated_data, "ai_events")
    outcomes = _read(generated_data, "outcomes")
    monthly = monthly_average_cost_per_resolved(ai, outcomes)
    assert abs(monthly - 21.8) / 21.8 <= 0.05, f"monthly cost/resolved = ₹{monthly:.2f}"


def test_per_journey_join_reveals_money_losing_intent(generated_data):
    ai = _read(generated_data, "ai_events")
    outcomes = _read(generated_data, "outcomes")
    monthly = monthly_average_cost_per_resolved(ai, outcomes)
    by_intent = cost_per_resolved_by_intent(ai, outcomes)
    # The monthly average cannot tell these apart; the per-journey join can: dispute
    # costs ~18x a status lookup per resolution, which a single ₹21.8 average hides.
    assert by_intent.loc["dispute_money_lost", "cost_per_resolved"] > 1.5 * monthly, (
        "dispute should cost far more per resolution than the monthly average"
    )
    assert by_intent.loc["status_lookup", "cost_per_resolved"] < 0.5 * monthly, (
        "status lookup should cost far less per resolution than the monthly average"
    )
