"""Payment funnel metrics (ADR 0005, then ADR 0011).

Responsibility: compute failed-payment funnel step counts and conversion rates per
platform. Inputs: payments, outcomes, users DataFrames. Outputs: a per-platform funnel
table matching sql/q01.
"""
from __future__ import annotations

import pandas as pd

ANCHOR_END = pd.Timestamp("2025-02-01")


def funnel_table(payments: pd.DataFrame, outcomes: pd.DataFrame, users: pd.DataFrame) -> pd.DataFrame:
    """Funnel: failed/pending -> help -> resolved_7d -> recovered_24h, per platform."""
    anchor = payments[payments.ts < ANCHOR_END]
    df = anchor.merge(users[["user_id", "platform"]], on="user_id", how="left")
    df = df.merge(outcomes, on="journey_id", how="left")
    df["is_help"] = df["outcome"].notna()
    # `== True` treats the NaN from the left join as False, no fillna/downcast needed.
    df["resolved_7d"] = df["still_resolved_7d"] == True
    df["recovered_24h"] = df["recovered_24h"] == True
    rows = []
    for platform, g in df.groupby("platform"):
        rows.append({
            "platform": platform,
            "failed_pending": int(g.status.isin(["failed", "pending"]).sum()),
            "help_entries": int(g["is_help"].sum()),
            "resolved_7d": int(g["resolved_7d"].sum()),
            "recovered_24h": int(g["recovered_24h"].sum()),
        })
    return pd.DataFrame(rows)
