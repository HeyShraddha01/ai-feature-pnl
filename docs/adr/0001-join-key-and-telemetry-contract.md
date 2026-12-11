# ADR 0001: How cost, app behaviour and outcomes are joined (simple monthly version)
Status: superseded by ADR 0010
Phase: 1   Commit: c20bb99

> **v2 note (commit 47db7c9):** v2 §5.1 replaced the single `outcome` event with a
> 13-event object-action taxonomy; the value side is now the `payment_success` /
> `txn_completed` events, joined back to the `outcomes` data-model table (v2 §14). The
> join key (`journey_id`) is unchanged, so this ADR's decision still holds.

## Problem
To compute "what did this AI feature cost per useful outcome", the spend (AI calls) and
the value (resolved journeys) must be joined. Without deciding the join key up front,
"total AI cost" and "resolved outcomes" live in different tables and can never be put
into a single cost-per-outcome number that a finance partner can audit.

## Information and resources available
At Phase 1 we have the brief's worked example (₹12,00,000 cost ÷ 55,000 resolutions =
₹21.8, Brief §7.2) and a telemetry contract being written that must carry `journey_id` on
every cost and outcome event (Brief §6 Step 1). No data generator or metrics code exists
yet. The only analytics tooling committed so far is DuckDB (SQL) and pandas.

## Constraints
1. The first P&L must be computable **now** from a flat event log, before any generator
   exists. Rules out a join that depends on elaborate pipeline machinery.
2. R11 (small, readable code) and R12 (cost-aware): the simplest join that reproduces
   the worked example is preferred for the first pass. Rules out a multi-table star
   schema as the *starting* point.
3. The worked example is monthly (₹12,00,000 / month). Rules out needing per-day or
   per-journey grain to state the headline number.
4. R13/R14: the limit of the simple approach must be demonstrable later, so the
   telemetry must already capture the field (`journey_id`) that the improved join needs.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Join at month grain only | total AI cost this month ÷ total resolutions this month | trivial, matches worked example | cannot say which intent/journey loses money; averages hide the tail | **chosen first** (simple version) |
| Join per journey via journey_id | cost of each journey ÷ that journey's outcome | precise, enables concentration/loop analysis | needs the join to be correct and a consistent journey_id | deferred to Phase 2 (improved version) |
| No join (separate dashboards) | cost in one view, outcomes in another | nothing to build | the exact gap the brief says exists (finance sees cost, product sees usage) | rejected: it is the problem, not a solution |

## Decision
The first version computes the P&L at the **monthly grain**: monthly AI cost divided by
monthly resolved-outcome count, reproducing the brief's ₹21.8 worked example. The
telemetry contract still captures `journey_id` on every `ai_turn` and `outcome` row so
the per-journey join can replace this later without re-instrumenting. This is a
deliberate "simple first" decision whose limit will be demonstrated in Phase 2.

## Where it lives
`config/event_taxonomy.yaml` (the `journey_id` field on `ai_turn` and `outcome`),
`docs/02_telemetry_contract.md`, `docs/03_metric_dictionary.md` ("Cost per resolved
outcome" formula at monthly grain).

## Consequences
Gets easier: a first P&L exists quickly and matches the worked example. Gets harder:
the monthly average cannot attribute cost to intents, segments or conversations — a
long tail of expensive journeys is invisible. We now depend on `journey_id` being
present in telemetry even though the first join does not use it.

## Failure modes and error handling
If `journey_id` is missing or null on `ai_turn`/`outcome`, the monthly join still works
(month is the key), which is the point of the simple version — but the improved join
would silently drop rows. This is detected by the data-quality check (`sql/q11`) that
requires `journey_id` coverage ≥99%.

## Security and privacy
The join uses opaque `journey_id` only; no PII. Privacy of the event schema is the
subject of ADR 0003.

## Scale and performance
At 10x volume the monthly aggregate is trivial. At 100x the per-journey join (Phase 2)
is the first thing that needs the data-quality guarantees above; aggregation by month
scales because it is a single GROUP BY.

## Interview questions this answers
1. Why does the first P&L use a monthly average instead of per-conversation cost?
2. What breaks if `journey_id` is missing, and how would you know?
3. How do you know the ₹21.8 cost-per-outcome number matches the worked example?
