"""Lending segment sizing reproduces Brief §12 exactly (loans, disbursal, cost per loan)."""
from __future__ import annotations

import pandas as pd

from src.config import load_assumptions
from src.sizing.segments import recommendation, segment_sizing, sizing_sensitivity


def test_approved_loans_exact():
    sizing = segment_sizing(load_assumptions()["lending_segments"])
    assert list(sizing.approved_loans) == [8000, 4500, 1680]


def test_disbursal_exact():
    sizing = segment_sizing(load_assumptions()["lending_segments"])
    assert list(sizing.disbursal_cr) == [120.0, 90.0, 42.0]


def test_ai_cost_per_approved_exact():
    sizing = segment_sizing(load_assumptions()["lending_segments"])
    assert list(sizing.ai_cost_per_approved) == [100.0, 67.0, 143.0]


def test_sensitivity_and_recommendation():
    a = load_assumptions()["lending_segments"]
    sens = sizing_sensitivity(a)
    assert len(sens) == 9  # 3 eligibility x 3 approval
    rec = recommendation(segment_sizing(a))
    assert "risk" in rec.lower() and "product" in rec.lower()
