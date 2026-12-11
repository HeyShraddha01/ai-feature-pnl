# 04 — SQL findings

One finding and one recommended action per query. Numbers are **Synthetic,
illustrative** and computed from the synthetic dataset via DuckDB (see
`outputs/sql_results/`). Each query answers one business question; the finding names the
decision it drives.

| Query | Finding | Recommended action |
|-------|---------|--------------------|
| q01 — funnel | Help entry is ~24.7% on both platforms, but resolution is ~55% — the drop-off is *before* help (75% of failed/pending users never open it), not inside the conversation. | Fix step 3→4 (help discoverability) before optimising the conversation; a clearer "your money is safe / retry" prompt on the failure screen targets the 75%. |
| q02 — cost per resolved | One resolved outcome costs ₹21.89 in AI spend — matches the worked example (₹21.8). The feature's unit cost is consistent with the brief. | Use ₹21.89 as the anchor for the P&L and the break-even analysis; watch it as resolution rate moves. |
| q03 — concentration | The top 10% of conversations drive 42.1% of AI cost — a clear long tail, inside the 35–45% target. | Concentrate cost work on the tail: loop detection and tiered routing (ADR 0007), not on the blended average. |
| q04 — model fit | 8.1% of simple status lookups are served by the expensive top-tier model — pure waste with no quality benefit. | Route status lookups to the small model by default; the 8% is the immediate, low-risk saving. |
| q05 — loops | Conversations of 11+ turns (~6% of all) average ₹40.68 each vs ₹2.59 for single-turn — the tail is loop-driven. | Cap or hand off looping conversations (loop detection) — the highest-cost-per-conversation bucket is the policy target. |
| q06 — retention | Help users retain at 32.2% vs 29.7% for non-help — a +2.5pp gap that is **assumed, not discovered** (self-selection). | Treat the gap as a config value (R6); only an A/B test (Phase 7) can make it causal. Do not quote it as an effect. |
| q07 — DAU/MAU | Assistant DAU/MAU is 0.042 — daily help is a thin slice of monthly help users. | Set expectations: help is an episodic (not daily) feature; measure value per resolved outcome, not stickiness. |
| q08 — frequency | Help users average 4.58 anchor-month transactions vs 1.48 in the follow-up month — a decline, not a lift. | Do not claim the assistant *increases* frequency; position it as damage-limitation on a stressful moment. |
| q09 — value & escalation | Value created is ₹33.0L; escalated cases cost ₹15.1L (25% escalate). Net of both, margin is ≈ ₹5.9L — materially below the naive ₹21L. | Show escalation in the P&L (it is the "real model" the brief asks for); the naive margin overstates the feature's worth. |
| q10 — segments | Cost per resolved is flat across segments (₹21.66–₹22.16) — no segment is a cost outlier. | Segment is not where the money leaks; intent and conversation length (q03/q05) are. |
| q11 — data quality | journey_id coverage is 100% and every AI journey has an outcome — the per-journey join (ADR 0010) is trustworthy. | Keep the ≥99% coverage test as a release gate; any drop flags a telemetry regression. |

## Cross-cutting takeaways

1. **The money leaks in the tail, not the average** (q03, q05) — concentration is the
   story the dashboard must lead with after the funnel.
2. **Escalation is the hidden cost** (q09) — the ₹21L worked-example margin shrinks to
   ≈₹5.9L once escalation is counted, which is exactly the "real model" refinement the
   brief (Brief §6) asks for.
3. **Retention is assumed, not proven** (q06) — the only honest framing until Phase 7's
   A/B test.
