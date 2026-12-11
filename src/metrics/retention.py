"""Retention metrics (ADR 0005, then ADR 0011).

Responsibility: D30 transacting retention for help vs matched non-help users.
Inputs: payments, outcomes DataFrames. Outputs: a two-row retention table matching
sql/q06. The help lift is an ASSUMED config value (R6), not a discovered effect.
"""
from __future__ import annotations

import pandas as pd

ANCHOR_END = pd.Timestamp("2025-02-01")


def d30_retention(payments: pd.DataFrame, outcomes: pd.DataFrame) -> pd.DataFrame:
    """D30 retention: did a user transact again in the follow-up window (>= Feb 1)?"""
    help_users = set(
        outcomes.merge(payments[["journey_id", "user_id"]], on="journey_id", how="left")["user_id"]
    )
    anchor = payments[payments.ts < ANCHOR_END]
    failed_users = set(anchor[anchor.status.isin(["failed", "pending"])]["user_id"])
    followup = set(payments[payments.ts >= ANCHOR_END]["user_id"])
    rows = []
    for grp, cohort in (("help", help_users), ("non_help", failed_users - help_users)):
        d30 = sum(u in followup for u in cohort)
        rows.append({
            "grp": grp,
            "cohort_users": len(cohort),
            "d30_transacting": d30,
            "retention_pct": round(d30 / len(cohort) * 100, 1) if cohort else 0.0,
        })
    return pd.DataFrame(rows)
