"""Engagement metrics: DAU/MAU, activation and transaction frequency (ADR 0005/0011).

Responsibility: assistant stickiness, help activation, and frequency before vs after a
failure. Inputs: app_events, outcomes, payments. Outputs: small dicts of numbers that
match sql/q07 and sql/q08.
"""
from __future__ import annotations

import pandas as pd

ANCHOR_END = pd.Timestamp("2025-02-01")


def dau_mau(app_events: pd.DataFrame) -> dict:
    help = app_events[app_events.event_name == "help_opened"].copy()
    help["day"] = help.ts.dt.normalize()
    dau = help.groupby("day").user_id.nunique()
    mau = help.user_id.nunique()
    return {
        "avg_dau": round(float(dau.mean()), 0),
        "mau": int(mau),
        "dau_mau_ratio": round(float(dau.mean()) / mau, 3) if mau else 0.0,
    }


def help_activation(outcomes: pd.DataFrame, payments: pd.DataFrame) -> float:
    """Share of help users who reach a resolved outcome (activation)."""
    help_users = set(
        outcomes.merge(payments[["journey_id", "user_id"]], on="journey_id")["user_id"]
    )
    resolved_users = set(
        outcomes[outcomes.still_resolved_7d]
        .merge(payments[["journey_id", "user_id"]], on="journey_id")["user_id"]
    )
    return round(len(resolved_users) / len(help_users), 4) if help_users else 0.0


def frequency_before_after(payments: pd.DataFrame, outcomes: pd.DataFrame) -> dict:
    """Avg transactions per help user, before (anchor month) vs after (follow-up)."""
    help_users = set(
        outcomes.merge(payments[["journey_id", "user_id"]], on="journey_id")["user_id"]
    )
    p = payments[payments.user_id.isin(help_users)]
    before = p[p.ts < ANCHOR_END].groupby("user_id").size()
    after = p[p.ts >= ANCHOR_END].groupby("user_id").size()
    both = before.index.intersection(after.index)
    return {
        "avg_txns_before_failure": round(float(before[both].mean()), 2),
        "avg_txns_after_failure": round(float(after[both].mean()), 2),
    }
