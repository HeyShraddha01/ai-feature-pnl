# 09 — Roadmap and RICE

> **Synthetic, illustrative.** RICE scores are computed by code
> (`src/export/roadmap.py`, verified by `tests/test_rice.py`), not typed by hand.

## RICE (Reach × Impact × Confidence ÷ Effort) — v2 §13.3

| Rank | Item | Reach | Impact | Conf. | Effort | **Score** |
|------|------|-------|--------|-------|--------|-----------|
| 1 | AI explanation plus one-tap safe retry | 300,000 | 2 | 0.8 | 3 | **160,000** |
| 2 | Loop detection plus human handoff | 100,000 | 1 | 0.8 | 1 | **80,000** |
| 3 | Push nudge when a pending payment settles | 150,000 | 1 | 0.5 | 1 | **75,000** |
| 4 | Tiered model routing by intent | 300,000 | 0.5 | 0.7 | 2 | **52,500** |
| 5 | Hindi and regional-language answers | 120,000 | 1 | 0.6 | 3 | **24,000** |
| 6 | AI document check in lending onboarding | 40,000 | 2 | 0.5 | 4 | **10,000** |

Notes (v2 §13.3):
- The **telemetry contract is not scored** — it is a prerequisite.
- **Tiered routing scores low on RICE** because RICE measures user impact; its case is
  *margin*, which is why the simulation (ADR 0007 → 0012) is the argument, not the RICE
  number.

## Now / Next / Later — v2 §13.4

| Horizon | Sprints | Work | Reason |
|---------|---------|------|--------|
| **Now** | 1–3 | telemetry contract; AI explanation + one-tap safe retry; loop detection + handoff | the funnel and the highest-RICE, foundational items |
| **Next** | 4–6 | pending-settled nudge + holdout; tiered routing behind a canary | attribution and the cost lever, gated by measurement |
| **Later** | 7+ | Hindi and regional-language answers; AI lending doc check; next merchant segment | scale and expansion, after the economics are proven |

The backlog CSV is `outputs/jira_backlog.csv` (columns: Summary, Issue Type, Epic Name,
Epic Link, Description, Acceptance Criteria, Priority, Story Points, Sprint, Labels).
