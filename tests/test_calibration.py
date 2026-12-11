"""Calibration: the generator hits the Phase 2 targets within tolerance (ADR 0004).

Counts and ₹ figures use a +/-2% relative tolerance; rates use +/-2 percentage points.
The seed is fixed (assumptions.yaml), so these assertions are deterministic.
"""
from __future__ import annotations

import pandas as pd

from src.config import load_assumptions

REL_TOL = 0.02          # counts and currency: +/-2% relative
RATE_TOL = 0.02         # proportions: +/-2 percentage points


def _read(directory, name: str) -> pd.DataFrame:
    return pd.read_parquet(directory / f"{name}.parquet")


def test_failed_pending_screens(generated_data):
    a = load_assumptions()
    payments = _read(generated_data, "payments")
    anchor = payments.ts < pd.Timestamp("2025-02-01")
    screens = (payments.status.isin(["failed", "pending"]) & anchor).sum()
    target = a["volume"]["monthly_payment_attempts"] * (1 - a["volume"]["success_rate"])
    assert abs(screens - target) / target <= REL_TOL, f"screens={screens} vs target={target}"


def test_help_conversations(generated_data):
    a = load_assumptions()
    outcomes = _read(generated_data, "outcomes")
    target = (a["volume"]["monthly_payment_attempts"] * (1 - a["volume"]["success_rate"])
              * a["volume"]["help_entry_rate"])
    assert abs(len(outcomes) - target) / target <= REL_TOL


def test_average_cost_per_conversation(generated_data):
    ai = _read(generated_data, "ai_events")
    outcomes = _read(generated_data, "outcomes")
    avg = ai.cost_inr.sum() / len(outcomes)
    assert abs(avg - 12.0) / 12.0 <= REL_TOL, f"avg cost ₹{avg:.2f} vs ₹12"


def test_resolution_rate_7d(generated_data):
    a = load_assumptions()
    outcomes = _read(generated_data, "outcomes")
    assert abs(outcomes.still_resolved_7d.mean() - a["outcomes"]["resolution_rate_7d"]) <= RATE_TOL


def test_recovery_24h(generated_data):
    a = load_assumptions()
    outcomes = _read(generated_data, "outcomes")
    payments = _read(generated_data, "payments")
    assignments = _read(generated_data, "experiment_assignments")
    j2u = payments[["journey_id", "user_id"]].drop_duplicates()
    m = outcomes.merge(j2u, on="journey_id").merge(assignments[["user_id", "variant"]], on="user_id")
    control = m[m.variant == "control"]
    assert abs(control.recovered_24h.mean() - a["experiment"]["control_recovery"]) <= RATE_TOL
    treatment = m[m.variant == "treatment"]
    expect_treat = a["experiment"]["control_recovery"] + a["experiment"]["treatment_recovery_lift"]
    assert abs(treatment.recovered_24h.mean() - expect_treat) <= RATE_TOL


def test_cost_concentration_top10(generated_data):
    a = load_assumptions()
    ai = _read(generated_data, "ai_events")
    cost_by_journey = ai.groupby("journey_id").cost_inr.sum()
    top10 = cost_by_journey.nlargest(int(0.1 * len(cost_by_journey))).sum() / cost_by_journey.sum()
    lo, hi = a["cost_concentration"]["top10_share_min"], a["cost_concentration"]["top10_share_max"]
    assert lo <= top10 <= hi, f"top10% cost share = {top10:.3f}, expected [{lo}, {hi}]"


def test_wrong_tier_simple_intent(generated_data):
    a = load_assumptions()
    ai = _read(generated_data, "ai_events")
    simple = ai[ai.intent == "status_lookup"]
    wrong = (simple.model_tier == "top").mean()
    assert abs(wrong - a["wrong_tier_simple_intent_rate"]) <= RATE_TOL, f"wrong-tier={wrong:.3f}"
