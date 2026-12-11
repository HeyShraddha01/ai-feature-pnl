# 04 — SQL findings

One finding and one recommended action per query. Numbers are **Synthetic,
illustrative** and computed from the synthetic dataset via DuckDB (see
`outputs/sql_results/`). Each query answers one business question; the finding names the
decision it drives.

| Query | Finding | Recommended action |
|-------|---------|--------------------|
| q01 — funnel conversion | Help entry is ~24.7% on both platforms, but resolution is ~55% — the drop-off is *before* help (75% of failed/pending users never open it), not inside the conversation. | Fix step 1→2 (help discoverability) before optimising the conversation; a clearer "your money is safe / retry" prompt on the failure screen targets the 75%. |
| q02 — cost per outcome | One resolved outcome costs ₹21.89 in AI spend — matches the worked example (₹21.8). The feature's unit cost is consistent with the brief. | Use ₹21.89 as the anchor for the P&L and the break-even analysis; watch it as resolution rate moves. |
| q03 — concentration | The top 10% of conversations drive 42.1% of AI cost — a clear long tail, inside the 35–45% target. | Concentrate cost work on the tail: loop detection and tiered routing (ADR 0012), not on the blended average. |
| q04 — loop detection | 39.9% of conversations repeat the same intent at least twice in a row — looping is the norm, not an edge case. | Ship loop detection + human handoff (ADR 0012): the repeated-intent share is the direct target of the cap/handoff policy. |
| q05 — model fit | 8.1% of simple status lookups are served by the expensive top-tier model — pure waste with no quality benefit. | Route status lookups to the small model by default; the 8% is the immediate, low-risk saving. |
| q06 — cohort retention | Help users retain at 32.2% vs 29.7% for non-help (D30) — a +2.5pp gap that is **assumed, not discovered** (self-selection). | Treat the gap as a config value (R6); only an A/B test (Phase 7) can make it causal. Do not quote it as an effect. |
| q07 — DAU/MAU | Assistant DAU/MAU is 0.042 — daily help is a thin slice of monthly help users. | Set expectations: help is an episodic (not daily) feature; measure value per resolved outcome, not stickiness. |
| q08 — txn frequency | Help users average 4.58 anchor-month transactions vs 1.48 in the follow-up month — a decline, not a lift. | Do not claim the assistant *increases* frequency; position it as damage-limitation on a stressful moment. |
| q09 — A/B readout | Treatment recovers 33.0% within 24 h vs control 30.1% (+2.9pp) at equal resolution and cost. **Known-answer test** — see the label in 07. | Ship on the primary, after guardrails: the readout pipeline itself is what this query validates. |
| q10 — segment sizing | Kirana disburses ₹120 cr (8,000 loans), pharmacies ₹90 cr (4,500) and is the most capital-efficient (₹67/loan), restaurants ₹42 cr (1,680). | "Biggest" (kirana) and "best next" (pharmacies) differ — see 08 for the recommendation and risk sign-off. |
| q11 — data quality | journey_id coverage is 100% and every AI journey has an outcome — the per-journey join (ADR 0010) is trustworthy. | Keep the ≥99% coverage test as a release gate; any drop flags a telemetry regression. |

## Cross-cutting takeaways

1. **The money leaks in the tail, not the average** (q03, q04) — concentration and
   looping are the story the dashboard must lead with after the funnel.
2. **Escalation is the hidden cost** (now in 05_unit_economics, "Simple view vs full
   view") — the ₹21L worked-example margin shrinks once escalation is counted, which is
   exactly the "real model" refinement the brief asks for.
3. **Retention is assumed, not proven** (q06) — the only honest framing until Phase 7's
   A/B test.
4. **The A/B readout is a known-answer test** (q09) — the effect is planted in config to
   validate the pipeline, and is labelled as such in 07.
