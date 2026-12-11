"""Policy replay (ADR 0006, 0007, 0008).

Responsibility: replay the same synthetic conversations under P0 (no guardrails),
P1 (global token cap + loop detection) and P2 (per-intent policy + tiered routing),
re-deriving cost and outcome from config parameters. Inputs: ai_events, outcomes and
config/policies.yaml. Outputs: per-journey results and a P0/P1/P2 comparison table.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

REPLAY_SEED = 42


def _journey_base(ai_events: pd.DataFrame, outcomes: pd.DataFrame) -> pd.DataFrame:
    base = ai_events.groupby("journey_id").agg(
        intent=("intent", "first"),
        turns=("turn_number", "max"),
        cost=("cost_inr", "sum"),
    ).reset_index()
    return base.merge(outcomes, on="journey_id", how="inner")


def _apply_policy(ai: pd.DataFrame, policy: str, sim: dict) -> tuple[pd.DataFrame, pd.Series]:
    """Return (ai with a new_cost column, keep mask)."""
    ai = ai.sort_values(["journey_id", "turn_number"]).copy()
    ai["cum_tokens"] = (
        ai.groupby("journey_id")["input_tokens"].cumsum()
        + ai.groupby("journey_id")["output_tokens"].cumsum()
    )
    ai["new_cost"] = ai["cost_inr"].astype(float)
    if policy == "P0":
        keep = pd.Series(True, index=ai.index)
    elif policy == "P1":
        keep = (ai["cum_tokens"] <= sim["global_token_cap"]) & (
            ai["turn_number"] <= sim["loop_detection_turns"]
        )
    else:  # P2: tiered routing + per-intent caps + loop detection
        reroute = (ai["intent"] == "status_lookup") & (ai["model_tier"] == "top")
        ai.loc[reroute, "new_cost"] = ai.loc[reroute, "new_cost"] * sim["top_to_small_cost_ratio"]
        cap = ai["intent"].map(sim["per_intent_token_cap"])
        keep = (ai["cum_tokens"] <= cap) & (ai["turn_number"] <= sim["loop_detection_turns"])
    return ai, keep


def replay_under_policy(ai_events: pd.DataFrame, outcomes: pd.DataFrame,
                        policy: str, policies_cfg: dict) -> pd.DataFrame:
    """Per-journey results under one policy: new cost, capped flag and adjusted outcome."""
    sim = policies_cfg["simulation"]
    ai, keep = _apply_policy(ai_events, policy, sim)
    kept = ai[keep]
    cost = kept.groupby("journey_id")["new_cost"].sum()
    capped_journeys = set(ai.loc[~keep, "journey_id"])

    base = _journey_base(ai_events, outcomes).copy()
    base["new_cost"] = base["journey_id"].map(cost).fillna(0.0)
    base["capped"] = base["journey_id"].isin(capped_journeys)

    # Truncation degrades the outcome: a share of truncated (would-have-resolved)
    # conversations escalate instead. Per-intent probability from config.
    esc_prob = base["intent"].map(sim["truncation_escalation_prob"]).fillna(0.0)
    rng = np.random.default_rng(REPLAY_SEED)
    to_escalate = base["capped"] & base["still_resolved_7d"] & (rng.random(len(base)) < esc_prob)
    base["outcome"] = base["outcome"].where(~to_escalate, "escalated")
    base["still_resolved_7d"] = base["still_resolved_7d"] & ~to_escalate
    return base


def policy_metrics(base: pd.DataFrame) -> dict:
    n = len(base)
    cost = float(base["new_cost"].sum())
    resolved = int(base["still_resolved_7d"].sum())
    return {
        "cost": cost,
        "cost_per_resolved": cost / resolved,
        "resolution": resolved / n,
        "escalation": float((base["outcome"] == "escalated").mean()),
        "recovery": float(base["recovered_24h"].mean()),
        "share_capped": float(base["capped"].mean()),
    }


def compare_policies(ai_events: pd.DataFrame, outcomes: pd.DataFrame,
                     policies_cfg: dict) -> pd.DataFrame:
    rows = []
    for policy in ("P0", "P1", "P2"):
        base = replay_under_policy(ai_events, outcomes, policy, policies_cfg)
        row = policy_metrics(base)
        row["policy"] = policy
        rows.append(row)
    return pd.DataFrame(rows)[["policy", "cost", "cost_per_resolved", "resolution",
                               "escalation", "recovery", "share_capped"]]


def sensitivity_dispute_cutoff(ai_events: pd.DataFrame, outcomes: pd.DataFrame,
                               policies_cfg: dict) -> pd.DataFrame:
    """Vary dispute truncation-escalation to see whether P1 still beats P2 on resolution.

    This is the assumption that can flip the P1-vs-P2 ranking (ADR 0007 sensitivity).
    """
    rows = []
    for esc in (0.1, 0.3, 0.6, 0.9):
        cfg = _with_dispute_escalation(policies_cfg, esc)
        cmp = compare_policies(ai_events, outcomes, cfg).set_index("policy")
        rows.append({
            "dispute_escalation_prob": esc,
            "P1_resolution": cmp.loc["P1", "resolution"],
            "P2_resolution": cmp.loc["P2", "resolution"],
            "P2_beats_P1": cmp.loc["P2", "resolution"] > cmp.loc["P1", "resolution"],
        })
    return pd.DataFrame(rows)


def _with_dispute_escalation(policies_cfg: dict, value: float) -> dict:
    import copy

    cfg = copy.deepcopy(policies_cfg)
    cfg["simulation"]["truncation_escalation_prob"]["dispute_money_lost"] = value
    return cfg
