# 07 — Simulation and experiment readout

> **Synthetic, illustrative.** The simulation replays synthetic conversations "under
> stated assumptions" (R6) — a directional comparison, never a proven real-world result.

## Policy simulation (the demo centrepiece)

The same 100k conversations are replayed under three policies:

| Policy | What it does |
|--------|--------------|
| **P0** | no guardrails (baseline) |
| **P1** | one global token cap (3000) + loop detection for every intent |
| **P2** | per-intent caps + tiered routing + loop detection (the PM-owned table) |

| Metric | P0 | P1 | P2 |
|--------|-----|-----|-----|
| AI cost | ₹12.1L | ₹7.2L | ₹7.5L |
| Cost per resolved outcome | ₹22.0 | ₹14.5 | ₹14.6 |
| Resolution rate (7-day) | 55.0% | 49.3% | 51.5% |
| Escalation rate | 24.9% | 30.6% | 28.4% |
| Share capped | 0% | 24.2% | 17.5% |
| Resolution SLO | amber | **red** | amber |
| Share-capped SLO | green | **red** | **red** |

**Reading it.** P1 cuts cost ~40% but the global cap truncates dispute conversations
mid-answer (57.5% of disputes capped; dispute resolution falls to 36.6%), which is why
the resolution SLO goes red. P2 keeps the cost cut but routes simple intents to the small
model and gives disputes a higher cap, so dispute resolution recovers to 54.4% and the
resolution SLO stays off red. **P2 is the recommended policy.** (ADR 0007 → 0012.)

### The assumption that matters

The P1-vs-P2 conclusion rests on one config value: how often a truncated dispute
escalates (`truncation_escalation_prob.dispute_money_lost`). `run.py simulate` writes
`outputs/policy_sensitivity.csv`; across the range 0.1–0.9 P2 still resolves at least as
well as P1, so the ranking is robust to this assumption.

## Experiment readout (A/B)

> **Known-answer test:** the effect is planted via config to validate the readout
> pipeline. The treatment lift is a config value (`experiment.treatment_recovery_lift`),
> not a discovered result — presenting it as a finding would not survive interview
> follow-up.

| Planted | Recovered | Recovered within CI? |
|---------|-----------|----------------------|
| treatment lift **+3.0pp** on 24h recovery | **+2.9pp** (control 30.1% → treatment 33.0%) | yes — the +3.0pp planted value sits inside the estimated 95% CI |

### Test card (v2 §11.2)

| Element | Value |
|---------|-------|
| Hypothesis | AI explanation + one-tap safe retry raises 24 h recovery |
| Unit / design | user, 50/50 sticky |
| Primary | 24 h payment recovery rate |
| Secondary | help entry rate, D30 retention, transaction frequency |
| Guardrails | cost-per-resolved SLO, duplicate-debit complaints, wrong-answer rate, p95 latency |
| Sample | 3,760/arm (below) |
| Decision rule | ship only if primary improves **and** no guardrail is red |

### Power

`sample_size_two_proportions(0.30, 0.33, alpha=0.05, power=0.8)` returns **3,763 users
per arm** (Brief §11.2: about 3,760) to detect a 3-point lift in 24h recovery.

### Readout (simulated at the required sample size)

| Line | Value |
|------|-------|
| Primary (24h recovery): control vs treatment | 30.1% vs 33.0% |
| Difference (95% CI) | +2.9pp, significant (p < 0.001) |
| Cost-per-resolved SLO (treatment) | green (≈ ₹22) |
| p95 latency SLO | green (≈ 2607 ms) |
| Duplicate-debit complaints / wrong-answer rate | not metered in synthetic data — `TODO(source)` |
| **Decision** | **ship** — primary improves significantly and no guardrail is red |

The decision rule (Brief §11.1): ship only if the primary improves significantly **and** no
guardrail is red; roll back on any red guardrail during canary.

## Campaign attribution (settle-nudge)

> **Known-answer test:** the nudge's recovery lift is also planted via config
> (`nudge.base_recovery`, `nudge.opened_lift`). The holdout baseline is the planted
> 20%; the readout recovers ~20.4%, so the incremental lift is honest relative to it.

Last-touch vs holdout, per 1,000 nudges:

| Method | Recovered per 1,000 nudges |
|--------|----------------------------|
| Last-touch (naive) | 262.7 |
| Holdout-based incremental | **59.0** |

Last-touch over-credits ~4.4× because it counts recoveries that would have happened
anyway (the holdout baseline is 20.4%). Only the holdout-based 59.0 recovered per 1,000
nudges is attributable to the nudge. This is why attribution must separate **credit**
from **lift**.
