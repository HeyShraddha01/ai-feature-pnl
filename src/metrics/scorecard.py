"""KPI scorecard grouped as Adoption, Experience, Business impact, Economics, Guardrails.

Responsibility: produce the one-page KPI scorecard (Brief §7.1). Inputs: payments,
app_events, ai_events, outcomes, support_costs. Outputs: a DataFrame with category,
metric, value and note. ADR 0011.
"""
from __future__ import annotations

import pandas as pd

from src.metrics.engagement import dau_mau, frequency_before_after, help_activation
from src.metrics.retention import d30_retention

ANCHOR_END = pd.Timestamp("2025-02-01")


def kpi_scorecard(
    payments: pd.DataFrame, app_events: pd.DataFrame, ai_events: pd.DataFrame,
    outcomes: pd.DataFrame, support_costs: pd.DataFrame,
) -> pd.DataFrame:
    sc = support_costs.iloc[0]
    n_conv = len(outcomes)
    anchor = payments[payments.ts < ANCHOR_END]
    failed_pending = int(anchor.status.isin(["failed", "pending"]).sum())

    # Economics
    cost_by_journey = ai_events.groupby("journey_id").cost_inr.sum()
    ai_cost = float(ai_events.cost_inr.sum())
    resolved = int(outcomes.still_resolved_7d.sum())
    escalated = int((outcomes.outcome == "escalated").sum())
    abandoned = int((outcomes.outcome == "abandoned").sum())
    value = resolved * float(sc.contact_propensity) * float(sc.human_cost_per_contact)
    escalation_cost = escalated * float(sc.escalation_overhead_cost)
    net_margin = value - ai_cost - escalation_cost

    # Concentration + wrong tier
    top10 = cost_by_journey.nlargest(int(0.1 * len(cost_by_journey))).sum() / cost_by_journey.sum()
    simple = ai_events[ai_events.intent == "status_lookup"]
    wrong_tier = float((simple.model_tier == "top").mean())

    eng = dau_mau(app_events)
    ret = d30_retention(payments, outcomes).set_index("grp")
    help_ret = ret.loc["help", "retention_pct"]
    non_help_ret = ret.loc["non_help", "retention_pct"]

    rows = [
        ("Adoption", "Help entry rate", round(help_entries(n_conv, failed_pending), 3), "share of failed/pending that open help"),
        ("Adoption", "Assistant DAU/MAU", eng["dau_mau_ratio"], "stickiness"),
        ("Adoption", "Help activation", help_activation(outcomes, payments), "share of help users who resolve"),
        ("Experience", "Resolution rate (7-day)", round(resolved / n_conv, 3), "north-star resolution"),
        ("Experience", "Escalation rate", round(escalated / n_conv, 3), "escalated to human"),
        ("Experience", "Abandonment rate", round(abandoned / n_conv, 3), "gave up"),
        ("Experience", "p95 latency (ms)", int(ai_events.latency_ms.quantile(0.95)), "latency guardrail"),
        ("Business impact", "24h recovery (control)", round(float(outcomes.recovered_24h.mean()), 3), "A/B primary"),
        ("Business impact", "D30 retention lift (assumed)", round(help_ret - non_help_ret, 2), "assumed, not causal (R6)"),
        ("Economics", "Total AI cost (INR)", round(ai_cost, 0), "sum of ai_events.cost_inr"),
        ("Economics", "Cost per resolved outcome", round(ai_cost / resolved, 2), "anchor ~21.8"),
        ("Economics", "Value created (INR, avoided)", round(value, 0), "resolved x propensity x human cost"),
        ("Economics", "Escalation overhead cost (INR)", round(escalation_cost, 0), "escalated x overhead (incremental)"),
        ("Economics", "Net margin (INR, incremental)", round(net_margin, 0), "value - AI cost - overhead"),
        ("Guardrails", "Wrong-tier simple intents", round(wrong_tier, 3), "~8% baseline"),
        ("Guardrails", "Top-10% cost share", round(float(top10), 3), "35-45% target"),
    ]
    return pd.DataFrame(rows, columns=["category", "metric", "value", "note"])


def help_entries(n_conv: int, failed_pending: int) -> float:
    return n_conv / failed_pending
