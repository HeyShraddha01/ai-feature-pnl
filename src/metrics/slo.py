"""Economic SLO status (ADR 0006).

Responsibility: turn a metric value into red/amber/green per the SLO config. Inputs: a
dict of actual metric values and config/slos.yaml. Outputs: a status table.
"""
from __future__ import annotations

import pandas as pd


def status_for_slo(slo: dict, value: float) -> str:
    """Return 'green', 'amber' or 'red' for a value against one SLO's rules."""
    target = float(slo["target"])
    if slo["direction"] == "lower_is_better":
        if "amber_buffer_pct" in slo:
            amber_hi = target * (1 + slo["amber_buffer_pct"])
        else:
            amber_hi = target + slo["amber_buffer"]
        if value <= target:
            return "green"
        if value <= amber_hi:
            return "amber"
        return "red"
    # higher_is_better
    amber_lo = target - slo["amber_buffer"]
    if value >= target:
        return "green"
    if value >= amber_lo:
        return "amber"
    return "red"


def slo_statuses(metrics: dict, slos_cfg: dict) -> pd.DataFrame:
    rows = []
    for slo in slos_cfg["slos"]:
        value = metrics[slo["id"]]
        rows.append({
            "slo": slo["id"],
            "name": slo["name"],
            "value": round(float(value), 3),
            "target": slo["target"],
            "status": status_for_slo(slo, value),
        })
    return pd.DataFrame(rows)
