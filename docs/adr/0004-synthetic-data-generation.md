# ADR 0004: How synthetic data is generated and kept honest
Status: accepted
Phase: 2   Commit: 39283f0

## Problem
The prototype must be reproducible and must never leak real data, but its numbers must
still tell the brief's story (₹12 cost per conversation, 55% still-resolved, the
35–45% cost concentration). If the generator were arbitrary, a reviewer could not tell
whether a result reflects the model or was reverse-engineered to look right. The data
has to be demonstrably "synthetic and honest", not "synthetic and convenient".

## Information and resources available
The build prompt fixes calibration targets (Phase 2): 400,000 failed/pending screens,
25% help entry, ≈₹12 average cost, 55% still-resolved, 30% 24h recovery, top-10% cost
concentration 35–45%, ~8% wrong-tier simple intents, and the lending figures from Brief
§12. `config/assumptions.yaml` exists as the single home for every number (R5). Only
local tools are allowed (R8); numpy/pandas are available.

## Constraints
1. R1: all data synthetic, generated from `assumptions.yaml` with a fixed seed.
   Rules out hard-coded numbers in the generator.
2. R5: every number in `assumptions.yaml` with a comment. Rules out magic numbers.
3. R14: a calibration target must be *hit by the model*, not forced by post-processing.
   Rules out "generate anything, then overwrite the outliers".
4. R12: cost-aware — generation must be fast enough to rerun live (a few seconds).
   Rules out a slow per-row simulator for the 400k-row funnel.
5. ADR 0007 (later): cost must be *derived from tokens × price*, so the policy
   simulator can re-derive cost under a token cap. Rules out storing cost as an
   independent random draw.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Fully random, then tune seed until targets pass | generate, inspect, keep a lucky seed | no model logic | unreproducible intent; looks rigged | rejected: R14 |
| Generate, then rescale/clip to hit targets | post-process cost and counts to exact targets | trivially hits targets | numbers no longer follow from tokens × price; breaks the simulator | rejected: R14 + ADR 0007 |
| Parametric model from assumptions | tokens/turns/prices per tier from config; cost derived; targets hit by calibrating parameters | honest, reproducible, simulator-friendly | needs the parameters to be calibrated once | **chosen** |
| Hand-written static dataset | commit a fixed Parquet | fast, exact | violates R1 (not generated from assumptions) and R12 (can't rerun) | rejected: R1 |

## Decision
The generator (`src/generate/generate.py`) builds the ten tables from
`config/assumptions.yaml` with `numpy.random.default_rng(seed=42)`. Turn counts, token
counts, tiers and outcomes are drawn from the configured distributions; `cost_inr` is
computed from `tokens × tier price × (1 + retry overhead)`. Calibration targets are
achieved by choosing the *parameters* (token prices, turns-per-intent) so the model's
output lands inside tolerance — verified by `tests/test_calibration.py`, not by
post-processing. Money appears only as `amount_band` (R4).

## Assumption note: escalation cost (reverted in follow-up)

`support_costs.human_cost_per_contact = 60` is the brief's value-avoided figure. The
accompanying `support_costs.escalated_case_cost` is an escalated case's human cost — a
case the AI did **not** resolve, so the ₹60 was not avoided, and (being a dispute with
money lost) it needs a senior agent plus investigation, costing more than a simple
contact. It is set to **₹150 (2.5× a simple contact)** as a placeholder justified
independently of the result, not tuned to make the P&L positive.
**TODO(source)**: cite a CX cost-per-contact / dispute-handling benchmark and replace
this placeholder. This value was first set to ₹60 to keep the P&L positive — that is
the "synthetic data proves its own conclusion" anti-pattern the brief names, and it was
reverted (see `docs/05_unit_economics.md`, "Simple view vs full view").

## Where it lives
`src/generate/generate.py` (functions `generate_all`, `_gen_payments`, `_gen_ai_events`,
`_gen_outcomes`, …), `src/config.py` (`load_assumptions`), `config/assumptions.yaml`,
`tests/test_calibration.py`, `tests/test_privacy.py`.

## Consequences
Gets easier: rerunning `python3 run.py data` reproduces everything; the simulator can
replay cost under caps. Gets harder: any new calibration target means re-deriving the
parameters, not adding a special case. We now depend on `assumptions.yaml` staying the
single source of numbers and on the fixed seed being left alone.

## Failure modes and error handling
If a target drifts out of tolerance (e.g. after an edit), `test_calibration.py` fails
and names the actual vs target value, so drift is caught before any doc or dashboard
shows a wrong number. A missing/bad config key fails in `load_assumptions` with the key
named (ADR 0009).

## Security and privacy
Only synthetic data is produced; the generator reads no external data. The schema
enforces ADR 0003 (no PII, banded amounts), and `tests/test_privacy.py` proves it on
every generated dataset.

## Scale and performance
The generator is vectorised numpy/pandas and produces ~2.4M rows across tables in a few
seconds. At 10x volume it stays feasible; at 100x (40M screens) the first thing to break
would be the in-memory pandas build, and the natural move is chunked/streaming writes —
the Parquet schema would not change.

## Interview questions this answers
1. Why is the data "trustworthy" if it is synthetic?
2. How do you prove the generator isn't just rigged to hit your numbers?
3. What would you have to change to regenerate the same data for a real traffic
   distribution?
