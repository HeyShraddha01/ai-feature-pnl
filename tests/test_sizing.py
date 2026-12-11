"""Lending segment sizing reproduces v2 Brief §12 exactly (loans, disbursal, cost per loan)."""
from __future__ import annotations

import pandas as pd

from src.config import load_assumptions
from src.sizing.segments import recommendation, segment_sizing, sizing_sensitivity


def _sizing():
    a = load_assumptions()
    return segment_sizing(a["lending_segments"], a["lending_ai_check_cost_inr"])


def test_approved_loans_exact():
    assert list(_sizing().approved_loans) == [8000, 4500, 1680]


def test_disbursal_exact():
    assert list(_sizing().disbursal_cr) == [120.0, 90.0, 42.0]


def test_ai_cost_per_approved_matches_v2():
    # v2 §12 quotes 100 / 67 / 143; the underlying values are 100 / 66.67 / 142.86.
    assert list(_sizing().ai_cost_per_approved.round()) == [100.0, 67.0, 143.0]


def test_sensitivity_and_recommendation():
    a = load_assumptions()
    sens = sizing_sensitivity(a["lending_segments"], a["lending_ai_check_cost_inr"])
    assert len(sens) == 9  # 3 eligibility x 3 approval
    rec = recommendation(_sizing())
    assert "risk" in rec.lower() and "product" in rec.lower()
