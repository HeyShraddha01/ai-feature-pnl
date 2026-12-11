"""Policy simulation: the ADR 0007 story (global cap cuts disputes; per-intent does not)."""
from __future__ import annotations

import pandas as pd

from src.config import load_policies
from src.simulate.replay import compare_policies, replay_under_policy


def _read(directory, name):
    return pd.read_parquet(directory / f"{name}.parquet")


def test_guardrails_cut_cost(generated_data):
    ai = _read(generated_data, "ai_events")
    outcomes = _read(generated_data, "outcomes")
    cmp = compare_policies(ai, outcomes, load_policies()).set_index("policy")
    assert cmp.loc["P1", "cost"] < cmp.loc["P0", "cost"]
    assert cmp.loc["P2", "cost"] < cmp.loc["P0", "cost"]


def test_per_intent_policy_preserves_resolution_vs_global_cap(generated_data):
    ai = _read(generated_data, "ai_events")
    outcomes = _read(generated_data, "outcomes")
    cmp = compare_policies(ai, outcomes, load_policies()).set_index("policy")
    # P2 (per-intent) resolves strictly more than P1 (global cap).
    assert cmp.loc["P2", "resolution"] > cmp.loc["P1", "resolution"]


def test_global_cap_cuts_dispute_mid_answer(generated_data):
    """ADR 0007: the global cap truncates dispute conversations; the per-intent table does not."""
    ai = _read(generated_data, "ai_events")
    outcomes = _read(generated_data, "outcomes")
    p = load_policies()
    p1 = replay_under_policy(ai, outcomes, "P1", p)
    p2 = replay_under_policy(ai, outcomes, "P2", p)
    d1 = p1[p1.intent == "dispute_money_lost"]
    d2 = p2[p2.intent == "dispute_money_lost"]
    assert d1.capped.mean() > 0.4, "global cap should truncate most dispute conversations"
    assert d2.capped.mean() < 0.1, "per-intent policy should not truncate disputes"
    assert d2.still_resolved_7d.mean() > d1.still_resolved_7d.mean()
