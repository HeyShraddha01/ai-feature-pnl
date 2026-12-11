# 09 — Roadmap and RICE

> **Synthetic, illustrative.** RICE scores are computed by code
> (`src/export/roadmap.py`, verified by `tests/test_rice.py`), not typed by hand.

## RICE (Reach × Impact × Confidence ÷ Effort)

| Rank | Epic | Summary | Reach | Impact | Conf. | Effort | **Score** |
|------|-------|---------|-------|--------|-------|--------|-----------|
| 1 | Telemetry | Instrument the telemetry contract and the journey_id join | 400,000 | 3 | 0.8 | 6 | **160,000** |
| 2 | Analytics | Build the funnel, cohort and P&L scorecard | 400,000 | 2 | 0.8 | 8 | **80,000** |
| 3 | Guardrails | Ship tiered routing and the guardrail policy table | 50,000 | 3 | 0.5 | 1 | **75,000** |
| 4 | Experimentation | Stand up the A/B framework and holdout attribution | 70,000 | 3 | 0.5 | 2 | **52,500** |
| 5 | Dashboard | Build the funnel-first dashboard and SLO tiles | 24,000 | 2 | 0.5 | 1 | **24,000** |
| 6 | Lending | Expand lending to the mid-volume merchant segment | 20,000 | 1 | 0.5 | 1 | **10,000** |

## Now / Next / Later

| Horizon | Epics | Reason |
|---------|-------|--------|
| **Now** | Telemetry, Analytics | nothing else is computable without the join key and the metrics (highest RICE, foundational) |
| **Next** | Guardrails, Experimentation | the cost-versus-experience lever and its proof mechanism |
| **Later** | Dashboard, Lending | the demo surface and the revenue expansion, once the economics are proven |

The backlog CSV is `outputs/jira_backlog.csv` (columns: Summary, Issue Type, Epic Name,
Epic Link, Description, Acceptance Criteria, Priority, Story Points, Sprint, Labels).
