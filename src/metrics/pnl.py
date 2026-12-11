"""Unit economics / P&L (Brief §7.2, ADR 0011, ADR 0013).

Responsibility: per-feature per-month volume, AI cost, resolved outcomes, cost per
resolved, value, escalation cost, net margin and break-even volume; plus the worked
example, the no-AI baseline and sensitivity scenarios. Inputs: ai_events, outcomes,
support_costs, and the fixed tooling cost. Outputs: dicts / DataFrames.

ADR 0013 (counterfactual): the full view is measured *incrementally versus a no-AI
baseline*. The escalated_case_cost exists in both worlds and cancels; only the
escalation_overhead_cost (extra handling after a failed AI attempt) is charged to the
AI world, and only contact_propensity of resolved users would otherwise have contacted
support.
"""
from __future__ import annotations

import pandas as pd

# The worked example from Brief §7.2 — the simple view, escalation NOT counted.
WORKED = dict(conversations=100_000, avg_cost=12.0, resolved=55_000,
              human_cost=60.0, escalation_rate=0.25, escalated_case_cost=150.0,
              escalation_overhead_cost=30.0, contact_propensity=0.6)


def unit_model(conversations: float, avg_cost: float, resolved: float, human_cost: float,
               escalation_rate: float, escalation_overhead_cost: float,
               contact_propensity: float, fixed_cost: float) -> dict:
    """Incremental P&L versus the no-AI baseline (ADR 0013).

    value     = resolved x contact_propensity x human_cost          (avoided handling)
    escalation= conversations x escalation_rate x escalation_overhead_cost (incremental)
    margin    = value - ai_cost - escalation - fixed_cost
    """
    ai_cost = conversations * avg_cost
    value = resolved * contact_propensity * human_cost
    escalation_cost = conversations * escalation_rate * escalation_overhead_cost
    margin = value - ai_cost - escalation_cost - fixed_cost
    return {
        "conversations": conversations,
        "ai_cost": ai_cost,
        "resolved": resolved,
        "cost_per_resolved": ai_cost / resolved,
        "value": value,
        "escalation_cost": escalation_cost,
        "net_margin": margin,
    }


def baseline_model(conversations: float, resolved: float, human_cost: float,
                   escalation_rate: float, escalated_case_cost: float,
                   contact_propensity: float) -> dict:
    """The no-AI baseline world: human support handles everything that would come in."""
    human_simple = resolved * contact_propensity * human_cost
    human_escalated = conversations * escalation_rate * escalated_case_cost
    return {"human_simple": human_simple, "human_escalated": human_escalated,
            "total": human_simple + human_escalated}


def worked_example() -> dict:
    """The Brief §7.2 worked example: escalation ignored -> ₹21,00,000 net margin.

    This is the *simple* view (contact_propensity=1, no escalation overhead, no fixed),
    which the brief's worked example uses. The incremental view is `unit_model`.
    """
    w = WORKED
    return unit_model(w["conversations"], w["avg_cost"], w["resolved"], w["human_cost"],
                      0.0, w["escalation_overhead_cost"], 1.0, 0.0)


def pnl_table(ai_events: pd.DataFrame, outcomes: pd.DataFrame,
              support_costs: pd.DataFrame, fixed_cost: float) -> dict:
    """The real monthly incremental P&L from data (ADR 0013)."""
    sc = support_costs.iloc[0]
    conversations = len(outcomes)
    resolved = int(outcomes.still_resolved_7d.sum())
    escalation_rate = float((outcomes.outcome == "escalated").mean())
    avg_cost = float(ai_events.cost_inr.sum()) / conversations
    return unit_model(conversations, avg_cost, resolved, float(sc.human_cost_per_contact),
                      escalation_rate, float(sc.escalation_overhead_cost),
                      float(sc.contact_propensity), fixed_cost)


def break_even_volume(avg_cost: float, resolution_rate: float, human_cost: float,
                      escalation_rate: float, escalation_overhead_cost: float,
                      contact_propensity: float, fixed_cost: float) -> float:
    """Conversations at which incremental net margin crosses zero."""
    contribution = (resolution_rate * contact_propensity * human_cost
                    - avg_cost - escalation_rate * escalation_overhead_cost)
    if contribution <= 0:
        return float("inf")
    return fixed_cost / contribution


def sensitivity(conversations: float, avg_cost: float, resolved_rate: float, human_cost: float,
                escalation_rate: float, escalation_overhead_cost: float,
                contact_propensity: float, fixed_cost: float) -> pd.DataFrame:
    """Tornado: net margin under the ADR 0013 levers (propensity and overhead included)."""
    resolved = conversations * resolved_rate
    base = unit_model(conversations, avg_cost, resolved, human_cost,
                      escalation_rate, escalation_overhead_cost, contact_propensity, fixed_cost)
    scenarios = [("Base", base["net_margin"])]
    for label, delta in (("Resolution +10pp", +0.10), ("Resolution -10pp", -0.10)):
        r = unit_model(conversations, avg_cost, conversations * (resolved_rate + delta),
                       human_cost, escalation_rate, escalation_overhead_cost,
                       contact_propensity, fixed_cost)
        scenarios.append((label, r["net_margin"]))
    for label, mult in (("Cost/conversation +30%", 1.30), ("Cost/conversation -30%", 0.70)):
        r = unit_model(conversations, avg_cost * mult, resolved, human_cost,
                       escalation_rate, escalation_overhead_cost, contact_propensity, fixed_cost)
        scenarios.append((label, r["net_margin"]))
    for label, p in (("Contact propensity 0.3", 0.3), ("Contact propensity 1.0", 1.0)):
        r = unit_model(conversations, avg_cost, resolved, human_cost, escalation_rate,
                       escalation_overhead_cost, p, fixed_cost)
        scenarios.append((label, r["net_margin"]))
    for label, o in (("Overhead ₹0", 0.0), ("Overhead ₹60", 60.0)):
        r = unit_model(conversations, avg_cost, resolved, human_cost, escalation_rate,
                       o, contact_propensity, fixed_cost)
        scenarios.append((label, r["net_margin"]))
    df = pd.DataFrame(scenarios, columns=["scenario", "net_margin"])
    df["delta_vs_base"] = df.net_margin - base["net_margin"]
    return df
