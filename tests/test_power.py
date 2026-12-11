"""Power calculation and experiment readout / attribution (ADR 0008, Brief §11.2)."""
from __future__ import annotations

import pandas as pd

from src.config import load_assumptions, load_slos
from src.experiment.attribution import attribute_nudge
from src.experiment.power import sample_size_two_proportions
from src.experiment.readout import experiment_readout


def test_power_sample_size_about_3760():
    n = sample_size_two_proportions(0.30, 0.33)
    assert 3700 <= n <= 3820, n  # Brief §11.2: about 3,760 per arm


def test_readout_decides_on_real_data(generated_data):
    outcomes = pd.read_parquet(generated_data / "outcomes.parquet")
    payments = pd.read_parquet(generated_data / "payments.parquet")
    assignments = pd.read_parquet(generated_data / "experiment_assignments.parquet")
    ai = pd.read_parquet(generated_data / "ai_events.parquet")
    readout = experiment_readout(outcomes, payments, assignments, ai, load_slos())
    assert readout["decision"] in ("ship", "do not ship")
    assert "primary" in readout["reason"] or "p=" in readout["reason"]
    # treatment recovery > control recovery (the assumed lift is present)
    assert readout["primary"]["diff"] > 0


def test_attribution_last_touch_overcredits(generated_data):
    nudges = pd.read_parquet(generated_data / "nudges.parquet")
    a = attribute_nudge(nudges)
    # last-touch credits the baseline too, so it overstates the nudge vs the holdout.
    assert a["last_touch_recovery_rate"] > a["holdout_recovery_rate"]
    assert a["incremental_lift"] > 0
    assert a["over_credited_rate"] > 0


def test_readout_recovers_planted_effect(generated_data):
    """Known-answer test: the effect is planted in config; the readout must recover it.

    The treatment lift is a config value (`experiment.treatment_recovery_lift = +0.03`),
    so a working pipeline must (a) put the planted value inside the estimated CI and
    (b) keep the point estimate within 1pp of it. This is a pipeline check, not a finding.
    """
    outcomes = pd.read_parquet(generated_data / "outcomes.parquet")
    payments = pd.read_parquet(generated_data / "payments.parquet")
    assignments = pd.read_parquet(generated_data / "experiment_assignments.parquet")
    ai = pd.read_parquet(generated_data / "ai_events.parquet")
    planted = load_assumptions()["experiment"]["treatment_recovery_lift"]
    readout = experiment_readout(outcomes, payments, assignments, ai, load_slos())
    lo, hi = readout["primary"]["ci"]
    assert lo <= planted <= hi, f"planted {planted:.4f} not inside CI ({lo:.4f}, {hi:.4f})"
    assert abs(readout["primary"]["diff"] - planted) < 0.01, readout["primary"]["diff"]
