"""Campaign attribution (ADR 0008).

Responsibility: compare last-touch attribution of the settle-nudge with holdout-based
incremental lift. Inputs: the nudges table (with holdout_flag, opened, recovered).
Outputs: last-touch credit vs holdout lift, and incremental recovered payments per
1,000 nudges. Last-touch over-credits because it ignores the holdout baseline.
"""
from __future__ import annotations

import pandas as pd


def attribute_nudge(nudges: pd.DataFrame) -> dict:
    """Return last-touch credit, holdout-based lift, and incremental per 1,000 nudges."""
    sent = nudges[nudges.holdout_flag == False]
    holdout = nudges[nudges.holdout_flag == True]
    opened = sent[sent.opened == True]

    # Last-touch: every recovery among opened nudges is credited to the nudge.
    last_touch_rate = float(opened.recovered.mean()) if len(opened) else 0.0

    # Holdout baseline: recovery among the users who got no nudge.
    holdout_rate = float(holdout.recovered.mean()) if len(holdout) else 0.0

    # Incremental: the recovery the nudge actually caused, above the holdout baseline.
    incremental_lift = last_touch_rate - holdout_rate
    over_credit = holdout_rate  # the share last-touch wrongly credits to the nudge

    return {
        "last_touch_recovery_rate": round(last_touch_rate, 4),
        "holdout_recovery_rate": round(holdout_rate, 4),
        "incremental_lift": round(incremental_lift, 4),
        "over_credited_rate": round(over_credit, 4),
        "incremental_recovered_per_1000": round(incremental_lift * 1000, 1),
        "last_touch_recovered_per_1000": round(last_touch_rate * 1000, 1),
    }
