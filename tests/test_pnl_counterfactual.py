"""Part A: the full P&L is incremental versus a no-AI baseline (ADR 0013)."""
from __future__ import annotations

from src.metrics.pnl import WORKED, baseline_model, unit_model, worked_example


def test_escalation_uses_overhead_not_full_case_cost():
    w = WORKED
    m = unit_model(w["conversations"], w["avg_cost"], w["resolved"], w["human_cost"],
                   w["escalation_rate"], w["escalation_overhead_cost"],
                   w["contact_propensity"], 100_000.0)
    expected = w["conversations"] * w["escalation_rate"] * w["escalation_overhead_cost"]
    assert abs(m["escalation_cost"] - expected) < 1e-6
    double_counted = w["conversations"] * w["escalation_rate"] * w["escalated_case_cost"]
    assert m["escalation_cost"] < double_counted


def test_propensity_1_and_zero_overhead_equals_simple_minus_fixed():
    w = WORKED
    full = unit_model(w["conversations"], w["avg_cost"], w["resolved"], w["human_cost"],
                      w["escalation_rate"], 0.0, 1.0, 100_000.0)
    simple = worked_example()
    assert abs(full["net_margin"] - (simple["net_margin"] - 100_000.0)) < 1e-6


def test_baseline_escalation_cancels_in_incremental():
    w = WORKED
    b = baseline_model(w["conversations"], w["resolved"], w["human_cost"],
                       w["escalation_rate"], w["escalated_case_cost"], w["contact_propensity"])
    m = unit_model(w["conversations"], w["avg_cost"], w["resolved"], w["human_cost"],
                   w["escalation_rate"], w["escalation_overhead_cost"],
                   w["contact_propensity"], 0.0)
    ai_world = b["human_escalated"] + m["escalation_cost"] + m["ai_cost"]
    assert abs((b["total"] - ai_world) - m["net_margin"]) < 1e-6
