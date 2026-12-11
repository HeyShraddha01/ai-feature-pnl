"""Roadmap, RICE scoring and Jira backlog (Brief §13.3, ADR 0009).

Responsibility: compute the six RICE scores and generate the Jira backlog CSV. Inputs:
the PM-owned item list below. Outputs: a RICE DataFrame and the backlog CSV.
"""
from __future__ import annotations

import pathlib

import pandas as pd

OUT = pathlib.Path(__file__).resolve().parents[2] / "outputs"

EPICS = ["Telemetry", "Analytics", "Guardrails", "Experimentation", "Dashboard", "Lending"]

# The six scored items from v2 Brief §13.3. The telemetry contract is deliberately NOT
# scored — it is a prerequisite, not a user-facing initiative (v2 §13.3 note).
# (item, reach, impact, confidence, effort_person_months)
RICE_ITEMS = [
    ("AI explanation plus one-tap safe retry", 300_000, 2, 0.8, 3),
    ("Loop detection plus human handoff", 100_000, 1, 0.8, 1),
    ("Push nudge when a pending payment settles", 150_000, 1, 0.5, 1),
    ("Tiered model routing by intent", 300_000, 0.5, 0.7, 2),
    ("Hindi and regional-language answers", 120_000, 1, 0.6, 3),
    ("AI document check in lending onboarding", 40_000, 2, 0.5, 4),
]


def rice_score(reach: float, impact: float, confidence: float, effort: float) -> float:
    return reach * impact * confidence / effort


def rice_table() -> pd.DataFrame:
    rows = []
    for item, r, i, c, e in RICE_ITEMS:
        rows.append({
            "item": item, "reach": r, "impact": i,
            "confidence": c, "effort_pm": e, "score": rice_score(r, i, c, e),
        })
    return pd.DataFrame(rows)


# The backlog: one story dict per row. Epic Link uses the epic name (no Jira instance here).
# Aligned to the v2 §13.4 roadmap (Now / Next / Later).
STORIES = [
    {"summary": "Log journey_id on every AI turn and outcome", "epic": "Telemetry",
     "desc": "Emit the telemetry contract fields; journey_id is the cost-to-outcome join key.",
     "accept": "journey_id present on >=99% of AI events; data-quality query passes.",
     "priority": "High", "points": 5, "sprint": "Sprint 1", "labels": "telemetry,privacy"},
    {"summary": "AI explanation plus one-tap safe retry", "epic": "Guardrails",
     "desc": "Explain the failure in plain language and offer a retry only when the debit status is known.",
     "accept": "Failure explanation resolves within 3 turns; retry is hidden while debit status is unknown.",
     "priority": "High", "points": 5, "sprint": "Sprint 1", "labels": "guardrails,ux"},
    {"summary": "Loop detection plus human handoff", "epic": "Guardrails",
     "desc": "Detect repeated same-intent turns and hand the conversation to a human.",
     "accept": "Three same-intent turns trigger handoff; loop share <= 3% SLO.",
     "priority": "High", "points": 3, "sprint": "Sprint 2", "labels": "guardrails"},
    {"summary": "Build the funnel, cohort and P&L scorecard", "epic": "Analytics",
     "desc": "Funnel, D7/D30 retention, DAU/MAU and unit-economics scorecard, reconciled SQL vs Python.",
     "accept": "SQL and Python agree; q02 reproduces ~21.8 cost per resolved.",
     "priority": "High", "points": 8, "sprint": "Sprint 2", "labels": "analytics,sql"},
    {"summary": "Tiered model routing by intent", "epic": "Guardrails",
     "desc": "Route simple intents to the small model behind a canary; keep disputes on top tier.",
     "accept": "Dispute resolution preserved; wrong-tier rate ~0%; cost per resolved SLO green.",
     "priority": "Medium", "points": 5, "sprint": "Sprint 3", "labels": "guardrails,cost"},
    {"summary": "Push nudge when a pending payment settles", "epic": "Experimentation",
     "desc": "Send a settle-nudge and measure it with a holdout for incremental lift.",
     "accept": "Holdout attribution reports incremental recovered payments per 1,000 nudges.",
     "priority": "Medium", "points": 5, "sprint": "Sprint 4", "labels": "experimentation,attribution"},
    {"summary": "Power calculator and A/B readout", "epic": "Experimentation",
     "desc": "Two-proportion sample size and a readout with the ship/no-ship decision rule.",
     "accept": "Power returns ~3,760/arm; readout states a decision and reason.",
     "priority": "Medium", "points": 5, "sprint": "Sprint 4", "labels": "experimentation"},
    {"summary": "Hindi and regional-language answers", "epic": "Dashboard",
     "desc": "Serve answers in Hindi and regional languages for low-literacy users.",
     "accept": "Regional-language answer rate tracked; no English-only drop-off for tier-3 users.",
     "priority": "Low", "points": 8, "sprint": "Sprint 5", "labels": "dashboard,i18n"},
    {"summary": "Funnel-first Streamlit dashboard", "epic": "Dashboard",
     "desc": "Six tabs: Funnel, Retention, Feature P&L, SLOs and Policies, Experiment, Lending.",
     "accept": "Loads in <10s; every tab labelled Synthetic, illustrative.",
     "priority": "Medium", "points": 8, "sprint": "Sprint 5", "labels": "dashboard"},
    {"summary": "AI document check in lending onboarding", "epic": "Lending",
     "desc": "AI document checking for the lending onboarding funnel, sized per segment.",
     "accept": "Reproduces 8,000/4,500/1,680 loans, 120/90/42 cr; names risk sign-off.",
     "priority": "Low", "points": 3, "sprint": "Sprint 6", "labels": "lending"},
]


def jira_stories() -> pd.DataFrame:
    rows = []
    for s in STORIES:
        rows.append({
            "Summary": s["summary"],
            "Issue Type": "Story",
            "Epic Name": s["epic"],
            "Epic Link": s["epic"],
            "Description": s["desc"],
            "Acceptance Criteria": s["accept"],
            "Priority": s["priority"],
            "Story Points": s["points"],
            "Sprint": s["sprint"],
            "Labels": s["labels"],
        })
    return pd.DataFrame(rows)


def write_jira_csv(path: pathlib.Path | None = None) -> pathlib.Path:
    path = path or (OUT / "jira_backlog.csv")
    path.parent.mkdir(parents=True, exist_ok=True)
    jira_stories().to_csv(path, index=False)
    return path
