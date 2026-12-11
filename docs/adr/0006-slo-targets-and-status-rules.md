# ADR 0006: How a metric turns into a decision (SLO targets and status rules)
Status: accepted
Phase: 6   Commit: 8da7fde

> **v2 note (commit 47db7c9):** v2 redefined the SLO set. There are now **five** SLOs —
> cost per resolved, resolution (7-day), 24 h recovery, repeat-contact, share-capped —
> and **p95 latency is a release-gate *guardrail* (v2 §11.2), not an SLO**. The 24 h
> recovery SLO is new in v2 so a cost target can never be met by making users give up.
> `config/slos.yaml` carries the five SLOs under `slos:` and p95 latency under `guardrails:`.

## Problem
A metric value (cost per resolved ₹21.9, resolution 55%) is inert until someone says
"this is good, this is warning, this is bad". If the thresholds live only in a dashboard
or in a person's head, the same number can be judged differently on different days, and
the "economic SLO" idea (Brief §9) becomes decoration instead of a decision layer.

## Information and resources available
The brief gives five illustrative SLOs with a "status rule (own design)" note (Brief §9):
cost per resolved, resolution rate, 24 h payment recovery, repeat-contact and
share-capped. p95 latency is a separate release-gate guardrail (v2 §11.2). The metrics
are all computable (ADR 0011). No status logic exists yet.

## Constraints
1. R5: thresholds are assumptions — they must live in config, not code. Rules out
   hard-coded red/amber/green.
2. The rule must be mechanical enough to test (Section 7 `test_slo_status.py`). Rules
   out "use judgement".
3. R6: status is a decision aid, not a proof — colour never claims causality.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Hard-coded thresholds in the dashboard | if value > 25: red | zero config | magic numbers (R5), untestable | rejected |
| A generic alerting rule (one buffer for all) | every SLO uses the same ±10% | simple | wrong for rates vs costs (different natural buffers) | rejected |
| Config SLOs with direction + target + amber buffer | slos.yaml holds target/direction/buffer; `status_for_slo` maps to colour | config-driven, tested, per-SLO buffers | a little more structure | **chosen** |

## Decision
Each SLO in `config/slos.yaml` declares a direction (`lower_is_better` /
`higher_is_better`), a target, and an amber buffer (absolute or percentage).
`status_for_slo` returns green (at/within target), amber (inside the buffer) or red
(beyond), and `slo_statuses` produces the status table. The same function is used for
the base data and for every simulated policy, so a policy is judged by the exact same
rules the production SLO uses.

## Where it lives
`config/slos.yaml`, `src/metrics/slo.py` (`status_for_slo`, `slo_statuses`),
`tests/test_slo_status.py`.

## Consequences
Gets easier: a PM can change a target by editing YAML, and the colour rule is unit-tested.
Gets harder: adding an SLO means writing a metric first (ADR 0011), which is the point.
We now depend on the amber buffers being defensible — they are placeholders until the
brief's sources are read (`TODO(source)`).

## Failure modes and error handling
A missing metric key raises `KeyError` in `slo_statuses` (fail loud, not a silent
"grey"). A boundary value is decided by the tested rule, so 0.5495 vs 0.55 is amber, not
"close enough".

## Security and privacy
Metrics only; no PII.

## Scale and performance
Status is a handful of comparisons per SLO — negligible. At 100x volume the metrics are
the cost, not the colour rule.

## Interview questions this answers
1. Where do your SLO thresholds live, and how do you change one?
2. Why does one SLO use a percentage buffer and another an absolute one?
3. How do you know the colour logic is correct at the boundary?
