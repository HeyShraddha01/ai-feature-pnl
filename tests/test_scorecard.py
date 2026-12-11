"""KPI scorecard sanity checks (ADR 0011)."""
from __future__ import annotations

import pandas as pd

from src.metrics.scorecard import kpi_scorecard


def _read(directory, name):
    return pd.read_parquet(directory / f"{name}.parquet")


def _scorecard(directory) -> pd.DataFrame:
    return kpi_scorecard(
        _read(directory, "payments"), _read(directory, "app_events"),
        _read(directory, "ai_events"), _read(directory, "outcomes"),
        _read(directory, "support_costs"),
    )


def test_scorecard_has_five_categories(generated_data):
    sc = _scorecard(generated_data)
    assert set(sc.category) == {"Adoption", "Experience", "Business impact", "Economics", "Guardrails"}


def test_scorecard_economics_is_internally_consistent(generated_data):
    sc = _scorecard(generated_data).set_index("metric")
    cost = sc.loc["Total AI cost (INR)", "value"]
    resolved_cost = sc.loc["Cost per resolved outcome", "value"]
    value = sc.loc["Value created (INR)", "value"]
    escalation = sc.loc["Escalated-case cost (INR)", "value"]
    margin = sc.loc["Net margin (INR)", "value"]
    assert abs(resolved_cost - 21.8) / 21.8 <= 0.05
    assert abs(margin - (value - cost - escalation)) <= 1.0
    # The full view is deliberately negative: escalation at ₹150 (ADR 0004, TODO(source))
    # exceeds the value avoided. The simple view (₹21,00,000) lives in the worked example.
    assert margin < 0


def test_scorecard_flags_retention_as_assumed(generated_data):
    sc = _scorecard(generated_data)
    row = sc[sc.metric == "D30 retention lift (assumed)"].iloc[0]
    assert "assumed" in row.metric and "assumed" in row.note
