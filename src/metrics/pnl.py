"""Unit economics / P&L (Brief §7.2, ADR 0011).

Responsibility: per-feature per-month volume, AI cost, resolved outcomes, cost per
resolved, value, escalated-case cost, net margin and break-even volume; plus the worked
example and sensitivity scenarios. Inputs: ai_events, outcomes, support_costs, and the
fixed tooling cost. Outputs: dicts / DataFrames.
"""
from __future__ import annotations

import pandas as pd

# The worked example from Brief §7.2 — the simple view, escalation NOT counted.
WORKED = dict(conversations=100_000, avg_cost=12.0, resolved=55_000,
              human_cost=60.0, escalation_rate=0.25, escalated_case_cost=150.0)


def unit_model(conversations: float, avg_cost: float, resolved: float, human_cost: float,
               escalation_rate: float, escalated_case_cost: float, fixed_cost: float) -> dict:
    """The core P&L. Returns cost, resolved, value, escalation, margin, cost-per-resolved."""
    cost = conversations * avg_cost
    value = resolved * human_cost
    escalation_cost = conversations * escalation_rate * escalated_case_cost
    margin = value - cost - escalation_cost - fixed_cost
    return {
        "conversations": conversations,
        "ai_cost": cost,
        "resolved": resolved,
        "cost_per_resolved": cost / resolved,
        "value": value,
        "escalation_cost": escalation_cost,
        "net_margin": margin,
    }


def worked_example() -> dict:
    """The Brief §7.2 worked example: escalation ignored -> ₹21,00,000 net margin."""
    w = WORKED
    return unit_model(w["conversations"], w["avg_cost"], w["resolved"], w["human_cost"],
                      0.0, w["escalated_case_cost"], 0.0)


def pnl_table(ai_events: pd.DataFrame, outcomes: pd.DataFrame,
              support_costs: pd.DataFrame, fixed_cost: float) -> dict:
    """The real monthly P&L from data, escalation counted (Brief §7.2 caveat)."""
    sc = support_costs.iloc[0]
    conversations = len(outcomes)
    resolved = int(outcomes.still_resolved_7d.sum())
    escalation_rate = float((outcomes.outcome == "escalated").mean())
    avg_cost = float(ai_events.cost_inr.sum()) / conversations
    return unit_model(conversations, avg_cost, resolved, float(sc.human_cost_per_contact),
                      escalation_rate, float(sc.escalated_case_cost), fixed_cost)


def break_even_volume(avg_cost: float, resolution_rate: float, human_cost: float,
                      escalation_rate: float, escalated_case_cost: float, fixed_cost: float) -> float:
    """Conversations at which net margin crosses zero (contribution per conversation)."""
    contribution = resolution_rate * human_cost - avg_cost - escalation_rate * escalated_case_cost
    if contribution <= 0:
        return float("inf")
    return fixed_cost / contribution


def sensitivity(conversations: float, avg_cost: float, resolved_rate: float, human_cost: float,
                escalation_rate: float, escalated_case_cost: float, fixed_cost: float) -> pd.DataFrame:
    """Tornado: net margin under the Brief §7.2 sensitivity levers."""
    base = unit_model(conversations, avg_cost, conversations * resolved_rate, human_cost,
                      escalation_rate, escalated_case_cost, fixed_cost)
    scenarios = [("Base", base["net_margin"])]
    for label, delta in (("Resolution +10pp", +0.10), ("Resolution -10pp", -0.10)):
        r = unit_model(conversations, avg_cost, conversations * (resolved_rate + delta),
                       human_cost, escalation_rate, escalated_case_cost, fixed_cost)
        scenarios.append((label, r["net_margin"]))
    for label, mult in (("Cost/conversation +30%", 1.30), ("Cost/conversation -30%", 0.70)):
        r = unit_model(conversations, avg_cost * mult, conversations * resolved_rate,
                       human_cost, escalation_rate, escalated_case_cost, fixed_cost)
        scenarios.append((label, r["net_margin"]))
    # Retention value is assumed (R6): monetize the D30 lift from ₹0 upward.
    for label, rv in (("Retention value ₹0", 0.0), ("Retention value ₹5/user", 5.0)):
        r = unit_model(conversations, avg_cost, conversations * resolved_rate,
                       human_cost, escalation_rate, escalated_case_cost, fixed_cost)
        scenarios.append((label, r["net_margin"] + conversations * rv))
    df = pd.DataFrame(scenarios, columns=["scenario", "net_margin"])
    df["delta_vs_base"] = df.net_margin - base["net_margin"]
    return df
