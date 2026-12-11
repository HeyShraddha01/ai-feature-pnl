# ADR 0005: Metric definitions live in pandas only (simple version)
Status: superseded by ADR 0011
Phase: 4   Commit: <hash, filled in after commit>

## Problem
Funnel, retention, DAU/MAU and frequency metrics are needed in Python (for the
dashboard and scorecard) and in SQL (for the analysis pack). If each side implements
its own definition, the same metric can silently mean two different things and two
reports show two different numbers for "resolution rate".

## Information and resources available
At Phase 4 the metric dictionary (`docs/03_metric_dictionary.md`) names the metrics and
formulas, and Phase 3 already answered the same questions in SQL (`sql/q01…q11`). pandas
and DuckDB are both available. The initial instinct was to write the metrics quickly in
pandas and move on.

## Constraints
1. R11 (small, readable code): the first version should be the simplest thing that
   computes the numbers. Rules out a metrics layer before the numbers are even needed.
2. R12 (cost-aware): don't build cross-checking infra before a drift actually exists.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Pandas only | compute every metric inline in Python | fastest | no single source; definitions drift silently | **chosen first** (simple version) |
| SQL only | compute in DuckDB only | one source | Python/dashboard can't reuse results | rejected: dashboard needs Python |
| SQL as source + Python cross-check | SQL defines the metric; Python recomputes and asserts equality | one source, drift caught by a test | more work up front | deferred to ADR 0011 (improved version) |

## Decision
The first version computes funnel, retention, DAU/MAU, frequency and a KPI scorecard
purely in pandas, each function defining its own filter/denominator inline. This is the
simple version; its limit is a real definition drift — "resolution rate" can be computed
as `outcome == 'resolved'` (60%) or as `still_resolved_7d` (55%) — demonstrated in
`tests/test_sql_vs_python.py` by output, not asserted by fiat.

## Where it lives
`src/metrics/funnel.py`, `src/metrics/retention.py`, `src/metrics/engagement.py`,
`src/metrics/scorecard.py`.

## Consequences
Gets easier: the metrics exist quickly and are readable. Gets harder: nothing stops two
modules from defining the same metric differently, and the drift shows up only when two
numbers disagree in front of a stakeholder. We now depend on discipline, which is exactly
what failed.

## Failure modes and error handling
A duplicated definition produces two different answers with no error — the worst kind of
failure because it is silent. The cross-check test in ADR 0011 turns that silence into a
red build.

## Security and privacy
Metrics only; no PII (ADR 0003).

## Scale and performance
Pandas in-memory aggregation is fine at this volume; the first thing to break at 100x
would be the Python-side joins, which is another reason to prefer SQL as the source.

## Interview questions this answers
1. Why did you compute metrics twice (SQL and Python)?
2. How did you discover that two definitions had drifted?
3. What stops the same drift from happening again?
