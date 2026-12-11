"""Part B: Screen 1 narrative is a function of the metrics, not hard-coded (ADR 0014)."""
from __future__ import annotations

from app.narrative import compute_screen1, verdict
from src.config import load_assumptions, load_slos


def test_verdict_changes_when_inputs_change():
    a = verdict(1_000, 0.62, "money-lost disputes")
    b = verdict(2_000, 0.62, "money-lost disputes")
    c = verdict(1_000, 0.80, "money-lost disputes")
    d = verdict(1_000, 0.62, "status lookups")
    assert a != b  # recovered count changes the sentence
    assert a != c  # break-even propensity changes the sentence
    assert a != d  # top-intent label changes the sentence


def test_verdict_contains_the_numbers():
    s = verdict(31_500, 0.62, "status lookups")
    assert "31,500" in s
    assert "62%" in s
    assert "status lookups" in s


def test_compute_screen1_produces_expected_keys(generated_data):
    import pandas as pd

    d = {
        "users": pd.read_parquet(generated_data / "users.parquet"),
        "payments": pd.read_parquet(generated_data / "payments.parquet"),
        "app_events": pd.read_parquet(generated_data / "app_events.parquet"),
        "ai_events": pd.read_parquet(generated_data / "ai_events.parquet"),
        "outcomes": pd.read_parquet(generated_data / "outcomes.parquet"),
        "support_costs": pd.read_parquet(generated_data / "support_costs.parquet"),
    }
    s = compute_screen1(d, load_assumptions(), load_slos())
    for key in ("verdict", "recovered_count", "recovery_pct", "ret_help", "ret_non_help",
                "cost_per_resolved", "margin", "break_even_propensity", "top_intent",
                "loop_share", "slo_status"):
        assert key in s, key
    assert "recovers" in s["verdict"]
