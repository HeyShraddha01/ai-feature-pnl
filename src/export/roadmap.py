"""Roadmap, RICE scoring and Jira backlog (Brief §13.3, ADR 0009).

Responsibility: compute the six RICE scores and generate the Jira backlog CSV. Inputs:
the PM-owned item list below. Outputs: a RICE DataFrame and the backlog CSV.
"""
from __future__ import annotations

import pathlib

import pandas as pd

OUT = pathlib.Path(__file__).resolve().parents[2] / "outputs"

EPICS = ["Telemetry", "Analytics", "Guardrails", "Experimentation", "Dashboard", "Lending"]

# (epic, summary, reach, impact, confidence, effort_person_months)
RICE_ITEMS = [
    ("Telemetry", "Instrument the telemetry contract and the journey_id join", 400_000, 3, 0.8, 6),
    ("Analytics", "Build the funnel, cohort and P&L scorecard", 400_000, 2, 0.8, 8),
    ("Guardrails", "Ship tiered routing and the guardrail policy table", 50_000, 3, 0.5, 1),
    ("Experimentation", "Stand up the A/B framework and holdout attribution", 70_000, 3, 0.5, 2),
    ("Dashboard", "Build the funnel-first dashboard and SLO tiles", 24_000, 2, 0.5, 1),
    ("Lending", "Expand lending to the mid-volume merchant segment", 20_000, 1, 0.5, 1),
]


def rice_score(reach: float, impact: float, confidence: float, effort: float) -> float:
    return reach * impact * confidence / effort


def rice_table() -> pd.DataFrame:
    rows = []
    for epic, summary, r, i, c, e in RICE_ITEMS:
        rows.append({
            "epic": epic, "summary": summary, "reach": r, "impact": i,
            "confidence": c, "effort_pm": e, "score": rice_score(r, i, c, e),
        })
    return pd.DataFrame(rows)


# The backlog: one story dict per row. Epic Link uses the epic name (no Jira instance here).
STORIES = [
    {"summary": "Log journey_id on every AI turn and outcome", "epic": "Telemetry",
     "desc": "Emit the telemetry contract fields; journey_id is the cost-to-outcome join key.",
     "accept": "journey_id present on >=99% of AI events; data-quality query passes.",
     "priority": "High", "points": 5, "sprint": "Sprint 1", "labels": "telemetry,privacy"},
    {"summary": "Define the event taxonomy and tool mapping", "epic": "Telemetry",
     "desc": "One-page event schema with owners, types and GA4/Firebase/Mixpanel/Amplitude names.",
     "accept": "No PII fields; every metric computable from the taxonomy.",
     "priority": "High", "points": 3, "sprint": "Sprint 1", "labels": "telemetry"},
    {"summary": "Generate synthetic data from assumptions.yaml", "epic": "Analytics",
     "desc": "Reproducible synthetic generator hitting the calibration targets.",
     "accept": "Calibration within +/-2%; amounts banded; fixed seed.",
     "priority": "High", "points": 8, "sprint": "Sprint 1", "labels": "analytics,synthetic"},
    {"summary": "Write the sql/q01-q11 analysis pack", "epic": "Analytics",
     "desc": "Eleven business questions in DuckDB, one finding + one action each.",
     "accept": "q02 reproduces ~21.8 cost per resolved; q11 reports data quality.",
     "priority": "High", "points": 8, "sprint": "Sprint 2", "labels": "analytics,sql"},
    {"summary": "Build the unit-economics workbook with live formulas", "epic": "Analytics",
     "desc": "Excel P&L with editable Inputs and a worked-example sheet.",
     "accept": "Worked example reproduces 12L/33L/21L; editing an input recalculates.",
     "priority": "High", "points": 5, "sprint": "Sprint 2", "labels": "analytics,finance"},
    {"summary": "Explain failures in plain language for first-time users", "epic": "Guardrails",
     "desc": "Failure explanation intent routes to the mid tier with a plain-language answer.",
     "accept": "Failure-explanation resolution rate holds; no regulated-answer breach.",
     "priority": "High", "points": 5, "sprint": "Sprint 2", "labels": "guardrails,ux"},
    {"summary": "Ship tiered routing and the per-intent policy table", "epic": "Guardrails",
     "desc": "Route simple intents to the small model; keep disputes on top tier with a higher cap.",
     "accept": "Dispute resolution preserved; wrong-tier rate ~0%; resolution SLO off red.",
     "priority": "High", "points": 8, "sprint": "Sprint 3", "labels": "guardrails,cost"},
    {"summary": "Replay policies in the simulator before rollout", "epic": "Guardrails",
     "desc": "Replay P0/P1/P2 on identical conversations and show the SLO status.",
     "accept": "P1/P2/P0 comparison table + sensitivity view produced.",
     "priority": "Medium", "points": 5, "sprint": "Sprint 3", "labels": "guardrails,simulation"},
    {"summary": "Power calculator and A/B readout", "epic": "Experimentation",
     "desc": "Two-proportion sample size and a readout with the ship/no-ship decision rule.",
     "accept": "Power returns ~3,760/arm; readout states a decision and reason.",
     "priority": "Medium", "points": 5, "sprint": "Sprint 3", "labels": "experimentation"},
    {"summary": "Holdout-based settle-nudge attribution", "epic": "Experimentation",
     "desc": "Compare last-touch credit with holdout incremental lift.",
     "accept": "Reports incremental recovered payments per 1,000 nudges.",
     "priority": "Medium", "points": 3, "sprint": "Sprint 4", "labels": "experimentation,attribution"},
    {"summary": "Funnel-first Streamlit dashboard", "epic": "Dashboard",
     "desc": "Tabs: Funnel, Retention, Feature P&L, SLOs & Policies, Experiment, Lending.",
     "accept": "Loads in <10s; every tab labelled Synthetic, illustrative.",
     "priority": "Medium", "points": 8, "sprint": "Sprint 4", "labels": "dashboard"},
    {"summary": "Size the mid-volume merchant lending segment", "epic": "Lending",
     "desc": "Size segments and recommend the next expansion with risk-ownership note.",
     "accept": "Reproduces 4,500 loans / 90 cr / 67 per loan; names risk sign-off.",
     "priority": "Low", "points": 3, "sprint": "Sprint 5", "labels": "lending"},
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
