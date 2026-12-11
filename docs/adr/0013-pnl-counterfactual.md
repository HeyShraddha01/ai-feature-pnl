# ADR 0013: The P&L is measured against a no-AI counterfactual
Status: accepted
Phase: followup-2 (Part A)   Commit: (filled after Part E rewrite)

## Problem
Commit `14c38fe` (and ADR 0004) charged the AI feature the full `escalated_case_cost`
(₹150) for every escalation, and assumed every resolved user would otherwise have
contacted support. Both are double-counting: without the AI, escalated cases reach a
human anyway, so the ₹150 exists in *both* worlds; and not every user the AI resolves
would have called support at all. The result overstated both the cost and the value
of the feature, in the same direction, for the wrong reasons.

## Information and resources available
The brief's own join step names "resolved, recovered, escalated, abandoned or repeat
contact" (v2 §6 step 3), which implies escalation is a baseline fact, not an AI-added
cost. `config/assumptions.yaml` already holds `escalated_case_cost` (the baseline) and
`human_cost_per_contact` (₹60, Brief §7.2).

## Constraints
1. R14: do not tune an assumption to reach a target result. The new parameters must be
   justified on their own terms and left as `TODO(source)` placeholders.
2. R5: every new number lives in `assumptions.yaml` with a rationale.
3. The brief's simple worked example (₹12,00,000 cost / ₹33,00,000 value /
   ₹21,00,000 margin) must stay unchanged.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Keep charging full escalation cost | escalation × ₹150, value × ₹60 | matches ADR 0004 | double-counts both sides | rejected: the error being fixed |
| Drop escalation entirely | only value − AI cost | simple | understates the extra handling after a failed AI attempt | rejected: incomplete |
| Incremental vs no-AI baseline | value = resolved × propensity × ₹60; escalation = escalated × overhead; the ₹150 cancels | matches the counterfactual the brief implies | needs two new parameters | **chosen** |

## Decision
The full view is the **incremental** P&L versus a no-AI baseline:

- **Value (avoided handling)** = `resolved × contact_propensity × human_cost_per_contact`.
  `contact_propensity` (default 0.6) is the share of resolved users who would otherwise
  have contacted support. `TODO(source)`.
- **Escalation (incremental)** = `conversations × escalation_rate × escalation_overhead_cost`.
  `escalation_overhead_cost` (default ₹30) is the *extra* handling time when a case
  escalates after a failed AI attempt, ~20% of the ₹150 case cost. `TODO(source)`.
- `escalated_case_cost` (₹150) is kept as the **baseline-world** cost and cancels in the
  incremental view (it is charged in both worlds).

`unit_model` computes the incremental margin; `baseline_model` renders the no-AI world.
This ADR supersedes the escalation reasoning in ADR 0004 (that text is retained, not
deleted, for history). Commit `14c38fe` is the version being replaced.

## Where it lives
`config/assumptions.yaml` (`support_costs.escalation_overhead_cost`,
`support_costs.contact_propensity`), `src/metrics/pnl.py` (`unit_model`,
`baseline_model`, `sensitivity`), `src/metrics/scorecard.py`, `src/export/excel.py`
(No-AI baseline sheet), `app/dashboard.py`, `docs/05_unit_economics.md`,
`tests/test_pnl_counterfactual.py`.

## Consequences
Gets easier: the P&L answers "is the AI cheaper than doing nothing?" — the question a
finance partner asks. Gets harder: two new parameters must be justified with real
benchmarks before this can be quoted outside the portfolio. The full view is now roughly
break-even at the defaults (contact propensity ≈ 0.6, overhead ≈ ₹30), which is the
honest answer, not a tuned one.

## Failure modes and error handling
`contact_propensity` outside [0, 1] fails in `load_assumptions`. If someone reverts the
escalation term to the full case cost, `tests/test_pnl_counterfactual.py` fails (it
asserts the escalation term uses the overhead, not the case cost).

## Security and privacy
No change: all inputs are synthetic and banded (ADR 0003).

## Scale and performance
The model is closed-form arithmetic; no performance impact.

## Interview questions this answers
1. Why does the P&L not charge the full ₹150 escalation cost?
2. What is `contact_propensity`, and how would you actually measure it?
3. Why is the simple worked example still ₹21,00,000 if the full view is different?
