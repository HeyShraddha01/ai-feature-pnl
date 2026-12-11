# ADR 0010: Per-journey join of cost to outcome (supersedes ADR 0001)
Status: accepted
Phase: 2   Commit: e4b6fe2

> **v2 note (commit f07bccf):** v2 §5.1 renamed the event set (13 object-action events);
> the value side is `payment_success` / `txn_completed`, joined back to the `outcomes`
> data-model table (v2 §14). The join is still `ai_turn` → outcome record on
> `journey_id`, so this ADR's decision is unchanged.

## Problem
The monthly join (ADR 0001 v1) reproduces the worked example (total cost ÷ total
resolutions ≈ ₹21.8) but cannot say *which* intents or conversations lose money. A PM
seeing one average cannot tell that dispute conversations cost ~18× a status lookup per
resolution, so the average hides exactly the tail the project exists to manage (Brief
§2.1: "averages hide the story").

## Information and resources available
Phase 2 has the generated data with `journey_id` on every `ai_turn` and `outcome` row
(the field ADR 0001 deliberately captured for this moment). `src/metrics/join.py`
already holds the monthly-average function, and `tests/test_join_key.py` shows the
monthly average and the per-intent breakdown side by side from real output.

## Constraints
1. The join must use the existing telemetry (ADR 0001/0003): `journey_id` is the only
   key. Rules out re-instrumenting.
2. R14: the improvement must be shown to matter by real output, not asserted.
3. The join must stay SQL-portable (the same query appears as `sql/q02` in Phase 3).
   Rules out pandas-only logic that DuckDB cannot mirror.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Keep the monthly average | total cost / total resolutions | trivial, matches worked example | cannot attribute cost to intent/segment/journey | rejected (limit demonstrated in Phase 2) |
| Join per intent only | pre-aggregate cost by intent | cheaper than per-journey | loses journey-level concentration and per-user cuts | rejected: not fine enough |
| Join per journey on journey_id | group ai_turn cost by journey_id, merge outcomes | full attribution; enables concentration, loops, per-intent P&L | requires journey_id to be populated (data-quality risk) | **chosen** |

## Decision
Cost is attributed at the journey grain: `ai_turn` rows are summed per `journey_id`,
then joined to `outcomes` on `journey_id` (`join_cost_to_outcome`). The monthly average
stays as a cross-check that the aggregate still reproduces the worked example. ADR 0001
is superseded (kept, not deleted).

## Where it lives
`src/metrics/join.py` (`join_cost_to_outcome`, `cost_per_resolved_by_intent`,
`monthly_average_cost_per_resolved`), `tests/test_join_key.py`, and `sql/q02` (Phase 3).

## Consequences
Gets easier: concentration, loop and per-intent P&L analysis are now one join away, and
the simulator can price journeys individually. Gets harder: the join's correctness now
depends on `journey_id` coverage (the data-quality check in `sql/q11`), and orphan
`ai_turn` rows must be handled explicitly.

## Failure modes and error handling
An `ai_turn` with no matching `outcome` is dropped by the inner join; the data-quality
check flags orphan turns so cost is never silently understated. A `journey_id` that is
null breaks the group-by silently — prevented by the ≥99% coverage test.

## Security and privacy
Joins opaque `journey_id` only; no PII (ADR 0003 unchanged).

## Scale and performance
The join is a GROUP BY over ~440k rows — trivial in DuckDB and portable to BigQuery/
Postgres. At 100x volume the same query needs an index/hash key on `journey_id`, which
is the first thing that would change in a warehouse.

## Interview questions this answers
1. Why did you start with a monthly average and then change it?
2. How do you prove the monthly average was hiding something?
3. What breaks in this join if `journey_id` is missing, and how would you catch it?
