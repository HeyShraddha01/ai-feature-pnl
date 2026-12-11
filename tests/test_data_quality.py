"""Data-quality checks (Brief §13.2 story 3, ADR 0010): the join key must be reliable."""
from __future__ import annotations

import pandas as pd


def _read(directory, name):
    return pd.read_parquet(directory / f"{name}.parquet")


def test_journey_id_present_on_ai_events(generated_data):
    ai = _read(generated_data, "ai_events")
    coverage = ai.journey_id.notna().mean()
    assert coverage >= 0.99, f"journey_id coverage {coverage:.4f} < 0.99"


def test_every_ai_journey_has_an_outcome(generated_data):
    ai = _read(generated_data, "ai_events")
    outcomes = _read(generated_data, "outcomes")
    orphan_turns = ai[~ai.journey_id.isin(outcomes.journey_id)]
    assert len(orphan_turns) == 0, f"{len(orphan_turns)} AI turns have no outcome"
