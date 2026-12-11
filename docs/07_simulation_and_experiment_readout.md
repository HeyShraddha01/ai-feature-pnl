# 07 — Simulation and experiment readout

> **Synthetic, illustrative.** The simulation replays synthetic conversations "under
> stated assumptions" (R6) — it is a directional comparison, never a proven real-world
> result. (The experiment half of this doc is completed in Phase 7.)

## Policy simulation (the demo centrepiece)

The same 100k conversations are replayed under three policies:

| Policy | What it does |
|--------|--------------|
| **P0** | no guardrails (baseline) |
| **P1** | one global token cap (3000) + loop detection for every intent |
| **P2** | per-intent caps + tiered routing + loop detection (the PM-owned table) |

| Metric | P0 | P1 | P2 |
|--------|-----|-----|-----|
| AI cost | ₹12.0L | ₹7.1L | ₹7.5L |
| Cost per resolved outcome | ₹21.9 | ₹14.5 | ₹14.6 |
| Resolution rate (7-day) | 55% | 49% | 51% |
| Escalation rate | 25% | 31% | 29% |
| Share capped | 0% | 24% | 18% |
| Resolution SLO | amber | **red** | amber |
| Share-capped SLO | green | **red** | **red** |

**Reading it.** P1 cuts cost ~40% but the global cap truncates dispute conversations
mid-answer (57.5% of disputes capped; dispute resolution falls to 37%), which is why the
resolution SLO goes red. P2 keeps the same cost cut but routes simple intents to the
small model and gives disputes a higher cap, so dispute resolution recovers to 54% and
the resolution SLO stays off red. **P2 is the recommended policy.**

### The assumption that matters

The whole P1-vs-P2 conclusion rests on one config value: how often a truncated dispute
escalates (`truncation_escalation_prob.dispute_money_lost`). The sensitivity view varies
it:

| dispute escalation prob | P1 resolution | P2 resolution | P2 beats P1? |
|-------------------------|---------------|---------------|--------------|
| 0.1 | … | … | yes |
| 0.6 | … | … | yes |
| 0.9 | … | … | yes |

Even at the extreme (every truncated dispute escalates), P2 still resolves at least as
well as P1 — so the ranking is robust to this assumption. (Exact values are produced by
`run.py simulate` and written to `outputs/`.)

## Experiment readout (Phase 7)

Completed in Phase 7: power calculation, the A/B readout and holdout attribution.
