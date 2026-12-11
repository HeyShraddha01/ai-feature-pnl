"""A/B readout (ADR 0008).

Responsibility: compute the primary metric (24h recovery), secondary metrics, guardrails
and the ship/no-ship decision from experiment data. Inputs: outcomes joined to the
experiment assignment, ai_events for cost/latency, and the SLO config. Outputs: a
readout dict with a decision and its reason.
"""
from __future__ import annotations

import math

import pandas as pd
from scipy import stats

from src.metrics.slo import status_for_slo


def two_proportion_test(x1: int, n1: int, x2: int, n2: int, alpha: float = 0.05) -> dict:
    """Two-proportion z-test: difference, CI and p-value (arm 2 vs arm 1)."""
    p1, p2 = x1 / n1, x2 / n2
    pbar = (x1 + x2) / (n1 + n2)
    se = math.sqrt(pbar * (1 - pbar) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    z_alpha = stats.norm.ppf(1 - alpha / 2)
    diff = p2 - p1
    ci = (diff - z_alpha * se, diff + z_alpha * se)
    return {"p1": p1, "p2": p2, "diff": diff, "ci": ci, "p_value": p_value, "z": z}


def experiment_readout(outcomes: pd.DataFrame, payments: pd.DataFrame,
                       assignments: pd.DataFrame, ai_events: pd.DataFrame,
                       slos_cfg: dict) -> dict:
    """Join journey->user->variant, then compute the readout and decision."""
    j2u = payments[["journey_id", "user_id"]].drop_duplicates()
    cost_by_journey = ai_events.groupby("journey_id").cost_inr.sum().reset_index()
    df = (
        outcomes.merge(j2u, on="journey_id")
        .merge(assignments[["user_id", "variant"]], on="user_id")
        .merge(cost_by_journey, on="journey_id", how="left")
    )
    ctrl = df[df.variant == "control"]
    trt = df[df.variant == "treatment"]

    primary = two_proportion_test(
        int(ctrl.recovered_24h.sum()), len(ctrl),
        int(trt.recovered_24h.sum()), len(trt),
    )
    secondary = {
        "resolution_ctrl": float(ctrl.still_resolved_7d.mean()),
        "resolution_trt": float(trt.still_resolved_7d.mean()),
        "escalation_ctrl": float((ctrl.outcome == "escalated").mean()),
        "escalation_trt": float((trt.outcome == "escalated").mean()),
    }

    # Guardrails: cost SLO (cost per resolved per arm) and p95 latency.
    def _cost_per_resolved(arm):
        resolved = int(arm.still_resolved_7d.sum())
        return float(arm.cost_inr.sum()) / resolved
    cost_slo = next(s for s in slos_cfg["slos"] if s["id"] == "cost_per_resolved")
    latency_guardrail = slos_cfg.get("guardrails", {}).get("p95_latency_ms",
                                                           {"direction": "lower_is_better", "target": 3000.0})
    p95 = float(ai_events.latency_ms.quantile(0.95))

    guardrails = {
        "cost_per_resolved_ctrl": _cost_per_resolved(ctrl),
        "cost_per_resolved_trt": _cost_per_resolved(trt),
        "cost_slo_status": status_for_slo(cost_slo, _cost_per_resolved(trt)),
        "p95_latency_ms": p95,
        "latency_guardrail_status": status_for_slo(latency_guardrail, p95),
        "duplicate_debit_complaints": "not metered in synthetic data (TODO(source))",
        "wrong_answer_rate": "not metered in synthetic data (TODO(source))",
    }

    primary_significant = primary["p_value"] < 0.05 and primary["diff"] > 0
    guardrail_red = any(
        s == "red" for s in (guardrails["cost_slo_status"], guardrails["latency_guardrail_status"])
    )
    decision = "ship" if (primary_significant and not guardrail_red) else "do not ship"
    reason = (
        f"primary {'significant' if primary_significant else 'not significant'} "
        f"(p={primary['p_value']:.3f}, diff={primary['diff']:+.3f}); "
        f"guardrails {'clear' if not guardrail_red else 'RED'}"
    )
    return {"primary": primary, "secondary": secondary, "guardrails": guardrails,
            "decision": decision, "reason": reason, "n_ctrl": len(ctrl), "n_trt": len(trt)}
