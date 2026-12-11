# ADR 0011: SQL is the source of truth for metric definitions, Python cross-checks
Status: accepted
Phase: 4   Commit: <hash, filled in after commit>

## Problem
The pandas-only version (ADR 0005) let "resolution rate" be defined two ways —
`outcome == 'resolved'` (60%) and `still_resolved_7d` (55%) — so two reports could show
two different numbers for the same KPI. A metric that means two things is worse than no
metric, because the disagreement only surfaces in front of a stakeholder.

## Information and resources available
Phase 3 already answered every question in SQL (`sql/q01…q11`), and Phase 4 has the
pandas metrics (`src/metrics/`). DuckDB and pandas can both read the same Parquet. The
drift is demonstrated by `tests/test_sql_vs_python.py::test_resolution_definition_drift_is_real`
from real output (0.60 vs 0.55), not asserted by fiat.

## Constraints
1. R14: the drift must be shown, not claimed — hence a test that measures both numbers.
2. The dashboard and scorecard need Python, so SQL cannot be the *only* implementation.
3. R11/R12: the cross-check must be cheap and not a new framework.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Keep pandas only, add code review | rely on reviewers | no new code | drift is silent until reviewed | rejected: not enforceable |
| SQL only, dashboard reads SQL results | one source | no drift | Python/dashboard can't reuse without a bridge | rejected: inconvenient |
| SQL as source, Python cross-check test | SQL defines the metric; Python recomputes; a test asserts equality | one source; drift = red build | must keep both in sync deliberately | **chosen** |

## Decision
The SQL files in `sql/` are the source of truth for each metric's definition, and the
pandas implementations in `src/metrics/` are required to reproduce them exactly.
`tests/test_sql_vs_python.py` asserts equality for funnel, retention, DAU/MAU and
frequency, so a definition that drifts in either place fails the build. ADR 0005 is
superseded (kept).

## Where it lives
`tests/test_sql_vs_python.py`, `sql/q01…q11`, `src/metrics/{funnel,retention,engagement,scorecard}.py`.

## Consequences
Gets easier: one definition per metric, and a red build catches drift. Gets harder: a
metric change now means editing both the SQL and the Python copy — the cost of honesty.
We now depend on the SQL and Python staying in lockstep via the test.

## Failure modes and error handling
A definition change on one side only fails the equality assertion with the two numbers
printed. The test uses exact equality for counts and tight tolerances for floats, so
genuine drift is not masked by loose bounds.

## Security and privacy
Metrics only; no PII (ADR 0003).

## Scale and performance
The cross-check recomputes four metrics in both engines — seconds at this volume. At
100x the SQL side would move to a warehouse and the Python side to sampled data; the
equality test would then compare on a shared sample.

## Interview questions this answers
1. How do you stop two dashboards from showing different numbers for the same KPI?
2. Which side is authoritative — SQL or Python — and why?
3. What exactly broke in the pandas-only version?
